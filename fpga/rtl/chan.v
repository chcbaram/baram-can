// 채널 하나: 표본, 해독, 규칙 4개, 송신 스위치
// block 이 1 이면 아무것도 보내지 않는다(듣기 전용). 평소에는 MCU 의 송신이 그대로 지나간다
module chan(input clk, input c2, input rst, input rx_pin, input tx_mcu, output tx_pin, input block, input [11:0] nlen,nsp,dlen,dsp,
  input [4*97-1:0] rules, output reg trig, output rxs, output edg, output ev_id,ev_byte,ev_ok,ev_err, output [28:0] id, output ide,fdf,brs,rtr,acked, output [3:0] dlc,
  output [7:0] byte_v, output [5:0] byte_i, output [11:0] mmin, output [9:0] mbit, output [3:0] err_at, output reg inj);
reg r0,r1,r2; always @(posedge clk) begin r0<=rx_pin; r1<=r0; r2<=r1; end assign rxs=r1; assign edg=r1^r2;
wire bs,nd; wire [9:0] nb;
can_dec d(.clk(clk),.c2(c2),.rst(rst),.rxi(r1),.nlen(nlen),.nsp(nsp),.dlen(dlen),.dsp(dsp),.ev_id(ev_id),.ev_byte(ev_byte),.ev_ok(ev_ok),.ev_err(ev_err),.id(id),.ide(ide),.fdf(fdf),.brs(brs),.rtr(rtr),.acked(acked),.dlc(dlc),.byte_v(byte_v),.byte_i(byte_i),.mmin(mmin),.mbit(mbit),.err_at(err_at),.bit_start(bs),.nx_bit(nb),.nx_data(nd));
// 규칙 97비트: 켬, 트리거, 끼어들기, 29비트 ID 인가, ID(29), 마스크(29), 볼 바이트 번호(6), 값(8), 마스크(8), 끼어들 데이터 비트 번호(9), 비트 수(4)
// ID 와 데이터가 맞으면 트리거, ID 가 맞으면 정한 비트부터 0 을 낸다
reg [3:0] hit,pend,tr; reg idq,e2,by1,by2,byq,clr; genvar i; wire [3:0] il[0:3];
generate for(i=0;i<4;i=i+1) begin:R wire [96:0] q=rules[i*97+:97]; wire en=q[96],at=q[95],ai=q[94],qi=q[93]; wire [28:0] qid=q[92:64],qm=q[63:35]; wire [5:0] bi=q[34:29]; wire [7:0] bv=q[28:21],bm=q[20:13]; wire [8:0] ib=q[12:4]; assign il[i]=q[3:0];
 reg eq,bq,ie; reg [5:0] ep; reg [2:0] bp; always @(posedge c2) begin
  ep[0]<=((id[5:0]^qid[5:0])&qm[5:0])==0; ep[1]<=((id[11:6]^qid[11:6])&qm[11:6])==0; ep[2]<=((id[17:12]^qid[17:12])&qm[17:12])==0; ep[3]<=((id[23:18]^qid[23:18])&qm[23:18])==0; ep[4]<=((id[28:24]^qid[28:24])&qm[28:24])==0; ep[5]<=ide==qi&&en; eq<=&ep;
  if(clr) hit[i]<=0; else if(idq) hit[i]<=eq;
  ie<=nb[8:0]==ib&&!nb[9]; pend[i]<=hit[i]&&ai&&nd&&ie;
  bp[0]<=((byte_v[3:0]^bv[3:0])&bm[3:0])==0; bp[1]<=((byte_v[7:4]^bv[7:4])&bm[7:4])==0; bp[2]<=byte_i==bi; bq<=&bp; tr[i]<=hit[i]&&at&&byq&&bq; end end endgenerate
reg e1; reg [3:0] n; reg [7:0] ts;
always @(posedge c2) begin e1<=ev_id; e2<=e1; idq<=e2; by1<=ev_byte; by2<=by1; byq<=by2; clr<=ev_ok|ev_err|rst; if(|tr) ts<=200; else if(ts!=0) ts<=ts-1; trig<=ts!=0;
 if(rst) ts<=0; end
reg pa; reg [3:0] pl; always @(posedge c2) begin pa<=|pend; pl<=pend[0]?il[0]:pend[1]?il[1]:pend[2]?il[2]:il[3]; end
always @(posedge clk) begin if(bs) begin if(pa) begin inj<=1; n<=pl; end else if(n<=1) inj<=0; else n<=n-1; end
 if(rst) begin inj<=0; n<=0; end end
assign tx_pin=(tx_mcu|block)&~inj;
endmodule
