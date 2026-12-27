// 끼어들기 시험: tb_inject <파일>...  파일: 규칙 4개(16진수 104자) 비트길이 읽는자리 비트수 막음 / 비트들. 버스 = 장치의 비트 AND 보드가 낸 값(트랜시버 왕복 210 ns 뒤)
#include "chan.cc"
#include "common.h"
int main(int c,char**v){ for(int a=1;a<c;a++){ FILE*f=fopen(v[a],"r"); char rs[128]; int nl,ns,n,bl; if(!f||fscanf(f,"%127s %d %d %d %d",rs,&nl,&ns,&n,&bl)!=5) return 1; std::vector<int> b(n),d(42,1); for(int&x:b) if(fscanf(f,"%d",&x)!=1) return 1; fclose(f);
 cxxrtl_design::p_chan t; for(int i=0;i<13;i++) t.p_rules.data[i]=(uint32_t)strtoul(std::string(rs+96-8*i,8).c_str(),0,16); t.p_nlen.set((U)nl); t.p_nsp.set((U)ns); t.p_dlen.set(100u); t.p_dsp.set(75u); t.p_block.set((U)bl);
 std::string fl; int tr=0,pt=0,ok=0,er=0,txbad=0; U m=1; for(long k=0;k<(long)n*nl;k++){ int i=k/nl,bus=b[i]&d[k%42]; if(k%nl==ns&&bus!=b[i]) fl+=std::to_string(i)+",";
  m=bl?(U)((k/137)&1):1u; t.p_tx__mcu.set(m); t.p_rst.set((U)(k<20)); t.p_rx__pin.set((U)bus); t.p_clk.set(false); if(!(k&1)) t.p_c2.set(false); t.step(); t.p_clk.set(true); if(k&1) t.p_c2.set(true); t.step();
  U x=t.p_tx__pin.get<U>(); d[k%42]=x; if(bl&&x!=1u) txbad++; U g=t.p_trig.get<U>(); if(g&&!pt) tr++; pt=g; if(k&1){ ok+=t.p_ev__ok.get<U>(); er+=t.p_ev__err.get<U>(); } }
 printf("flip=%s trig=%d ok=%d err=%d txbad=%d\n",fl.c_str(),tr,ok,er,txbad); } }
