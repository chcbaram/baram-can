#pragma once
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
typedef unsigned U;
struct Wave{ int nl,ns,dl,ds; long T; std::vector<std::pair<long,int>> e; size_t i=0; int v=1;
 bool load(const char*p){ FILE*f=fopen(p,"r"); int n; if(!f||fscanf(f,"%d %d %d %d %d %ld",&nl,&ns,&dl,&ds,&n,&T)!=6) return false; e.resize(n); for(auto&x:e) if(fscanf(f,"%ld %d",&x.first,&x.second)!=2) return false; fclose(f); return true; }
 int at(long k){ while(i<e.size()&&e[i].first<=k) v=e[i++].second; return v; } };
