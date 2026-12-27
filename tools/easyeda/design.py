# -*- coding: utf-8 -*-
"""이 보드의 부품과 핀 연결 전체. 데이터시트를 보고 적은 기준이다(회로도 pages/*.py 는 이것과 대조한다).
PARTS: 부품 번호 -> (LCSC, 값, 블록).  NET: (부품, 핀) -> 넷.  MCU·FPGA·SDRAM 의 핀 표는 docs/pinmap/*.csv
python3 design.py  -> 넷마다 핀이 둘 이상인지, 같은 핀이 두 넷에 있는지 검사하고 build/bom.csv 를 만든다"""
import csv,os
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(os.path.dirname(H))+'/docs/pinmap/'
PARTS={}; NET={}; NC=set(); DNP={'CN5','CN7'}   # DNP: 자리만 두고 조립하지 않는 부품. CN5 는 필요할 때만 땜(사용자 지정 2026-12-27)
C100N,C1U,C4U7,C10U,C22U,C1N,C560P,C12P='C307331 C52923 C23733 C19702 C45783 C1523 C107029 C1547'.split()
R1K,R5K1,R10K,R12K,R22K,R100K,R4K7,R33,R120='C11702 C25905 C25744 C25752 C25768 C25741 C25900 C25105 C22787'.split()
RA33,RA4K7,RA10K,RA100K='C25501 C29586 C25725 C25724'.split()
def part(b,r,lcsc,val,**nets):
    assert r not in PARTS,r; PARTS[r]=(lcsc,val,b)
    for k,v in nets.items(): NET[r,k.lstrip('_')]=v
def two(b,r,lcsc,val,a,c): part(b,r,lcsc,val,_1=a,_2=c)
def arr(b,r,lcsc,val,*pairs):   # 저항 배열: 1-8, 2-7, 3-6, 4-5
    part(b,r,lcsc,val)
    for i,(a,c) in enumerate(pairs): NET[r,str(i+1)]=a; NET[r,str(8-i)]=c
def table(ref,f,pin):           # 핀 표에서
    for q in csv.DictReader(open(D+f,encoding='utf-8-sig')):
        if q['넷']: NET[ref,q[pin]]=q['넷']
        else: NC.add((ref,q[pin]))
# ---- 전원
B='POWER'
part(B,'CN3','C165948','USB-C',A1B12='GND',B1A12='GND',A4B9='VBUS',B4A9='VBUS',A5='CC1',B5='CC2',A6='USB_DP',B6='USB_DP',A7='USB_DM',B7='USB_DM',_1='GND',_2='GND',_3='GND',_4='GND')
two(B,'R101',R5K1,'5.1k','CC1','GND'); two(B,'R102',R5K1,'5.1k','CC2','GND')
part(B,'D3','C2827654','USBLC6-2SC6',_1='USB_DM',_6='USB_DM',_3='USB_DP',_4='USB_DP',_5='VBUS',_2='GND')
two(B,'F1','C2803344','PTC 1.1A 1206','VBUS','+5V')
def buck(u,l,ci,co,cf,rt,rb,vo,sw,fb,en,rtv,rbv,cfv):   # Cff = 12us / 아래 저항(데이터시트 식 5)
    part(B,u,'C2073319','TPS62826DMQR',_1=en,_3=fb,_4='GND',_5=sw,_6='+5V'); two(B,l,'C5832368','0.47uH',sw,vo)
    two(B,ci,C10U,'10uF','+5V','GND'); two(B,co,C22U,'22uF',vo,'GND'); two(B,cf,*cfv,vo,fb); two(B,rt,*rtv,vo,fb); two(B,rb,*rbv,fb,'GND')
