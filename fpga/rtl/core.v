// 두 채널, 외부 신호, 기록, MCU 링크. PLL 과 핀(3상태)은 top 에 있다
// 링크(4선): 명령 2 니블, 쉼 2 니블, 그다음 8 니블씩 되풀이. 명령 bit7=1 이면 설정 쓰기(bit5:0 주소, 한 단어마다 +1), 0 이면 기록 읽기
// 설정: 0~15 CAN1 규칙(4단어씩), 16~31 CAN2 규칙, 32/34 {읽는 자리, 비트 길이} 느린 구간 CAN1/CAN2, 33/35 빠른 구간
//       36 [1:0] 해독 켬 [3:2] 송신 막음 [7:4] GPIO 출력값 [11:8] GPIO 출력 켬 [13:12] 에지 기록 켬 [14] 외부 신호 기록 켬
// 기록(32비트): 00 채널 값 시각28 = 에지 / 01 외부신호8 시각22 / 11 채널 ID29 / 10 채널 종류3 값26
//       종류 0 11비트 ID, 1 {번호6, 데이터8}, 2 {정상, FD, BRS, RTR, ACK, DLC4, 오류구간4, 여유12}, 3 여유가 가장 작은 비트, 4 시각의 위쪽 12비트, 5 기록을 놓침, 7 빈 칸
module efifo #(parameter W=30)(input clk, input we, input [W-1:0] d, input c2, input re, output [W-1:0] q, output ne, output reg ovf, input rst);
reg [W-1:0] m[0:15]; reg [4:0] wp,wg,g1,rp; wire [4:0] wn=wp+1; reg [4:0] rs; integer i;
reg [4:0] wb; always @* for(i=4;i>=0;i=i-1) wb[i]=i==4?g1[4]:wb[i+1]^g1[i];
always @(posedge clk) begin rs<=rp; ovf<=0; if(we) begin if(wp[3:0]==rs[3:0]&&wp[4]!=rs[4]) ovf<=1; else begin m[wp[3:0]]<=d; wp<=wn; wg<=wn^(wn>>1); end end if(rst) begin wp<=0; wg<=0; end end
always @(posedge c2) begin g1<=wg; if(re) rp<=rp+1; if(rst) rp<=0; end
assign q=m[rp[3:0]], ne=wb!=rp;
endmodule

module core(input clk, input c2, input rst, input sck, input cs, input [3:0] li, output [3:0] lo, output reg loe, output reg irq, input sync,
  input [1:0] rxp, input [1:0] txm, output [1:0] txp, input [7:0] ext, output reg [3:0] gpo, output reg [3:0] gpoe, output [1:0] trg, output reg [3:0] led);
// ---- 링크: 설정
reg [3:0] nc; reg [7:0] cmd; reg [27:0] sh; reg [31:0] cfg[0:36]; integer i; initial for(i=0;i<37;i=i+1) cfg[i]=0;
always @(posedge sck or posedge cs) if(cs) nc<=0; else nc<=nc==11?4:nc+1;
always @(posedge sck) begin
  if(nc<2) cmd<={cmd[3:0],li}; else if(nc==11) cmd[5:0]<=cmd[5:0]+1; sh<={sh[23:0],li};
  if(nc==11&&cmd[7]) cfg[cmd[5:0]]<={sh,li};
end
wire [1183:0] cv; genvar n; generate for(n=0;n<37;n=n+1) begin:C assign cv[n*32+:32]=cfg[n]; end endgenerate
wire [31:0] ctl=cv[36*32+:32]; reg [31:0] ct; always @(posedge c2) ct<=ctl;
// ---- 두 채널
reg [39:0] now; always @(posedge clk) now<=rst?0:now+1;
wire [1:0] rxs,edg,eid,eby,eok,eer,ide,fdf,brs,rtr,ack,inj; wire [57:0] id; wire [7:0] dlc,eat; wire [15:0] bv; wire [11:0] bi; wire [23:0] mm; wire [19:0] mb;
generate for(n=0;n<2;n=n+1) begin:H wire [387:0] ru; for(genvar r=0;r<4;r=r+1) assign ru[r*97+:97]=cv[(n*4+r)*128+:97];
  chan c(.clk(clk),.c2(c2),.rst(rst|~ct[n]),.rx_pin(rxp[n]),.tx_mcu(txm[n]),.tx_pin(txp[n]),.block(ct[2+n]),.nlen(cv[(32+2*n)*32+:12]),.nsp(cv[(32+2*n)*32+16+:12]),.dlen(cv[(33+2*n)*32+:12]),.dsp(cv[(33+2*n)*32+16+:12]),
    .rules(ru),.trig(trg[n]),.rxs(rxs[n]),.edg(edg[n]),.ev_id(eid[n]),.ev_byte(eby[n]),.ev_ok(eok[n]),.ev_err(eer[n]),.id(id[n*29+:29]),.ide(ide[n]),.fdf(fdf[n]),.brs(brs[n]),.rtr(rtr[n]),.acked(ack[n]),.dlc(dlc[n*4+:4]),
    .byte_v(bv[n*8+:8]),.byte_i(bi[n*6+:6]),.mmin(mm[n*12+:12]),.mbit(mb[n*10+:10]),.err_at(eat[n*4+:4]),.inj(inj[n])); end endgenerate
