// 전체 시험: tb_core <CAN1 파형> <CAN2 파형> <씨앗> <시각의 처음 값>. MCU 처럼 4선 링크(50 MHz)로 설정을 쓰고 기록을 읽는다
// 출력: R 기록(16진수) / A 채널 값 시각 = 넣은 에지 / X 값 시각 = 넣은 외부 신호 / P 읽은 값(듣기 전용이 아닌 송신 통과 확인) 틀린 수 / T 트리거 수 / W 도중에 링크로 설정을 쓴 수, 틀린 수 / V 도중에 UART 로 쓰고 되읽은 수, 틀린 수 / S UART 로 읽은 상태(놓침와 버린 묶음, CAN1, CAN2)
#include "core.cc"
#include "uart.h"
static cxxrtl_design::p_core t; static Wave w[2]; static long k=0,base=-1; static unsigned ex=0,rnd; static long nx=0; static long txbad=0; static U tp=0,tn[2]={0,0};
static Uart h; static U ua,ud,vn=0,vbad=0; static bool ub=false; static long ut;
static unsigned rn(){ rnd=rnd*1103515245u+12345u; return rnd>>12; }
static void tick(){ U rx=3; if(base>=0){ rx=(U)(w[0].at(k-base)|w[1].at(k-base)<<1); if(k>=nx){ ex=(ex^(1u<<(rn()%8)))&255; printf("X %u %ld\n",ex,k); nx=k+20+rn()%60000; } }
 U tx=rn()&3; t.p_txm.set(tx); t.p_rxp.set(rx); t.p_ext.set(ex); t.p_urx.set((U)h.out()); t.p_clk.set(false); if(!(k&1)) t.p_c2.set(false); t.step(); if(k>200&&t.p_txp.get<U>()!=tx) txbad++; t.p_clk.set(true); if(k&1) t.p_c2.set(true); t.step(); U g=t.p_trg.get<U>(); for(int i=0;i<2;i++) tn[i]+=(g&~tp)>>i&1; tp=g; h.rx(t.p_utx.get<U>()); k++; }
static long end; static void bg(){ U r; if(k>end-3000) nx=1L<<60; if(ub&&(h.in.size()>=7||k>ut)){ vn++; vbad+=!reply(h.in,0,128|ua,r)||r!=ud; ub=false; } if(!ub){ h.in.clear(); ua=4+rn()%3; ud=rn()*2654435761u; for(U b:pack(true,ua,ud)) h.byte(b); ut=k+60000; ub=true; } }   // 쓰지 않는 규칙 자리에 쉬지 않고 쓴다
static U nib(U o){ t.p_li.set(o&15u); t.p_sck.set(false); tick(); tick(); U r=t.p_lo.get<U>(); t.p_sck.set(true); tick(); tick(); return r; }
static void cs(bool on){ t.p_sck.set(false); tick(); t.p_cs.set((U)!on); tick(); tick(); }
static void wr(U a,U d){ cs(true); nib(8|a>>4); nib(a); nib(0); nib(0); for(int i=28;i>=0;i-=4) nib(d>>i); cs(false); }
int main(int c,char**v){ if(c<5||!w[0].load(v[1])||!w[1].load(v[2])) return 1; rnd=atoi(v[3]); t.p_cs.set(1u); t.p_rst.set(1u); for(int i=0;i<40;i++) tick(); t.p_rst.set(0u); for(int i=0;i<40;i++) tick();
 for(int n=0;n<2;n++){ wr(32+2*n,(U)(w[n].ns<<16|w[n].nl)); wr(33+2*n,(U)(w[n].ds<<16|w[n].dl)); } for(U n=0;n<2;n++){ wr(16*n+2,0x80000000u|n<<29); wr(16*n+3,1u); }   // 규칙 하나씩: 모든 11비트(CAN1), 29비트(CAN2) ID 의 첫 데이터에서 트리거
 wr(36,0x7003u|0x5a0u); for(int i=0;i<20;i++) tick(); printf("G %u %u\n",t.p_gpo.get<U>(),t.p_gpoe.get<U>());
 if(k&1) tick(); unsigned long long s=strtoull(v[4],0,0); t.p_now.curr.set(s); t.p_now.next.set(s); printf("B %ld %llu\n",k,s); base=k+50; nx=base+100; long T=base+std::max(w[0].T,w[1].T)+20000; end=T;
 for(int n=0;n<2;n++) for(auto&x:w[n].e) printf("A %d %d %ld\n",n,x.second,base+x.first);
 U wn=0,wbad=0; while(k<T){ bg(); if(!t.p_irq.get<U>()){ tick(); continue; } cs(true); nib(0); nib(0); nib(0); nib(0); for(int m=0;m<256;m++){ U d=0; for(int i=0;i<8;i++) d=d<<4|nib(0); if(d==0x9C000000u) break; printf("R %08x\n",d); } cs(false);
  U g=rn()&255; wr(36,0x7003u|g<<4); for(int i=0;i<16;i++) tick(); wn++; if((t.p_gpo.get<U>()|t.p_gpoe.get<U>()<<4)!=g) wbad++; }   // 기록을 읽는 사이사이에 설정을 바꾼다
 while(ub){ if(h.in.size()>=7||k>ut){ U r; vn++; vbad+=!reply(h.in,0,128|ua,r)||r!=ud; ub=false; } tick(); } U st[3]; for(U a=65;a<68;a++){ U&r=st[a-65]; r=~0u; h.in.clear(); for(int i=0;i<3000;i++) tick(); for(U b:pack(false,a,0)) h.byte(b); for(long e=k+60000;k<e&&h.in.size()<7;) tick(); if(!reply(h.in,0,a,r)) vbad++; }
 printf("S %u %u %u\nP %ld\nT %u %u\nW %u %u\nV %u %u\n",st[0],st[1],st[2],txbad,tn[0],tn[1],wn,wbad,vn,vbad); }
