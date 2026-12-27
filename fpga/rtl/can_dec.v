// 받기 전용 CAN / CAN-FD 해독기
//   앞부분(clk, 200 MHz): 에지를 찾고, 비트를 나누고, 읽는 순간과 여유를 잰다
//   뒷부분(c2, 100 MHz) : 비트의 자리를 세어 ID, 데이터, CRC, ACK 로 읽는다
// 두 시계는 같은 PLL 에서 나와 에지가 맞아 있어야 한다. 가장 빠른 8 Mbps 도 한 비트가 c2 로 12박자라 여유가 있다.
// nlen, nsp: 느린 구간의 비트 길이와 읽는 자리(5 ns 단위). dlen, dsp: 빠른 구간
module can_dec(
  input clk, input c2, input rst, input rxi,              // rx 는 clk 에 맞춘 값
  input [11:0] nlen, nsp, dlen, dsp,
  output reg ev_id, ev_byte, ev_ok, ev_err,              // c2 한 박자. ID 를 다 읽음 / 데이터 한 바이트 / 정상 끝 / 오류
  output reg [28:0] id, output reg ide, fdf, brs, rtr, acked, output reg [3:0] dlc,
  output reg [7:0] byte_v, output reg [5:0] byte_i,
  output reg [11:0] mmin, output reg [9:0] mbit,         // 이 메시지에서 가장 작은 여유와 그 비트(시작이 0, 끼운 비트도 셈)
  output reg [3:0] err_at,                               // 오류가 난 구간(아래 상태 번호)
  output bit_start, output reg [9:0] nx_bit, output reg nx_data);   // 끼어들기용: 비트의 시작, 다음에 올 데이터 비트의 번호
localparam WAIT=0,IDLE=1,IDA=2,R1=3,IDE=4,IDB=5,R2=6,FDF=7,R0=8,BRS=9,ESI=10,DLC=11,DATA=12,CRC=13,CRCD=14,TAIL=15;
// WAIT 1 이 11번 이어지기를 기다림, IDLE 쉬는 중, IDA/IDB ID 앞 11/뒤 18, CRCD CRC 구분, TAIL ACK·구분·끝

// ---- 앞부분
reg rxd,lastb,synced,fast,samp,wrap,tog,b0,f1; reg [11:0] bc,lenm,spr,dsp1,nsp1,since,mv0;
reg idle,waitst,pre_fast,pre_slow,f0;                    // 뒷부분이 알려 주는 상태
reg rx,fall,edg,rl; reg [11:0] rv; wire lb=samp?rxd:lastb;   // fall, edg 는 rxd 와 rx 의 비교를 한 박자 미리 해 둔 것
wire sync=(fall&lb&(~synced|samp|idle))|(waitst&edg);    // 1->0 에서 비트의 시작을 다시 맞춘다(한 비트에 한 번)
wire gof=samp&pre_fast&rxd, gos=samp&pre_slow;           // BRS 에서 빠르게, CRC 구분에서 느리게
assign bit_start=sync|wrap;
always @(posedge clk) begin
  rx<=rxi; fall<=rx&~rxi; edg<=rx^rxi; rxd<=rx; dsp1<=dsp+3; nsp1<=nsp+3; lenm<=fast?dlen-2:nlen-2; spr<=fast?dsp:nsp;
  samp<=bc==spr&&!sync&&!gof&&!gos&&!rl; wrap<=bc==lenm&&!sync&&!gof&&!gos&&!rl;
  since<=edg?1:(since[11]?since:since+1);                // 마지막 에지부터 지난 시간
  rl<=sync|gof|gos; rv<=sync?12'd2:gof?dsp1:nsp1; if(rl) bc<=rv; else if(wrap) bc<=0; else bc<=bc+1;
  f1<=f0; if(f1) fast<=0; else if(gof) fast<=1; else if(gos) fast<=0;
  if(samp) begin lastb<=rxd; tog<=~tog; b0<=rxd; mv0<=since; end
  if(sync) synced<=1; else if(samp) synced<=0;
  if(rst) begin fast<=0; bc<=0; rl<=0; lastb<=1; synced<=0; samp<=0; wrap<=0; tog<=0; end
end