// ---- 기록: 시각은 200 MHz 로 잡고, 작은 FIFO 를 거쳐 100 MHz 에서 차례로 모은다
reg [7:0] x0,x1,x2; always @(posedge clk) begin x0<=ext; x1<=x0; x2<=x1; end
wire [28:0] eq[0:1]; wire [29:0] xq; wire [2:0] ne,ov3; reg [5:0] v; wire [2:0] re=ne&~{v[4],v[1:0]};
generate for(n=0;n<2;n=n+1) begin:E efifo #(29) f(.clk(clk),.we(edg[n]&ct[12+n]),.d({rxs[n],now[27:0]}),.c2(c2),.re(re[n]),.q(eq[n]),.ne(ne[n]),.ovf(ov3[n]),.rst(rst)); end endgenerate
efifo #(30) fx(.clk(clk),.we(x1!=x2&&ct[14]),.d({x1,now[21:0]}),.c2(c2),.re(re[2]),.q(xq),.ne(ne[2]),.ovf(ov3[2]),.rst(rst));
reg [2:0] os,ot; always @(posedge clk) begin for(i=0;i<3;i=i+1) if(ov3[i]) os[i]<=~os[i]; if(rst) os<=0; end   // 놓친 것은 뒤집기로 넘긴다
reg [31:0] w[0:5]; reg [2:0] rr; reg [5:0] tk; reg [31:0] o; reg ov,lost,hi; reg [1:0] pm; integer k; wire full;
always @(posedge c2) begin
  rr<=rr==5?0:rr+1; tk<=6'd1<<rr; ov<=|(v&tk); v<=v&~tk; o<=0; for(k=0;k<6;k=k+1) if(tk[k]) o<=w[k];
  for(k=0;k<2;k=k+1) begin
    if(re[k]) begin w[k]<={2'b00,k[0],eq[k]}; v[k]<=1; end
    if(eid[k]) begin w[2+k]<=ide[k]?{2'b11,k[0],id[k*29+:29]}:{2'b10,k[0],3'd0,15'd0,id[k*29+:11]}; v[2+k]<=1; end
    else if(eby[k]) begin w[2+k]<={2'b10,k[0],3'd1,12'd0,bi[k*6+:6],bv[k*8+:8]}; v[2+k]<=1; end
    else if(eok[k]|eer[k]) begin w[2+k]<={2'b10,k[0],3'd2,1'b0,eok[k],fdf[k],brs[k],rtr[k],ack[k],dlc[k*4+:4],eat[k*4+:4],mm[k*12+:12]}; v[2+k]<=1; pm[k]<=1; end
    else if(pm[k]&&!v[2+k]) begin w[2+k]<={2'b10,k[0],3'd3,16'd0,mb[k*10+:10]}; v[2+k]<=1; pm[k]<=0; end end
  if(re[2]) begin w[4]<={2'b01,xq}; v[4]<=1; end
  hi<=now[27]; ot<=os; if(ot!=os||(ov&&full)) lost<=1;
  if(hi&&!now[27]) begin w[5]<={3'b100,3'd4,14'd0,now[39:28]}; v[5]<=1; end else if(lost&&!full&&!v[5]) begin w[5]<={3'b100,3'd5,26'd0}; v[5]<=1; lost<=0; end
  if(rst) begin v<=0; pm<=0; lost<=0; hi<=0; ot<=0; end
end
reg [31:0] mem[0:2047]; reg [11:0] wp,wg,rg1,rg2,rp,rgr,wg1,wg2; wire [11:0] wn=wp+1, rn=rp+1; initial begin rp=0; rgr=0; end
assign full=(wg^12'hC00)==rg2;
always @(posedge c2) begin if(ov&&!full) begin mem[wp[10:0]]<=o; wp<=wn; wg<=wn^(wn>>1); end rg1<=rgr; rg2<=rg1; irq<=wg!=rg2; if(rst) begin wp<=0; wg<=0; end end
// ---- 링크: 읽기
reg [31:0] rq,so; wire empty=rgr==wg2, ld=!cmd[7]&&(nc==3||nc==11); assign lo=so[31:28];
// 다음 기록을 미리 실어 두되, 첫 니블이 실제로 나간 뒤에만 FIFO 에서 뺀다. MCU 가 거기서 읽기를 끝내도 잃지 않는다
reg vld; always @(posedge sck) begin wg1<=wg; wg2<=wg1; rq<=mem[rp[10:0]];
  if(ld) begin so<=empty?32'h9C000000:rq; vld<=!empty; end else so<=so<<4;
  if(nc==4&&vld&&!cmd[7]) begin rp<=rn; rgr<=rn^(rn>>1); vld<=0; end end
always @(posedge sck or posedge cs) if(cs) loe<=0; else loe<=!cmd[7]&&nc>=3;
// ---- 바깥
reg s0,sy; always @(posedge c2) begin gpo<=ct[7:4]; gpoe<=ct[11:8]; s0<=sync; sy<=s0; led<={lost|sy,|inj,|eer,|eok}; end
endmodule
