#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FPGA 핵심 회로의 시험과 배치.
  python3 fpga/run.py setup          도구(Yosys, nextpnr)를 fpga/build/venv 에 받는다. 컴퓨터에 이미 있으면 그것을 쓴다
  python3 fpga/run.py test [배수]    모의실험 모두: 해독, 여유, 끼어들기, 듣기 전용, 기록과 링크, 제어용 UART
  python3 fpga/run.py pnr [씨앗 수]  docs/pinmap/ecp5.csv 의 실제 핀으로 배치하고 속도와 크기를 본다
필요한 것: python3, clang++(또는 g++). 만든 것은 모두 fpga/build 에 있다"""
import collections,csv,difflib,glob,json,os,random,re,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); B=H+'/build'; os.makedirs(B,exist_ok=True); sys.path.insert(0,H+'/sim'); sys.dont_write_bytecode=True; import can
RTL=[f'{H}/rtl/{f}.v' for f in('can_dec','chan','ctl','core')]; VPY=B+'/venv/bin/python3'
# YoWASP 는 WebAssembly 로 돈다. 새 macOS 가 Mach 포트 예외 처리를 막아서 신호 방식으로 바꾼다
SHIM='''import sys,wasmtime
class C(wasmtime.Config):
    def __init__(s):
        super().__init__()
        if sys.platform=="darwin": s.macos_use_mach_ports=False
wasmtime.Config=C
if sys.argv[1]=="yosys": import yowasp_yosys as y; sys.exit(y.run_yosys(sys.argv[2:]))
import yowasp_nextpnr_ecp5 as n; sys.exit({"nextpnr-ecp5":n.run_nextpnr_ecp5,"ecppack":n.run_ecppack}[sys.argv[1]](sys.argv[2:]))'''
def tool(name,*a,log=None):
    c=[name,*a] if shutil.which(name) else [VPY,'-c',SHIM,name,*a]
    if c[0]==VPY and not os.path.exists(VPY): sys.exit('도구가 없다. 먼저: python3 fpga/run.py setup')
    r=subprocess.run(c,cwd=B,capture_output=True,text=True); t=r.stdout+r.stderr
    if log: open(f'{B}/{log}','w').write(t)
    if r.returncode: sys.exit(f'{name} 실패\n'+t[-1500:])
    return t
def out(*c): r=subprocess.run(c,cwd=B,capture_output=True,text=True); return r.stdout if r.returncode==0 else sys.exit(f'{c[0]} 실패 {r.stderr[-800:]}')
def par(f,L):
    with ThreadPoolExecutor(min(12,os.cpu_count() or 4)) as ex: return list(ex.map(f,L))
def build(top,*tbs):
    tool('yosys','-q','-p',f'read_verilog -sv {" ".join(RTL)}; hierarchy -top {top}; proc; opt; check -assert; write_cxxrtl -O6 {B}/{top}.cc',log=top+'_cxx.txt')
    y=shutil.which('yosys'); I=[d for d in glob.glob(B+'/venv/lib/python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime')+([os.path.dirname(os.path.dirname(y))+'/share/yosys/include/backends/cxxrtl/runtime'] if y else []) if os.path.isdir(d)]
    par(lambda t:out(shutil.which('clang++') or 'g++','-O2','-std=c++17','-w','-I',I[0],'-I',B,'-I',H+'/sim',f'{H}/sim/{t}.cc','-o',f'{B}/{t}'),tbs)
bad=0
def say(ok,name,text): global bad; bad+=not ok; print(('맞음' if ok else '틀림'),name,text)
def same(a,b): return sum(m.size for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks())

def t_decode(m):   # 다섯 속도, 네 형식, 오류를 섞은 메시지
    J=[(100+i,r,n*m) for i,(r,n) in enumerate([(0,60),(1,120),(2,300),(3,300),(3,300),(2,300),(4,20),(1,120)]*(1 if m<4 else 2))]; T=collections.defaultdict(lambda:[0]*5)
    def one(j): p=f'{B}/d_{j[0]}.txt'; can.traffic(p,*j); return j[1],[l.split() for l in open(p+'.exp')],[l.split() for l in out(B+'/tb_chan',p).splitlines()]
    for r,E,O in par(one,J):
        X=[' '.join(x) for x in E if x[0]=='F']; F=[' '.join(x[:9]) for x in O if x[0]=='F']; s=same(X,F); q=T[can.NAMES[r]]
        for i,v in enumerate((len(X),s,len(F)-s,sum(x[0]=='E' for x in E),sum(x[0]=='E' for x in O))): q[i]+=v
    for k,q in sorted(T.items()): say(q[0]==q[1] and not q[2] and q[3]==q[4],'해독',f'{k}: 메시지 {q[1]}/{q[0]}, 잘못 읽음 {q[2]}, 넣은 오류 {q[3]} 알린 오류 {q[4]}')
    print('    합계 메시지',sum(q[0] for q in T.values()),'오류',sum(q[3] for q in T.values()))
def t_margin(m):   # 0->1 에지 하나만 늦춰서, 여유 값과 비트 번호가 맞는지
    R=random.Random(7); J=[]
    for i in range(24):
        r=(0,1,3)[i%3]; fd=int(r>0); nl,ns,dl,ds=can.RATES[r]; o,_=can.frame(0,R.getrandbits(11),fd,fd,0,8,[R.getrandbits(8) for _ in range(8)]); W=can.times(o,r)
        q=[k for k in range(24,len(o)-(28 if fd else 2)) if o[k][0]==1 and o[k-1][0]==0 and o[k][1]==o[k-1][1]]; k=R.choice(q); L,S=(dl,ds) if o[k][1] else (nl,ns); late=R.randrange(L//4,S-3); W[k-1]=(0,W[k-1][1]+late*5); W[k]=(1,W[k][1]-late*5)
        p=f'{B}/m_{i}.txt'; can.write(p,r,[(1,nl*5)]*12+W+[(0,nl*5)]+[(1,nl*5)]*12); J.append((p,S-late,k))
    O=par(lambda j:[l.split() for l in out(B+'/tb_chan',j[0]).splitlines()],J); D=[(int(o[0][9])-g,int(o[0][10])-k) if len(o)==1 and o[0][0]=='F' else (999,999) for o,(p,g,k) in zip(O,J)]
    say(all(abs(a)<=2 and b==0 for a,b in D),'여유',f'{len(J)}번: 값의 차이 {min(a for a,_ in D)}~{max(a for a,_ in D)}칸(1칸 5 ns), 비트 번호 틀린 것 {sum(b!=0 for _,b in D)}')
def rule(tid,k,L,bi,bv,trig=1,inj=1,ide=0): return 1<<96|trig<<95|inj<<94|ide<<93|tid<<64|(0x1fffffff if ide else 0x7ff)<<35|bi<<29|bv<<21|0xff<<13|k<<4|L
def t_inject(m):   # 다른 ID 다음에 정한 ID. 정한 비트 하나만 0 이 되는지, 트리거는 데이터까지 맞을 때만 나는지
    R=random.Random(5); J=[]
    for i in range(24*m):
        ide=i//4%2; nb=29 if ide else 11; tid=R.getrandbits(nb); bi=R.randrange(7); k=R.randrange(bi*8+8,64); d=[R.getrandbits(8) for _ in range(8)]; d[k//8]|=0x80>>(k%8); oth=tid^(1<<R.randrange(nb)); hit=i%4!=3; raw=lambda o:[b for b,_ in o[0]]
        seq=[0]+(can.bits(tid>>18,11)+[1,1]+can.bits(tid&0x3ffff,18) if ide else can.bits(tid,11))+[0,0,0]+can.bits(8,4)+[x for y in d for x in can.bits(y,8)]; pos=run=0; last=None; at={}
        for n,x in enumerate(seq):
            at[n]=pos; pos+=1; run=run+1 if x==last else 1; last=x
            if run==5: pos+=1; run=1; last=1-x
        L=R.choice((1,1,2,6,12)); sl=R.randrange(4); rs=0   # 규칙 네 자리 중 하나에 넣고, 나머지는 맞지 않는 ID 로 채운다
        for z in range(4): rs|=rule(tid if z==sl else tid^oth^R.getrandbits(nb)|1<<(z+3),k,L if z==sl else 15,bi,d[bi]^(i%4==3),ide=ide if z==sl else 1-ide)<<97*z
        s=[1]*12+raw(can.frame(ide,oth,0,0,0,8,d))+[0]+[1]*14; st=len(s); s+=raw(can.frame(ide,tid,0,0,0,8,d))+[0]+[1]*14; p=f'{B}/i_{i}.txt'
        open(p,'w').write(f'{rs:0104x} 400 320 {len(s)} 0\n'+' '.join(map(str,s))+'\n'); q=st+at[(39 if ide else 19)+k]; J.append((p,[y for y in range(q,q+L) if s[y]],int(hit)))
    O=out(B+'/tb_inject',*[j[0] for j in J]).split('\n'); ok=0
    for o,(p,f,h) in zip(O,J): q=dict(x.split('=') for x in o.split()); ok+=[int(x) for x in q['flip'].split(',') if x]==f and q['trig']==str(h) and q['ok']=='1' and int(q['err'])>=1
    say(ok==len(J),'끼어들기와 트리거',f'{ok}/{len(J)} (11비트와 29비트 ID 반씩, 규칙 네 자리, 데이터 바이트 7곳, 1~12비트, 500 kbps, 트랜시버 왕복 210 ns)')
    open(B+'/i_b.txt','w').write(f'{rule(0x123,8,1,0,0,1,0):0104x} 400 320 80 1\n'+'1 '*80+'\n'); q=dict(x.split('=') for x in out(B+'/tb_inject',B+'/i_b.txt').split()); say(q['txbad']=='0','듣기 전용',f"MCU 가 보내도 나가지 않음(샌 박자 {q['txbad']})")
def t_core(m):   # 두 채널과 외부 신호를 함께 넣고, 링크로 읽은 기록이 넣은 것과 같은지
    def one(j):
        s,r0,r1,n,now=j; a,b=f'{B}/c_{s}a.txt',f'{B}/c_{s}b.txt'; can.traffic(a,s,r0,n); can.traffic(b,s+50,r1,n); G=[l.split() for l in out(B+'/tb_core',a,b,str(s),str(now)).splitlines()]
        A=[[(int(v),int(t)) for q,c,v,t in(x for x in G if x[0]=='A') if int(c)==ch] for ch in(0,1)]+[[(int(x[1]),int(x[2])) for x in G if x[0]=='X']]; Q=[[],[],[]]; hi=now>>28; lost=wraps=0; F=[[],[]]; cur=[None,None]; k0,n0=map(int,next(x for x in G if x[0]=='B')[1:]); last=[now]*3
        tg=[0,0]
        def put(c,v,t,w):   # 짧은 시각을 앞 기록 뒤로 이어 붙인다
            z=(last[c]>>w<<w)|t; z+=(1<<w)*(z<last[c]); last[c]=z; Q[c].append((v,z))
        for x in(int(x[1],16) for x in G if x[0]=='R'):
            ty,c=x>>30,x>>29&1
            if ty==0: put(c,x>>28&1,x&0xfffffff,28)
            elif ty==1: put(2,x>>22&255,x&0x3fffff,22)
            elif ty==3: cur[c]=[1,x&0x1fffffff,'']
            else:
                kd=x>>26&7
                if kd==0: cur[c]=[0,x&0x7ff,'']
                elif kd==1: cur[c][2]+=f'{x&255:02x}'; tg[c]+=(x>>8&63)==0 and cur[c][0]==c
                elif kd==2:
                    ok,fd,br,rt,ak=[(x>>i)&1 for i in(24,23,22,21,20)]; F[c].append(f'F {cur[c][0]} {cur[c][1]} {fd} {br} {rt} {x>>16&15} {cur[c][2] or "-"} {ak}' if ok else 'E')
                elif kd==4: wraps+=(x&0xfff)==(hi+1)&0xfff
                elif kd==5: lost+=1
        off=[{t-k0-(z-now) for (v,t),(u,z) in zip(A[c],Q[c])} for c in range(3)]; val=all(len(A[c])==len(Q[c]) and all(v==u for (v,_),(u,_) in zip(A[c],Q[c])) for c in range(3)); E=[[l.strip() if l[0]=='F' else 'E' for l in open(p+'.exp')] for p in(a,b)]
        return val and len(off[0]|off[1]|off[2])==1,sum(map(len,Q)),lost,wraps,E==F,sum(map(len,E)),[x[1:] for x in G if x[0]=='G'],int(next(x for x in G if x[0]=='P')[1]),tg,[int(v) for v in next(x for x in G if x[0]=='T')[1:]],[int(v) for v in next(x for x in G if x[0]=='W')[1:]],[int(v) for v in next(x for x in G if x[0]=='V')[1:]],[int(v) for v in next(x for x in G if x[0]=='S')[1:]]==[0]+[sum(l=='E' for l in e)<<16|sum(l!='E' for l in e) for e in E]
    L=par(one,[(1,0,1,25*m,0),(2,1,1,40*m,(1<<28)-300000),(3,1,2,40*m,(5<<28)-200000),(4,2,1,40*m,0)]); say(all(x[0] for x in L),'기록',f'CAN1, CAN2, 외부 신호의 변화 {sum(x[1] for x in L)}개: 값과 시각이 모두 넣은 것과 같음, 세 가지의 시각 차이 0')
    say(all(x[4] for x in L),'링크로 읽은 메시지',f'{sum(x[5] for x in L)}개(두 채널 동시, 50 MHz 4선)'); say(all(x[2]==0 for x in L) and sum(x[3] for x in L)==2,'기록을 놓침',f'{sum(x[2] for x in L)}번, 시각 넘침 알림 {sum(x[3] for x in L)}/2'); say(all(x[8]==x[9] and min(x[8]) for x in L),'링크로 쓴 규칙',f'11비트 ID(CAN1)와 29비트 ID(CAN2)의 첫 데이터마다 TRIG OUT {sum(sum(x[9]) for x in L)}/{sum(sum(x[8]) for x in L)}'); say(all(x[10][0]>50 and x[10][1]==0 for x in L),'도중에 설정 바꾸기',f'기록을 읽는 사이에 레지스터를 {sum(x[10][0] for x in L)}번 쓰고 틀린 것 {sum(x[10][1] for x in L)}'); say(all(x[6]==[['10','5']] and x[7]==0 for x in L),'설정과 송신 통과',f'GPIO 설정 맞음, 두 채널 송신이 그대로 나감')
    say(all(x[11][1]==0 and x[11][0] and x[12] for x in L),'기록 중 UART',f'기록을 읽는 동안 쉬지 않고 쓰고 되읽기 {sum(x[11][0] for x in L)}번, 틀린 것 {sum(x[11][1] for x in L)}. 상태로 읽은 정상·오류 메시지 수도 정답과 같음')
    p,q=f'{B}/g_a.txt',f'{B}/g_b.txt'; R=random.Random(3); W=[(1,9e4)]
    for _ in range(300): W+=[(0,R.choice((5,10,15,20,35))),(1,R.choice((5,10,40,4000)))]+([(1,2000)] if R.random()<.3 else [])
    can.write(p,3,W+[(1,9e4)]); can.write(q,3,[(1,9e4)]); G=[l.split() for l in out(B+'/tb_core',p,q,'9','0').splitlines()]; A=[(int(x[2]),int(x[3])) for x in G if x[0]=='A' and x[1]=='0']; r=[int(x[1],16) for x in G if x[0]=='R']; Q=[(x>>28&1,x&0xfffffff) for x in r if x>>29==0]; lost=sum(x>>26==0x25 for x in r)
    say(len(A)==len(Q) and len({a[1]-b[1] for a,b in zip(A,Q)})==1 and not lost,'짧은 튐',f'5~35 ns 짜리 300개를 넣어 에지 {len(Q)}/{len(A)}개 기록')

def t_ctl(m):   # 제어용 UART: 레지스터 표를 따로 들고 견준다. 속도 차이 -3~+3 %
    T=collections.OrderedDict()
    for o in par(lambda s:out(B+'/tb_ctl',str(s),str(60*m)),range(1,9)):
        for l in o.splitlines(): k,n,b=l.split(); q=T.setdefault(k,[0,0]); q[0]+=int(n); q[1]+=int(b)
    say(all(b==0 and n for n,b in T.values()),'제어용 UART',', '.join(f'{k} {n-b}/{n}' for k,(n,b) in T.items()))

def pins():
    R=[r for r in csv.DictReader(open(H+'/../docs/pinmap/ecp5.csv',encoding='utf-8-sig')) if r['구분']=='신호']; return {r['넷']:r['볼'] for r in R}
def top():   # 핀맵에서 top.v 와 top.lpf 를 만든다
    P=pins(); DQ=[f'SD_DQ{i}' for i in range(16)]; LD=[f'LINK_D{i}' for i in range(4)]; A=[f'SD_A{i}' for i in range(13)]; j=lambda L:','.join(L[::-1])
    d=lambda n:'inout' if n in DQ+LD else 'output' if n.startswith(('SD_','LED','TRIG')) or n in('CAN1_TX','CAN2_TX','LINK_IRQ','CTL_TO_MCU') or n.endswith(('_O','_OE_N')) else 'input'
    open(B+'/top.lpf','w').write('BLOCK RESETPATHS;\nBLOCK ASYNCPATHS;\nFREQUENCY PORT "CLK_25M" 25 MHZ;\nFREQUENCY PORT "LINK_SCLK" 60 MHZ;\n'+''.join(f'LOCATE COMP "{n}" SITE "{b}";\nIOBUF PORT "{n}" IO_TYPE=LVCMOS33{" PULLMODE=UP" if n=="CTL_TO_FPGA" else "" if d(n)=="input" else " DRIVE=8"};\n' for n,b in P.items()))
    open(B+'/top.v','w').write('// run.py 가 docs/pinmap/ecp5.csv 로 만든다\nmodule top(\n'+',\n'.join(f'  {d(n)} {n}' for n in P)+f''');
wire clk,c2,lock; pll u_pll(.clkin(CLK_25M),.clkout0(clk),.clkout1(c2),.locked(lock)); reg [3:0] rs=15; always @(posedge c2) rs<={{rs[2:0],~lock}};
wire [3:0] lo,go,goe; wire loe;
core u(.clk(clk),.c2(c2),.rst(rs[3]),.sck(LINK_SCLK),.cs(LINK_CS_N),.li({{{j(LD)}}}),.lo(lo),.loe(loe),.irq(LINK_IRQ),.sync(LINK_SYNC),.rxp({{CAN2_RX,CAN1_RX}}),.txm({{CAN2_TX_MCU,CAN1_TX_MCU}}),.txp({{CAN2_TX,CAN1_TX}}),
  .ext({{GPIO4_I,GPIO3_I,GPIO2_I,GPIO1_I,EXT_IN4,EXT_IN3,EXT_IN2,EXT_IN1}}),.gpo(go),.gpoe(goe),.trg({{TRIG_OUT2,TRIG_OUT1}}),.led({{LED4,LED3,LED2,LED1}}),.urx(CTL_TO_FPGA),.utx(CTL_TO_MCU));
assign {{{j(LD)}}}=loe?lo:4'bz; assign {{GPIO4_O,GPIO3_O,GPIO2_O,GPIO1_O}}=go; assign {{GPIO4_OE_N,GPIO3_OE_N,GPIO2_OE_N,GPIO1_OE_N}}=~goe;
// SDRAM 은 아직 컨트롤러가 없다. 핀이 쓸 수 있는 자리인지만 보려고 레지스터를 물려 둔다(보드에 올리지 않는다)
reg [21:0] sc,so; reg [15:0] di,dq; reg dz; always @(posedge c2) begin sc<=sc+1; di<={{{j(DQ)}}}; dq<=di^sc[15:0]; dz<=sc[4]; so<=sc^{{6'b0,di}}; end
assign {{{j(DQ)}}}=dz?dq:16'bz; assign {{{j(A)},SD_BA1,SD_BA0,SD_RAS_N,SD_CAS_N,SD_WE_N,SD_CS_N,SD_CKE,SD_DQML,SD_DQMH}}=so; ODDRX1F ck(.D0(1'b0),.D1(1'b1),.SCLK(c2),.RST(1'b0),.Q(SD_CLK));
endmodule
'''); return len(P)
def pnr(N):
    n=top(); tool('yosys','-q','-p',f'read_verilog -sv {" ".join(RTL)} {H}/rtl/pll.v {B}/top.v; synth_ecp5 -abc9 -top top -json {B}/top.json',log='synth.txt'); w=[l for l in open(B+'/synth.txt') if re.search(r'conflicting|no driver|implicit|not driven',l)]; say(not w,'합성',f'경고 {len(w)}'); [print('   ',l.strip()) for l in w[:4]]
    def one(s):
        t=tool('nextpnr-ecp5','--25k','--package','CABGA256','--speed','7','--timing-allow-fail','--json',B+'/top.json','--lpf',B+'/top.lpf','--textcfg',f'{B}/top_{s}.cfg','--seed',str(s),log=f'pnr_{s}.txt'); t=t[t.rindex('Max frequency for clock')-600:]
        c=lambda n:'200' if n.endswith('.clk') or n.endswith('$clk') else 'SCK' if 'LINK' in n else '100'; F={c(a):float(b) for a,b in re.findall(r"Max frequency for clock\s+'(\S+)': ([\d.]+) MHz",t)}; X=[(c(a),c(b),float(v)) for a,b,v in re.findall(r'Max delay posedge (\S+)\s+-> posedge (\S+)\s*: ([\d.]+) ns',t)]
        return s,F,max([v for a,b,v in X if 'SCK' not in(a,b)],default=0),float((re.findall(r'Max delay <async>\s+-> <async>\s*: ([\d.]+)',t) or [0])[-1])
    L=par(one,range(1,N+1)); ok=[x for x in L if x[1]['200']>=200 and x[1]['100']>=100 and x[1]['SCK']>=60 and x[2]<=5]
    for s,F,x,a in L: print(f'    씨앗 {s}: 재는 부분 {F["200"]:.0f} MHz, 해석 {F["100"]:.0f} MHz, 링크 {F["SCK"]:.0f} MHz, 두 시계 사이 {x} ns, 송신이 지나는 시간 {a} ns',('모두 만족' if any(s==y[0] for y in ok) else ''))
    t=open(B+'/pnr_1.txt').read(); u=lambda k:(re.findall(k+r':\s+(\d+)/\s*(\d+)\s+(\d+)%',t) or [('?','?','?')])[-1]; say(bool(ok),'배치',f'신호 핀 {n}개, {len(ok)}/{N} 이 모두 만족'); print('    크기',', '.join(f'{m} {u(k)[0]}/{u(k)[1]} ({u(k)[2]}%)' for m,k in(('논리','TRELLIS_COMB'),('플립플롭','TRELLIS_FF'),('메모리','DP16KD'))))
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''; n=int(sys.argv[2]) if len(sys.argv)>2 else 0
    if c=='setup': subprocess.check_call([sys.executable,'-m','venv',B+'/venv']); subprocess.check_call([VPY,'-m','pip','install','-q','--disable-pip-version-check','yowasp-yosys','yowasp-nextpnr-ecp5']); print('준비됨')
    elif c=='test':
        par(lambda a:build(*a),[('chan','tb_chan','tb_inject'),('core','tb_core','tb_ctl')]); [f(n or 1) for f in(t_decode,t_margin,t_inject,t_core,t_ctl)]
    elif c=='pnr': pnr(n or 8)
    else: sys.exit(__doc__)
    print('틀린 것',bad); sys.exit(bool(bad))