// ---- 뒷부분
reg [3:0] st,est,stn; reg [9:0] cnt,nbits,nbit,mn; reg [11:0] mv; reg t1,s1,b1,b2,m1,m2,inf,ci,cz,cs,stw,terr,e0,e1,e2,e3,e4;
reg [2:0] run,sc,fs; reg last,big,scf,stuffdue,crcz,dynr,fdcrc,crcst,sceq,sclsb,c0,c1,c3,c7,c8,c10,c14,c17r,cb,cn,fs4; reg [3:0] scv;
reg [14:0] c15; reg [16:0] c17; reg [20:0] c21; reg [6:0] nbytes;
wire dyn=(st>=IDA&&st<=DATA)||((st==CRC||st==CRCD)&&!fdf);   // 같은 값 5번 뒤에 끼운 비트가 있는 구간
wire [2:0] g=sc^(sc>>1); wire [3:0] scx={g,^g};              // CAN-FD 의 끼운 비트 수(그레이 부호와 짝수 패리티)
function [14:0] f15(input [14:0] c,input b); f15={c[13:0],1'b0}^((b^c[14])?15'h4599:15'h0); endfunction
function [16:0] f17(input [16:0] c,input b); f17={c[15:0],1'b0}^((b^c[16])?17'h1685B:17'h0); endfunction
function [20:0] f21(input [20:0] c,input b); f21={c[19:0],1'b0}^((b^c[20])?21'h102899:21'h0); endfunction
always @* if(!dlc[3]) nbytes=dlc; else if(!fdf) nbytes=8; else case(dlc[2:0]) 0:nbytes=8;1:nbytes=12;2:nbytes=16;3:nbytes=20;4:nbytes=24;5:nbytes=32;6:nbytes=48;7:nbytes=64; endcase
always @(posedge c2) begin
  t1<=tog; s1<=t1!=tog; if(t1!=tog) begin b1<=b0; mv<=mv0; mn<=nbit; end f0<=terr;
  // 다음 비트까지 바뀌지 않는 판단은 미리 해 둔다(속도)
  pre_fast<=st==BRS&&!stuffdue; pre_slow<=st==CRCD&&fast; stuffdue<=dyn&&run==5; crcz<=fdf?(big?c21==0:c17==0):c15==0;
  idle<=st==IDLE; waitst<=st==WAIT; inf<=st!=IDLE&&st!=WAIT&&st!=TAIL; dynr<=dyn; fdcrc<=st==CRC&&fdf&&fs==0; crcst<=st<=CRC;
  c0<=cnt==0; c1<=cnt==1; c3<=cnt==3; c7<=cnt[2:0]==7; c8<=cnt==8; c10<=cnt==10; c14<=cnt==14; c17r<=cnt==17; cb<=cnt==(big?20:16); cn<=cnt==nbits; fs4<=fs==4;
  sceq<=scv[2:0]==scx[3:1]; sclsb<=scx[0]; nbits<={nbytes,3'b0}-1; big<=nbytes>16;
  // 값이 바뀐 비트마다 여유(읽는 순간 - 마지막 에지)의 최솟값
  if(s1) b2<=b1; m1<=s1&&b1!=b2&&inf; m2<=m1&&mv<mmin; if(m2) begin mmin<=mv; mbit<=mn; end
  ev_id<=0; ev_byte<=0; ev_ok<=0; ev_err<=0; nx_data<=st==DATA&&!stuffdue; nx_bit<=cnt;
  e0<=0; e1<=0; e2<=0; e3<=0; e4<=0; ci<=0; cz<=0; cs<=0; stw<=0;
  if(stw|cz) cnt<=0; else if(cs) cnt<=1; else if(ci) cnt<=cnt+1; if(stw) st<=stn;
  if(s1) begin
    nbit<=nbit+1;
    if(st==WAIT) begin if(b1) ci<=1; else cz<=1; if(b1&&c10) begin stw<=1; stn<=IDLE; end end
    else if(st==IDLE) begin if(!b1) begin stw<=1; stn<=IDA; run<=1; last<=0; sc<=0; nbit<=1; mmin<=12'hfff; mbit<=0; c15<=0; c17<=f17(17'h10000,0); c21<=f21(21'h100000,0); fdf<=0; brs<=0; ide<=0; rtr<=0; acked<=0; id<=0; end end
    else if(stuffdue) begin
      e0<=b1==last; run<=1; last<=b1; sc<=sc+1; c17<=f17(c17,b1); c21<=f21(c21,b1); end
    else if(fdcrc) begin e0<=b1==last; last<=b1; fs<=1; end
    else begin
      if(dynr) run<=b1==last?run+1:1; last<=b1;
      if(crcst) begin c15<=f15(c15,b1); c17<=f17(c17,b1); c21<=f21(c21,b1); end
      ci<=1;
      case(st)
      IDA: begin id<={id[27:0],b1}; if(c10) begin stw<=1; stn<=R1; end end
      R1: begin rtr<=b1; stw<=1; stn<=IDE; end
      IDE: begin ide<=b1; stw<=1; stn<=b1?IDB:FDF; ev_id<=!b1; end
      IDB: begin id<={id[27:0],b1}; if(c17r) begin stw<=1; stn<=R2; end end
      R2: begin rtr<=b1; stw<=1; stn<=FDF; ev_id<=1; end
      FDF: begin fdf<=b1; stw<=1; stn<=(b1||ide)?R0:DLC; end
      R0: begin e1<=fdf&&b1; stw<=1; stn<=fdf?BRS:DLC; end
      BRS: begin brs<=b1; stw<=1; stn<=ESI; end
      ESI: begin stw<=1; stn<=DLC; end
      DLC: begin dlc<={dlc[2:0],b1}; if(c3) begin fs<=0; scf<=1; stw<=1; stn<=({dlc[2:0],b1}==0||(rtr&&!fdf))?CRC:DATA; end end
      DATA: begin byte_v<={byte_v[6:0],b1}; if(c7) begin ev_byte<=1; byte_i<=cnt[8:3]; end if(cn) begin stw<=1; stn<=CRC; end end
      CRC: begin fs<=fs4?0:fs+1;
        if(!fdf) begin if(c14) begin stw<=1; stn<=CRCD; end end
        else if(scf) begin scv<={scv[2:0],b1}; if(c3) begin cz<=1; scf<=0; e2<=!sceq||b1!=sclsb; end end
        else if(cb) begin stw<=1; stn<=CRCD; end end
      CRCD: begin stw<=1; stn<=TAIL; e3<=!b1||!crcz; end
      TAIL: begin if(c0) acked<=!b1; else if(c1&&!b1&&fdf) cs<=1; else if(!b1) e4<=1; else if(c8) begin ev_ok<=1; stw<=1; stn<=IDLE; end end
      endcase
    end
  end
  terr<=e0|e1|e2|e3|e4; if(s1) est<=st; if(terr) begin ev_err<=1; err_at<=est; st<=WAIT; cnt<=0; end
  if(rst) begin st<=WAIT; cnt<=0; s1<=0; t1<=0; run<=0; m1<=0; m2<=0; terr<=0; stw<=0; ci<=0; cz<=0; cs<=0; b2<=1; f0<=0; end
end
endmodule
