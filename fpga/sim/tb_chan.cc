// 채널 하나의 해독 시험: tb_chan <파형> → E 구간 / F ide id fdf brs rtr dlc 데이터 ack 여유 비트
#include "chan.cc"
#include "common.h"
int main(int c,char**v){ Wave w; if(c<2||!w.load(v[1])) return 1; cxxrtl_design::p_chan t; std::vector<U> b; t.p_tx__mcu.set(1u); t.p_nlen.set((U)w.nl); t.p_nsp.set((U)w.ns); t.p_dlen.set((U)w.dl); t.p_dsp.set((U)w.ds);
 for(long k=0;k<w.T;k++){ t.p_rst.set((U)(k<20)); t.p_rx__pin.set((U)w.at(k)); t.p_clk.set(false); if(!(k&1)) t.p_c2.set(false); t.step(); t.p_clk.set(true); if(k&1) t.p_c2.set(true); t.step(); if(!(k&1)) continue;
  if(t.p_ev__byte.get<U>()) b.push_back(t.p_byte__v.get<U>()); if(t.p_ev__id.get<U>()) b.clear(); if(t.p_ev__err.get<U>()) printf("E %u\n",t.p_err__at.get<U>());
  if(t.p_ev__ok.get<U>()){ printf("F %u %u %u %u %u %u ",t.p_ide.get<U>(),t.p_id.get<U>(),t.p_fdf.get<U>(),t.p_brs.get<U>(),t.p_rtr.get<U>(),t.p_dlc.get<U>()); if(b.empty()) printf("-"); for(U x:b) printf("%02x",x); printf(" %u %u %u\n",t.p_acked.get<U>(),t.p_mmin.get<U>(),t.p_mbit.get<U>()); } } }
