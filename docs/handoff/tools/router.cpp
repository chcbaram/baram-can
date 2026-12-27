// 2 신호층(탑,바텀) 협상식 배선기. 격자 0.1mm, 선 0.1/간격 0.1, 비아 0.45/0.2 관통. 내층은 GND/전원 면.
#include <bits/stdc++.h>
using namespace std; const double G=.1; int X,Y; struct Pad{double x,y,w,h;int n;double th;};
int main(int c,char**v){ double W,H;int np,nn,nh;ifstream f("route.txt");f>>W>>H>>np>>nn>>nh;vector<Pad>P(np);for(auto&p:P)f>>p.x>>p.y>>p.w>>p.h>>p.n>>p.th;
 vector<vector<int>>N(nn);vector<int>sink(nn);for(int i=0;i<nn;i++){int k;f>>k;N[i].resize(k);for(auto&a:N[i])f>>a;f>>sink[i];}
 vector<array<double,3>>Ho(nh);for(auto&h:Ho)f>>h[0]>>h[1]>>h[2];
 X=lround(W/G)+1;Y=lround(H/G)+1;int S=X*Y;auto id=[&](int x,int y){return y*X+x;};
 // 고정 장애물: -1 없음, >=0 그 넷만, -2 아무도 못 감
 vector<int>bt[2],bv(S,-1);for(auto&b:bt)b.assign(S,-1);auto mk=[&](int&a,int n){if(n<0)a=-2;else if(a==-1)a=n;else if(a!=n)a=-2;};
 auto rect=[&](vector<int>&b,const Pad&p,double e){for(int y=max(0.,floor((p.y-p.h/2-e)/G));y<=min(Y-1.,ceil((p.y+p.h/2+e)/G));y++)for(int x=max(0.,floor((p.x-p.w/2-e)/G));x<=min(X-1.,ceil((p.x+p.w/2+e)/G));x++){
   double dx=max(0.,fabs(x*G-p.x)-p.w/2),dy=max(0.,fabs(y*G-p.y)-p.h/2);if(hypot(dx,dy)<e-1e-6)mk(b[id(x,y)],p.n);}};
 for(auto&p:P){rect(bt[0],p,.15);if(p.th>0)rect(bt[1],p,.15);rect(bv,p,.325);
   {Pad q=p;q.n=-1; if(p.th>0)rect(bv,q,.225+.1);else rect(bv,q,.0);}} // 패드 안 비아 금지
 for(int y=0;y<Y;y++)for(int x=0;x<X;x++){double a=x*G,b=y*G,e=min(min(a,W-a),min(b,H-b));bool t=e<.25,vv=e<.45;
   for(double cx:{3.,W-3})for(double cy:{3.,H-3})if((cx<9?a<3:a>W-3)&&(cy<9?b<3:b>H-3)){double d=3-hypot(a-cx,b-cy);t|=d<.25;vv|=d<.45;}
   for(auto&h:Ho){double d=hypot(a-h[0],b-h[1]);t|=d<h[2]-.25;vv|=d<h[2]-.1;} if(t)bt[0][id(x,y)]=bt[1][id(x,y)]=-2;if(vv)bv[id(x,y)]=-2;}
 vector<unsigned short>oT[2],oV(S,0);vector<float>hT[2],hV(S,0);for(int l=0;l<2;l++)oT[l].assign(S,0),hT[l].assign(S,0);
 vector<pair<int,int>>dT,dTV,dVV;for(int y=-6;y<=6;y++)for(int x=-6;x<=6;x++){int d=x*x+y*y;if(d<4)dT.push_back({x,y});if(d<14.05)dTV.push_back({x,y});if(d<30.2)dVV.push_back({x,y});}
 struct R{vector<int>t,v;};vector<R>Rt(nn);vector<array<vector<int>,3>>St(nn);
 auto stamp=[&](int n,int s){if(s>0){auto&A=St[n];for(auto&a:A)a.clear();for(int t:Rt[n].t){int l=t/S,q=t%S,x=q%X,y=q/X;for(auto&d:dT){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<X&&b<Y)A[l].push_back(id(a,b));}for(auto&d:dTV){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<X&&b<Y)A[2].push_back(id(a,b));}}
   for(int q:Rt[n].v){int x=q%X,y=q/X;for(auto&d:dTV){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<X&&b<Y)A[0].push_back(id(a,b)),A[1].push_back(id(a,b));}for(auto&d:dVV){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<X&&b<Y)A[2].push_back(id(a,b));}}
   for(auto&a:A){sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());}}
  for(int l=0;l<2;l++)for(int q:St[n][l])oT[l][q]+=s;for(int q:St[n][2])oV[q]+=s;};
 vector<float>g(2*S);vector<int>from(2*S),seen(2*S,0);int st=0;double pres=.6;double VC=atof(c>1?v[1]:"12");
 auto route=[&](int n)->bool{R r;vector<int>tree;auto cellsOf=[&](int p,vector<int>&o){auto&q=P[p];for(int y=ceil((q.y-q.h/2)/G-1e-6);y<=floor((q.y+q.h/2)/G+1e-6);y++)for(int x=ceil((q.x-q.w/2)/G-1e-6);x<=floor((q.x+q.w/2)/G+1e-6);x++)if(x>=0&&y>=0&&x<X&&y<Y)for(int l=0;l<(q.th>0?2:1);l++)if(bt[l][id(x,y)]==n)o.push_back(l*S+id(x,y));};
  vector<int>left(N[n].begin()+1,N[n].end());cellsOf(N[n][0],tree);if(sink[n])left={-1};
  while(left.size()){int bi=0;if(!sink[n]){double bd=1e9;for(int i=0;i<(int)left.size();i++)for(int t:tree){double d=hypot(P[left[i]].x-(t%S)%X*G,P[left[i]].y-(t%S)/X*G);if(d<bd)bd=d,bi=i;}}
   int tp=left[bi];left.erase(left.begin()+bi);st++;vector<int>tgt;double x0=0,x1=0,y0=0,y1=0;static vector<int>isT;if(isT.empty())isT.assign(2*S,0);if(tp>=0){cellsOf(tp,tgt);if(tgt.empty())return false;for(int t:tgt)isT[t]=st;auto&q=P[tp];x0=(q.x-q.w/2)/G;x1=(q.x+q.w/2)/G;y0=(q.y-q.h/2)/G;y1=(q.y+q.h/2)/G;}
   auto hh=[&](int q){if(tp<0)return 0.;double x=q%X,y=q/X,dx=max(max(x0-x,x-x1),0.),dy=max(max(y0-y,y-y1),0.);return max(dx,dy)+.414*min(dx,dy);};
   priority_queue<pair<float,int>,vector<pair<float,int>>,greater<>>pq;for(int t:tree){g[t]=0;seen[t]=st;from[t]=-1;pq.push({(float)hh(t%S),t});}int end=-1;bool vend=false;
   while(pq.size()){auto [d,a]=pq.top();pq.pop();int l=a/S,q=a%S;if(d>g[a]+hh(q)+1e-3)continue;if(tp>=0&&isT[a]==st){end=a;break;}if(tp<0&&a!=from[a]&&from[a]==-7){end=a;break;}
    int x=q%X,y=q/X;for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)if(dx||dy){int a2=x+dx,b2=y+dy;if(a2<0||b2<0||a2>=X||b2>=Y)continue;int q2=id(a2,b2);if(bt[l][q2]!=-1&&bt[l][q2]!=n)continue;float w=(dx&&dy?1.414f:1.f)*(1+hT[l][q2])*(1+pres*oT[l][q2]);float ng=g[a]+w;int k=l*S+q2;if(seen[k]!=st||ng<g[k]-1e-4){seen[k]=st;g[k]=ng;from[k]=a;pq.push({ng+(float)hh(q2),k});}}
    if(bv[q]==-1||bv[q]==n){int k=(1-l)*S+q;bool ok=bt[1-l][q]==-1||bt[1-l][q]==n;if(ok){float ng=g[a]+VC*(1+hV[q])*(1+pres*oV[q]);if(tp<0){if(seen[k]!=st||ng<g[k]){seen[k]=st;g[k]=ng;from[k]=a;/*끝 표시*/ if(end<0||ng<g[end]){} pq.push({ng,k});static vector<int>vm;}}
       else if(seen[k]!=st||ng<g[k]-1e-4){seen[k]=st;g[k]=ng;from[k]=a;pq.push({ng+(float)hh(q),k});}}}
    if(tp<0&&l==1){end=a;break;}}
   if(end<0)return false;for(int a=end;a>=0;a=from[a]){r.t.push_back(a);tree.push_back(a);if(from[a]>=0&&from[a]/S!=a/S)r.v.push_back(a%S);}}
  Rt[n]=r;return true;};
 vector<int>ord(nn);iota(ord.begin(),ord.end(),0);auto len=[&](int n){double a=1e9,b=-1e9,cc=1e9,d=-1e9;for(int p:N[n])a=min(a,P[p].x),b=max(b,P[p].x),cc=min(cc,P[p].y),d=max(d,P[p].y);return b-a+d-cc;};sort(ord.begin(),ord.end(),[&](int a,int b){return len(a)<len(b);});
 vector<char>fail(nn,0);auto bad=[&](int n){for(int t:Rt[n].t)if(oT[t/S][t%S]>1)return true;for(int q:Rt[n].v)if(oV[q]>1)return true;return false;};
 int it;int nb=0;for(it=0;it<atoi(c>2?v[2]:"120");it++){nb=0;int nf=0;for(int n:ord){if(it&&!fail[n]&&!bad(n))continue;if(Rt[n].t.size())stamp(n,-1);Rt[n]={};fail[n]=!route(n);if(!fail[n])stamp(n,1);}
  for(int n=0;n<nn;n++){nf+=fail[n];nb+=!fail[n]&&bad(n);}long ov=0;for(int l=0;l<2;l++)for(int i=0;i<S;i++)if(oT[l][i]>1&&bt[l][i]!=-2){bool u=true;if(u)hT[l][i]+=.0f;}
  for(int n=0;n<nn;n++)if(!fail[n]){for(int t:Rt[n].t)if(oT[t/S][t%S]>1)hT[t/S][t%S]+=.6,ov++;for(int q:Rt[n].v)if(oV[q]>1)hV[q]+=.6,ov++;}
  if(it%10==0||nb+nf==0)fprintf(stderr,"it %d 충돌넷 %d 실패 %d 겹침 %ld\n",it,nb,nf,ov);if(!nb&&!nf)break;pres=min(pres*1.25,60.);if(it==0)for(int n=0;n<nn;n++)if(fail[n])fprintf(stderr,"fail %d\n",n);}
 ofstream o("out.txt");for(int n=0;n<nn;n++){o<<n<<" "<<(int)fail[n]<<" "<<bad(n)<<" "<<Rt[n].t.size();for(int t:Rt[n].t)o<<" "<<t/S<<" "<<(t%S)%X<<" "<<(t%S)/X;o<<" "<<Rt[n].v.size();for(int q:Rt[n].v)o<<" "<<q%X<<" "<<q/X;o<<"\n";}
 printf("미해결 %d\n",nb+(int)count(fail.begin(),fail.end(),1));}
