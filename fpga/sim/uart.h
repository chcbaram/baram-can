#pragma once
#include <deque>
#include <random>
#include "common.h"
// MCU 의 UART 와 묶음. 시각의 단위는 5 ns(200 박자 = 1비트)
struct Uart{ double bit=200,rest=0,rt=0; std::deque<std::pair<int,double>> q; int line=1,rl=1,rb=-1; U rs=0; std::vector<U> in;
 void level(int v,double t){ q.push_back({v,t}); }
 void byte(U d){ level(0,bit); for(int i=0;i<8;i++) level(d>>i&1,bit); level(1,bit); }
 int out(){ while(rest<=0&&!q.empty()){ line=q.front().first; rest+=q.front().second; q.pop_front(); } if(rest>0) rest-=1; else line=1; return line; }   // 한 박자마다
 void rx(int v){ if(rb<0){ if(rl&&!v){ rb=0; rt=300; rs=0; } } else if((rt-=1)<=0){ if(rb<8){ rs|=(U)v<<rb++; rt+=200; } else { in.push_back(v?rs:999); rb=-1; } } rl=v; }
 bool idle(){ return q.empty()&&rest<=0; } };
static U crc8(const U*b,int n){ U c=255; while(n--){ c^=*b++; for(int i=0;i<8;i++) c=(c<<1^(c&128?7:0))&255; } return c; }
static std::vector<U> pack(bool wr,U a,U d){ U b[5]={(U)wr<<7|a,d>>24,d>>16&255,d>>8&255,d&255}; std::vector<U> r={0x5A}; r.insert(r.end(),b,b+5); r.push_back(crc8(b,5)); return r; }
static bool reply(const std::vector<U>&v,size_t at,U c,U&d){ if(v.size()<at+7||v[at]!=0xA5||v[at+1]!=c||crc8(&v[at+1],5)!=v[at+6]) return false; d=v[at+2]<<24|v[at+3]<<16|v[at+4]<<8|v[at+5]; return true; }
