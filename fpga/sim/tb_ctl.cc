// 제어용 UART 시험: tb_ctl <씨앗> <횟수>. 레지스터 표를 따로 들고 있다가 답과 견준다. 줄마다: 이름 한 것 틀린 것
#include "core.cc"
#include "uart.h"
static cxxrtl_design::p_core t; static Uart h; static long k=0; static std::mt19937 R; static U rn(U n){ return R()%n; }
static void tick(){ t.p_urx.set((U)h.out()); t.p_clk.set(false); if(!(k&1)) t.p_c2.set(false); t.step(); t.p_clk.set(true); if(k&1) t.p_c2.set(true); t.step(); h.rx(t.p_utx.get<U>()); k++; }
static void run(long n){ while(n-->0) tick(); }
static void nib(U o){ t.p_li.set(o&15u); t.p_sck.set(false); tick(); tick(); t.p_sck.set(true); tick(); tick(); }
static void cs(bool on){ t.p_sck.set(false); tick(); t.p_cs.set((U)!on); tick(); tick(); }
static void wr(U a,U d){ cs(true); nib(8|a>>4); nib(a); nib(0); nib(0); for(int i=28;i>=0;i-=4) nib(d>>i); cs(false); }
static U m[128]; static void send(const std::vector<U>&p){ for(U b:p) h.byte(b); }
static bool wait(size_t n,long lim){ while(h.in.size()<n&&lim-->0) tick(); return h.in.size()>=n; }
static void baud(){ h.bit=200*(1+(int)(rn(61)-30)/1000.); }   // MCU 와 FPGA 의 속도 차이 -3~+3 %
static bool ask(bool w,U a,U d,U&r){ h.in.clear(); baud(); send(pack(w,a,d)); return wait(7,40000)&&reply(h.in,0,(U)w<<7|a,r); }
static U addr(){ return rn(4)?rn(37):rn(128); }
static U lim(U a){ return a<37; }
int main(int c,char**v){ R.seed(atoi(v[1])); int N=atoi(v[2]); U n[8]={0},b[8]={0},r; const char*nm[]={"쓰기","읽기","깨진묶음","끊긴묶음","잡음","링크와함께","이어보내기","상태"};
 t.p_cs.set(1u); t.p_rxp.set(3u); t.p_txm.set(3u); t.p_ext.set(0xA5u); t.p_rst.set(1u); run(40); t.p_rst.set(0u); h.level(0,30000); h.level(1,40000); run(70000);   // 처음에 MCU 핀이 0 으로 있다가 켜진다
 m[64]=0xBCA10001; bool known=false; U bad=0;
 for(int i=0;i<N;i++){ int x=rn(8); n[x]++; U a=addr(),d=R(); bool f=false;
  if(x==0){ f=!ask(true,a,d,r); if(lim(a)) m[a]=d; if(a<65||a>68) f|=r!=m[a]; if(!f){ f=t.p_gpo.get<U>()!=(m[36]>>4&15)||t.p_gpoe.get<U>()!=(m[36]>>8&15); } }
  if(x==1){ f=!ask(false,a,d,r)||((a<65||a>68)&&r!=m[a]); }
  if(x==2){ auto p=pack(true,a,d); int z=8+rn(48); p[z/8]^=1u<<(z%8); h.in.clear(); baud(); send(p); f=wait(1,56000); bad++; }           // 아무 비트나 하나 뒤집는다: 답도 없고 바뀌지도 않아야 한다
  if(x==3){ auto p=pack(true,a,d); p.resize(1+rn(6)); h.in.clear(); baud(); send(p); f=wait(1,56000); bad++; }
  if(x==4){ h.in.clear(); baud(); for(int j=1+rn(12);j>0;j--){ if(rn(2)){ h.level(0,5+rn(85)); h.level(1,300); } else h.byte((R()&255)==0x5A?0:R()&0xBF&~0x10u); } f=wait(1,70000); }
  if(x==5){ a=rn(18)*2; h.in.clear(); baud(); send(pack(true,a,d)); run(rn(30000)); U dn=0; while(h.in.size()<7&&dn<400){ U q=rn(18)*2+1,e=R(); wr(q,e); m[q]=e; dn++; } m[a]=d; f=!wait(7,40000)||!reply(h.in,0,128|a,r)||r!=d; }
  if(x==6){ U a2=rn(37),d2=R(),r2=0; h.in.clear(); baud(); send(pack(true,a%37,d)); send(pack(false,a2,d2)); m[a%37]=d; f=!wait(14,60000)||!reply(h.in,0,128|a%37,r)||r!=d||!reply(h.in,7,a2,r2)||r2!=m[a2]; }
  if(x==7){ f=!ask(false,65,0,r)||r!=bad; f|=!ask(false,68,0,r)||r!=0x3A5; }
  b[x]+=f; run(rn(600)); }
 for(U a=0;a<37;a++){ n[1]++; b[1]+=!ask(false,a,0,r)||r!=m[a]; }
 for(int i=0;i<8;i++) printf("%s %u %u\n",nm[i],n[i],b[i]); }