buck('U4','L2','C101','C102','C103','R103','R104','+3V3','SW_3V3','FB_3V3','+5V',(R100K,'100k'),(R22K,'22k'),(C560P,'560pF'))   # 0.6*(1+100/22)=3.33 V
buck('U3','L1','C105','C106','C107','R105','R106','+1V1','SW_1V1','FB_1V1','FPGA_PWR_EN',(R10K,'10k'),(R12K,'12k'),(C1N,'1nF'))   # 0.6*(1+10/12)=1.10 V
two(B,'R107',R4K7,'4.7k','FPGA_PWR_EN','GND')   # HPM 리셋 뒤 핀의 상태 유지기를 이기고 확실히 끈다
part(B,'LED6','C84256','PWR',_2='LED_PWR_A',_1='GND'); two(B,'R108',R1K,'1k','LED_PWR_A','+3V3')   # 전원 LED(사용자 요청). +3V3 가 나와야 켜진다. 이 LED 는 2번이 +(초록 C2297 은 1번이 +)
part(B,'U8','C194395','ME6211C25M5G-N',_1='+3V3',_2='GND',_3='+3V3',_5='+2V5'); two(B,'C108',C1U,'1uF','+3V3','GND'); two(B,'C109',C10U,'10uF','+2V5','GND')
# ---- MCU
B='MCU'
part(B,'U6','C49374595','HPM5361ICB1'); table('U6','hpm5361.csv','핀')
for i in range(8): two(B,f'C{201+i}',C100N,'100nF','VDD_SOC','GND')
for i in range(6): two(B,f'C{209+i}',C100N,'100nF','+3V3','GND')
two(B,'C215',C10U,'10uF','+3V3','GND'); two(B,'C216',C100N,'100nF','+3V3','GND')     # DCDC_IN
two(B,'C217',C4U7,'4.7uF','+3V3','GND'); two(B,'C218',C100N,'100nF','+3V3','GND')    # VPMC
two(B,'L3','C167874','4.7uH','DCDC_LP','VDD_SOC'); two(B,'C219',C22U,'22uF','VDD_SOC','GND'); two(B,'C220',C22U,'22uF','VDD_SOC','GND')
two(B,'C222',C4U7,'4.7uF','VDD_OTPCAP','GND'); two(B,'C223',C100N,'100nF','VDD_OTPCAP','GND')
two(B,'C224',C4U7,'4.7uF','VDD_PMCCAP','GND'); two(B,'C225',C100N,'100nF','VDD_PMCCAP','GND')
two(B,'C227',C100N,'100nF','+3V3','GND'); two(B,'C228',C100N,'100nF','+3V3','GND')    # VANA, VREFH. ADC 를 쓰지 않으므로 3V3 에 바로
two(B,'C229',C4U7,'4.7uF','+3V3','GND'); two(B,'C230',C100N,'100nF','+3V3','GND')    # VPLL
two(B,'R201',R1K,'1k','VBUS','USBVBUS'); two(B,'C231',C100N,'100nF','USBVBUS','GND'); two(B,'R202',R10K,'10k','WAKEUP','GND')
two(B,'R203',R10K,'10k','+3V3','RESET_N'); two(B,'C232',C100N,'100nF','RESET_N','GND')
part(B,'SW3','C139797','RESET',_2='RESET_N',_4='GND')   # 1-2, 3-4 는 버튼 안에서 이어져 있다(BARAM-DAC 와 같은 그림)
part(B,'SW4','C139797','BOOT',_2='+3V3',_4='BOOT_MODE0')
two(B,'R204',R10K,'10k','BOOT_MODE0','GND'); two(B,'R205',R10K,'10k','BOOT_MODE1','GND')
part(B,'X1','C70583','24MHz 10pF',_1='XTAL_I',_3='XTAL_O',_2='GND',_4='GND'); two(B,'C233',C12P,'12pF','XTAL_I','GND'); two(B,'C234',C12P,'12pF','XTAL_O','GND')
part(B,'CN6','C564042','JTAG'); table('CN6','jtag.csv','핀'); NET['CN6','11']=NET['CN6','12']='GND'
arr(B,'RN1',RA10K,'10k x4',('JTAG_TDI','+3V3'),('JTAG_TMS','+3V3'),('JTAG_TRST','+3V3'),('JTAG_TCK','GND'))
part(B,'U11','C97521','W25Q128JVSIQ',_1='FLASH_CS_N',_2='FLASH_D1',_3='FLASH_D2',_4='GND',_5='FLASH_D0',_6='FLASH_SCLK',_7='FLASH_D3',_8='+3V3')
two(B,'C235',C100N,'100nF','+3V3','GND'); two(B,'R210',R10K,'10k','+3V3','FLASH_CS_N')
two(B,'LED5','C2297','STAT','LED_STAT_A','GND'); two(B,'R206',R1K,'1k','LED_STAT','LED_STAT_A')   # HPM 이 직접 켜는 상태 LED(사용자 요청)
# ---- FPGA
B='FPGA'
part(B,'U5','C1550762','LFE5U-25F-7BG256I'); table('U5','ecp5.csv','볼')
arr(B,'RN2',RA4K7,'4.7k x4',('FPGA_TMS','+3V3'),('FPGA_TDI','+3V3'),('FPGA_TDO','+3V3'),('FPGA_TCK','GND'))
arr(B,'RN3',RA4K7,'4.7k x4',('FPGA_DONE','+3V3'),('FPGA_INITN','+3V3'),('FPGA_PROGRAMN','+3V3'),('FPGA_CFG0','+3V3'))
part(B,'X2','C669088','25MHz 10ppm',_1='+3V3',_2='GND',_3='OSC_25M',_4='+3V3'); two(B,'C301',C100N,'100nF','+3V3','GND'); two(B,'R301',R33,'33','OSC_25M','CLK_25M')
for i in range(6): two(B,f'C{302+i}',C100N,'100nF','+1V1','GND')
for i in range(2): two(B,f'C{308+i}',C100N,'100nF','+2V5','GND')
for i in range(13): two(B,f'C{310+i}',C100N,'100nF','+3V3','GND')
two(B,'C323',C10U,'10uF','+1V1','GND'); two(B,'C324',C10U,'10uF','+1V1','GND'); two(B,'C325',C10U,'10uF','+3V3','GND'); two(B,'C326',C10U,'10uF','+3V3','GND')
part(B,'CN7','C492420','ECP5 JTAG',_1='+3V3',_2='GND',_3='FPGA_TCK',_4='FPGA_TMS',_5='FPGA_TDI',_6='FPGA_TDO')   # 관통 패드만. 부품은 붙이지 않는다(DNP)
# ---- SDRAM
B='SDRAM'
part(B,'U7','C62246','W9825G6KH-6'); table('U7','sdram.csv','핀')
for i in range(7): two(B,f'C{331+i}',C100N,'100nF','+3V3','GND')
two(B,'C338',C10U,'10uF','+3V3','GND')
# ---- CAN
B='CAN'
for n in(1,2):
    N=f'CAN{n}_'
    part(B,f'U{n}','C1852061','TCAN1044VDRQ1',_1=N+'TX',_2='GND',_3='+5V',_4=N+'RX',_5='+3V3',_6=N+'L',_7=N+'H',_8='GND')
    part(B,f'CN{n}','C474893',f'CAN{n}',_1=N+'H',_2=N+'L',_3='GND'); part(B,f'D{n}','C552486','PESD2CANFD24V',_1=N+'H',_2=N+'L',_3='GND')
    two(B,f'R4{n}1',R120,'120 0603',N+'H',N+'TERM'); part(B,f'SW{n}','C3293141','120R ON',_1=N+'TERM',_2=N+'L'); two(B,f'R4{n}2',R4K7,'4.7k','+3V3',N+'TX')
    two(B,f'C4{n}1',C1U,'1uF','+5V','GND'); two(B,f'C4{n}2',C100N,'100nF','+5V','GND'); two(B,f'C4{n}3',C100N,'100nF','+3V3','GND')
