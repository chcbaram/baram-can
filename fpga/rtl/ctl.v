// 제어용 UART: MCU 가 레지스터를 쓰고 읽는 길. 1 Mbps, 8비트, 패리티 없음. 모두 c2(100 MHz) 로 돈다
// MCU -> FPGA 7바이트: 5A, {쓰기1, 주소7}, 값 4바이트(위쪽부터), 검사값. 읽을 때는 값을 0 으로 채운다
// FPGA -> MCU 7바이트: A5, 받은 둘째 바이트, 그 주소의 지금 값 4바이트, 검사값. 썼을 때도 쓴 뒤의 값을 돌려준다
// 검사값은 둘째~여섯째 바이트의 CRC-8(다항식 07, 처음 값 FF). 틀리면 쓰지도 답하지도 않고 bad 만 센다. MCU 는 답이 없으면 다시 보낸다
// 묶음 도중에 0.16 ms 넘게 쉬면 버리고 시작 글자부터 다시 찾는다. 답을 보내는 동안 온 묶음은 하나까지 기다린다
module uart_rx #(parameter DIV=100)(input c2, input rst, input rx, output reg v, output reg [7:0] d);
reg r0,r1,act; reg [9:0] n; reg [3:0] b;
always @(posedge c2) begin r0<=rx; r1<=r0; v<=0;
  if(!act) begin n<=DIV/2-1; b<=0; act<=!r1; end
  else if(n!=0) n<=n-1;
  else begin n<=DIV-1; b<=b+1; if(b==0) act<=!r1; else if(b==9) begin act<=0; v<=r1; end else d<={r1,d[7:1]}; end   // 시작이 반 비트보다 짧으면 튐, 끝이 1 이 아니면 버린다
  if(rst) begin r0<=1; r1<=1; act<=0; end end
endmodule

module uart_tx #(parameter DIV=100)(input c2, input rst, input v, input [7:0] d, output busy, output reg tx);
reg [9:0] n; reg [3:0] b; reg [8:0] s; assign busy=b!=0; initial tx=1;
always @(posedge c2) begin
  if(b==0) begin n<=DIV-1; s<={1'b1,d}; tx<=!v; if(v) b<=10; end
  else if(n!=0) n<=n-1; else begin n<=DIV-1; b<=b-1; tx<=s[0]; s<={1'b1,s[8:1]}; end
  if(rst) begin b<=0; tx<=1; end end
endmodule

module ctl(input c2, input rst, input rx, output tx, output go, input ok, output reg we, output reg [6:0] a, output reg [31:0] wd, input [31:0] rd, output reg [15:0] bad);
function [7:0] crc(input [7:0] c,input [7:0] d); integer k; begin crc=c^d; for(k=0;k<8;k=k+1) crc={crc[6:0],1'b0}^(crc[7]?8'h07:8'h00); end endfunction
wire v,bz; wire [7:0] d; uart_rx r(.c2(c2),.rst(rst),.rx(rx),.v(v),.d(d));
reg [2:0] p; reg [7:0] c,cm; reg [31:0] s; reg [14:0] g; reg req;
reg [3:0] w; reg [2:0] q; reg act; reg [39:0] o; reg [7:0] k,td; reg tv; uart_tx t(.c2(c2),.rst(rst),.v(tv),.d(td),.busy(bz),.tx(tx));
assign go=req&&!act;   // 레지스터 쪽이 ok 를 주면 그 박자에 쓴다
always @(posedge c2) begin
  g<=v||p==0?0:g+1;
  if(v) begin c<=p==0?8'hFF:crc(c,d); p<=p==0?d==8'h5A:p==6?0:p+1; if(p==1) cm<=d; if(p!=0) s<={s[23:0],d};
    if(p==6) begin if(d==c&&!req) begin req<=1; we<=cm[7]; a<=cm[6:0]; wd<=s; end else bad<=bad+1; end end
  else if(g[14]) begin p<=0; bad<=bad+1; g<=0; end
  tv<=0;
  if(go&&ok) begin act<=1; req<=0; w<=9; q<=0; o<={we,a,32'd0}; end   // 쓴 값이 자리를 잡고 읽혀 나올 때까지 기다린다
  else if(act&&w!=0) begin w<=w-1; if(w==1) o[31:0]<=rd; k<=8'hFF; end
  else if(act&&!bz&&!tv) begin if(q==7) act<=0; else begin tv<=1; q<=q+1; td<=q==0?8'hA5:q==6?k:o[39:32]; if(q!=0&&q!=6) begin k<=crc(k,o[39:32]); o<=o<<8; end end end
  if(rst) begin p<=0; req<=0; act<=0; bad<=0; g<=0; end end
endmodule