# ---- 확장 IO.  헤더 - ESD - 33옴 - 74LVC125 - ECP5.  EXT: 커넥터 쪽, BUF: 버퍼 쪽
B='IO'
part(B,'CN5','C492424','EXT IO',_1='+3V3',_2='GND',_13='GND',_14='GND',**{f'_{k+3}':f'EXT{k}' for k in range(10)})
arr(B,'RN4',RA33,'33 x4',*[(f'EXT{k}',f'BUF{k}') for k in range(4)])
arr(B,'RN5',RA33,'33 x4',*[(f'EXT{k}',f'BUF{k}') for k in range(4,8)]); arr(B,'RN6',RA33,'33 x4',('EXT8','BUF8'),('EXT9','BUF9'))
def buf(u,*g):   # 74LVC125: (OE, A, Y) x4
    part(B,u,'C282343','74LVC125ABQ',_7='GND',_14='+3V3',_15='GND')
    for (oe,a,y),(o,i,q) in zip(((1,2,3),(4,5,6),(10,9,8),(13,12,11)),g):
        for p,v in((oe,o),(a,i),(y,q)): NET[u,str(p)]=v
        if q is None: del NET[u,str(y)]; NC.add((u,str(y)))
buf('U12',*[('GND',f'BUF{k}',f'EXT_IN{k+1}') for k in range(4)])
buf('U13',('GND','BUF4','GPIO1_I'),('GND','BUF5','GPIO2_I'),('GPIO1_OE_N','GPIO1_O','BUF4'),('GPIO2_OE_N','GPIO2_O','BUF5'))
buf('U14',('GND','BUF6','GPIO3_I'),('GND','BUF7','GPIO4_I'),('GPIO3_OE_N','GPIO3_O','BUF6'),('GPIO4_OE_N','GPIO4_O','BUF7'))
buf('U15',('GND','TRIG_OUT1','BUF8'),('GND','TRIG_OUT2','BUF9'),('+3V3','GND',None),('+3V3','GND',None))
for k in(1,2): two(B,f'R{504+k}',R10K,'10k',f'TRIG_OUT{k}','GND')   # 버퍼가 늘 켜져 있다. ECP5 가 켜지기 전 출력을 0 으로
for i in range(4): two(B,f'C{501+i}',C100N,'100nF','+3V3','GND')
arr(B,'RN7',RA4K7,'4.7k x4',*[(f'GPIO{k}_OE_N','+3V3') for k in(1,2,3,4)])
arr(B,'RN8',RA100K,'100k x4',*[(f'EXT{k}','GND') for k in range(4)]); arr(B,'RN9',RA100K,'100k x4',*[(f'EXT{k}','GND') for k in range(4,8)])   # 아무것도 안 꽂았을 때 입력이 뜨지 않게
for d,ks in(('D4',(0,1,2,3)),('D5',(4,5,6,7)),('D6',(8,9))):
    part(B,d,'C907837','RCLAMP0524P',_3='GND',_8='GND')
    for k,(p,q) in zip(ks,((1,10),(2,9),(4,7),(5,6))): NET[d,str(p)]=NET[d,str(q)]=f'EXT{k}'
for k in range(1,5): two(B,f'LED{k}','C2297',f'LED{k}',f'LED{k}_A','GND'); two(B,f'R50{k}',R1K,'1k',f'LED{k}_A',f'LED{k}')
NC|={('SW3','1'),('SW3','3'),('SW4','1'),('SW4','3'),('CN3','A8'),('CN3','B8'),('U3','2'),('U4','2'),('U8','4')}|{('RN6',str(k)) for k in(3,4,5,6)}|{('D6',str(k)) for k in(4,5,6,7)}
def nets():
    o={}
    for (r,p),n in NET.items(): o.setdefault(n,[]).append(f'{r}.{p}')
    return o
if __name__=='__main__':
    N=nets(); bad=[(n,v) for n,v in N.items() if len(v)<2]
    for b in bad: print('핀이 하나뿐인 넷',*b)
    print('부품',len(PARTS),'종류',len({v[0] for v in PARTS.values()}),'넷',len(N),'문제',len(bad),'| 조립',len(PARTS)-len(DNP),'종류',len({v[0] for r,v in PARTS.items() if r not in DNP}))
    os.makedirs(H+'/build',exist_ok=True); G={}
    for r,(l,v,b) in PARTS.items():
        if r not in DNP: G.setdefault((l,v),[]).append(r)
    w=csv.writer(open(H+'/build/bom.csv','w',encoding='utf-8-sig')); w.writerow(['LCSC','값','수량','부품'])
    for (l,v),rs in G.items(): w.writerow([l,v,len(rs),' '.join(rs)])
