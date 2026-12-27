import json,re,sys
from openpyxl import Workbook
from openpyxl.styles import PatternFill,Alignment
o=sys.argv[1]; n=json.load(open(f'h_{o}.json')); m=json.load(open('ball.json')); P=n['pads'];ix=n['idx'];net={k:P[i][4] for k,i in ix.items()}
def nm(s):
    if not s or re.match(r'P\d+$',s): return ''
    d={'J_T11':'FPGA_TMS','J_T10':'FPGA_TCK','J_M10':'FPGA_TDO','J_R11':'FPGA_TDI','CFG_R9':'FPGA_PROGRAMN','CFG_T9':'FPGA_INITN','CFG_P9':'FPGA_DONE',
     'LK_PB10':'LINK_CS_N','LK_PB11':'LINK_SCLK','LK_PB12':'LINK_D1','LK_PB13':'LINK_D0','LK_PB14':'LINK_D2','LK_PB15':'LINK_D3','LK_PB02':'LINK_IRQ','LK_PB03':'LINK_SYNC',
     'F_PA26':'FLASH_CS_N','F_PA27':'FLASH_SCLK','F_PA28':'FLASH_D1','F_PA29':'FLASH_D0','F_PA30':'FLASH_D2','F_PA31':'FLASH_D3','T_PA04':'JTAG_TDO','T_PA05':'JTAG_TDI','T_PA06':'JTAG_TCK','T_PA07':'JTAG_TMS','T_PA08':'JTAG_TRST','T_PA00':'DBG_TX','T_PA01':'DBG_RX',
     'USB_P':'USB_DP','USB_N':'USB_DM','XI':'XTAL_I','XO':'XTAL_O','RSTN':'RESET_N','BOOT0':'BOOT_MODE0','BOOT1':'BOOT_MODE1','DC_LP':'DCDC_LP','VDD_SOC_OUT':'VDD_SOC','OTPCAP':'VDD_OTPCAP','PMCCAP':'VDD_PMCCAP','CLK25':'CLK_25M'}
    if s in d: return d[s]
    a=re.match(r'C([12])_(TXM|TX|RX|H|L|T)$',s)
    if a: return f'CAN{a[1]}_'+{'TXM':'TX_MCU','TX':'TX','RX':'RX','H':'H','L':'L','T':'TERM'}[a[2]]
    a=re.match(r'(IN|GO|OE|TR)(\d)$',s)
    if a:
        k=int(a[2]); return {'IN':f'EXT_IN{k+1}' if k<4 else f'GPIO{k-3}_I','GO':f'GPIO{k-3}_O','OE':f'GPIO{k-3}_OE_N','TR':f'TRIG_OUT{k-7}'}[a[1]]
    a=re.match(r'LED(\d)$',s)
    if a: return f'LED{int(a[1])+1}'
    if s.startswith('SD_DQ') or s.startswith('SD_'): return {'SD_WE':'SD_WE_N','SD_CAS':'SD_CAS_N','SD_RAS':'SD_RAS_N','SD_CS':'SD_CS_N'}.get(s,s)
    return s
oth={}
for k,s in net.items():
    if nm(s): oth.setdefault(s,[]).append(k)
nice={'U5':'ECP5','U6':'HPM5361','U7':'SDRAM','U11':'W25Q128','U1':'TCAN1','U2':'TCAN2','CN6':'JTAG','CN5':'IO헤더','X2':'25MHz','X1':'24MHz','USB':'USB-C','ESD':'USBLC6','B_USER':'BOOT 버튼','B_RESET':'RESET 버튼','LM':'인덕터'}
def to(s,me): return ', '.join(f"{nice.get(r,r)} {p}" for r,p in (k.split('.') for k in oth.get(s,[])) if r!=me and (r in nice or r.startswith('UQ') or r.startswith('RL')))
wb=Workbook();F=PatternFill('solid',fgColor='E1D5E7')
def sh(t,h,rows,w):
    s=wb.create_sheet(t);s.append(h)
    for r in rows:s.append(r)
    for c in s[1]:c.fill=F
    for i,x in enumerate(w):s.column_dimensions[chr(65+i)].width=x
    for r in s.iter_rows(min_row=2):
        r[-1].alignment=Alignment(wrap_text=True,vertical='top')
    s.freeze_panes='A2';s.auto_filter.ref=f'A1:{chr(64+len(h))}{len(rows)+1}'
wb.remove(wb.active)
order="PA05 PA04 PA08 PA09 PA10 PA11 VDD_SOC VSS VIO_B00 VSS PA12 PA13 PA14 PA15 VIO_B00 VSS VDD_SOC PA03 PA02 VDD_SOC DCDC_SNS VSS VDD_OTPCAP PA01 PA00 RESETN WAKEUP DCDC_GND DCDC_LP DCDC_IN VPMC VSS VDD_PMCCAP PY07 PY06 PY05 PY04 PY03 PY02 PY01 PY00 VIO_B01 VSS VDD_SOC PB15 PB14 PB13 PB12 PB11 PB10 PB09 PB08 PB07 PB06 VIO_B01 VSS VDD_SOC PB05 PB04 PB03 PB02 PB01 PB00 VREFL VREFH VSS VANA USBVBUS VDD_SOC VSS VPLL USB_DP USB_DM XTALI XTALO VSS PA31 PA30 PA29 PA28 PA27 PA26 VDD_SOC VSS VIO_B00 PA25 PA24 PA23 PA22 PA21 PA20 PA19 PA18 VDD_SOC VSS VIO_B00 PA17 PA16 PA07 PA06".split()
assert len(order)==100
fn=dict(PA00='UART0_TXD',PA01='UART0_RXD',PA02='BOOT_MODE0',PA03='BOOT_MODE1',PA04='JTAG_TDO',PA05='JTAG_TDI',PA06='JTAG_TCK',PA07='JTAG_TMS',PA08='JTAG_TRST',PA10='GPIO 출력(오픈드레인)',PA11='GPIO 입력',PA12='GPIO 입력',PA26='SPI1_CS_0',PA27='SPI1_SCLK',PA28='SPI1_MISO',PA29='SPI1_MOSI',PA30='SPI1_DAT2',PA31='SPI1_DAT3',PB00='MCAN0_TXD',PB01='MCAN0_RXD',PB02='GPIO 입력',PB03='GPIO',PB04='GPIO (SPI3 CS 자리)',PB05='SPI3_SCLK',PB06='SPI3_MISO',PB07='SPI3_MOSI',PB08='MCAN2_TXD',PB09='MCAN2_RXD',PB10='SPI2_CS_0',PB11='SPI2_SCLK',PB12='SPI2_MISO',PB13='SPI2_MOSI',PB14='SPI2_DAT2',PB15='SPI2_DAT3')
pw=dict(VDD_SOC=('VDD_SOC','핀마다 0.1uF'),VSS=('GND',''),VIO_B00=('+3V3','핀마다 0.1uF'),VIO_B01=('+3V3','핀마다 0.1uF'),DCDC_GND=('GND',''),DCDC_IN=('+3V3','4.7uF + 0.1uF'),VPMC=('+3V3','4.7uF + 0.1uF'),VREFL=('GND',''),VREFH=('+3V3A','0.1uF'),VANA=('+3V3A','0.1uF'),VPLL=('+3V3A','0.1uF'),USBVBUS=('VBUS','확인 필요: 연결 방식(직결/저항)을 하드웨어 설계 가이드로 확인'),WAKEUP=('','확인 필요: 안 쓸 때의 처리(풀업/풀다운/개방)'))
memo={'PA02':'풀다운. BOOT 버튼을 누르면 3V3 (ISP 부팅). 부팅 뒤 사용자 버튼으로 사용','PA03':'풀다운. 00이면 내장 플래시로 부팅','RESETN':'10k 풀업 + 0.1uF, RESET 버튼','DCDC_LP':'4.7uH 인덕터','DCDC_SNS':'인덕터 출력 쪽에 연결. 출력 커패시터 합계 33~66uF','VDD_OTPCAP':'4.7uF','VDD_PMCCAP':'4.7uF로 가정. 값 확인 필요','PB04':'TMS는 GPIO로 제어','PA10':'4.7k 풀업','XTALI':'부하 커패시터 값은 크리스털 사양에 맞춤','USB_DP':'차동 90옴','USB_DM':'차동 90옴','PA31':'플래시 HOLD/IO3','PA30':'플래시 WP/IO2'}
R=[]
for i,p in enumerate(order,1):
    s=net.get(f'U6.{i}');q=nm(s)
    if p in pw: R.append([i,p,pw[p][0],'전원',to(s,'U6'),pw[p][1]])
    elif q: R.append([i,p,q,fn.get(p,'전용 핀'),to(s,'U6'),memo.get(p,'')])
    else: R.append([i,p,'','미사용','','여분 GPIO'])
sh('HPM5361',['핀','핀 이름','넷','기능','연결','메모'],R,[6,14,18,24,34,46])
io=set(m['io']);L='ABCDEFGHJKLMNPRT';E=[];used=0
pv={'VCC':('+1V1','볼 근처 0.1uF'),'VCCAUX':('+2V5','볼 근처 0.1uF'),'GND':('GND','')}
for r in L:
    for c in range(1,17):
        b=f'{r}{c}';f=m['m'][b].replace('CPG_2','CFG_2');s=net.get('U5.'+b);q=nm(s);bank={'PT':'0/1','PR':'2/3','PB':'8','PL':'6/7'}.get(f[:2],'')
        if b in io:
            used+=bool(q);E.append([b,f,q,'신호' if q else '미사용',to(s,'U5'),'클럭 전용 입력' if q=='CLK_25M' else ('CLK와 데이터 위상은 PLL로 조정' if q=='SD_CLK' else '')])
        elif f in pv: E.append([b,f,pv[f][0],'전원','',pv[f][1]])
        elif f.startswith('VCCIO'): E.append([b,f,'+3V3','전원','','볼 근처 0.1uF'])
        elif q: E.append([b,f,q,'설정',to(s,'U5'),'4.7k 풀다운' if 'TCK' in q else '4.7k 풀업'])
        elif f.startswith('CFG'): E.append([b,f,'GND','설정','','CFG[2:0]=000, JTAG 전용. 저항으로 연결해 변경 가능하게'])
        else: E.append([b,f,'','설정','','CCLK. JTAG만 쓰면 사용 안 함'])
E.sort(key=lambda r:{'신호':0,'설정':1,'전원':2,'미사용':3}[r[3]])
sh('ECP5',['볼','볼 이름','넷','구분','연결','메모'],E,[6,34,18,10,34,40])
nmS={1:'VDD',3:'VDDQ',6:'VSSQ',9:'VDDQ',12:'VSSQ',14:'VDD',27:'VDD',28:'VSS',40:'NC',41:'VSS',43:'VDDQ',46:'VSSQ',49:'VDDQ',52:'VSSQ',54:'VSS'}
S=[]
for i in range(1,55):
    if i in nmS:S.append([i,nmS[i],{'VDD':'+3V3','VDDQ':'+3V3','VSS':'GND','VSSQ':'GND','NC':''}[nmS[i]],'','NC. 연결 안 함' if i==40 else '']);continue
    s=net[f'U7.{i}'];S.append([i,s[3:],nm(s),to(s,'U7'),'W9812G6KH(16MB)로 바꾸면 사용 안 함' if s=='SD_A12' else ''])
sh('SDRAM',['핀','핀 이름','넷','연결','메모'],S,[6,12,16,20,40])
H=[['IO 헤더',1,'+3V3','외부 공급 0.1A 이하'],['IO 헤더',2,'GND','']]
for k in range(10): H.append(['IO 헤더',k+3,(f'EXT_IN{k+1}' if k<4 else f'GPIO{k-3}' if k<8 else f'TRIG_OUT{k-7}'),['5V 입력 가능','입출력. 입력은 5V 가능, 출력은 3.3V','3.3V 출력'][0 if k<4 else 1 if k<8 else 2]])
H+=[['IO 헤더',13,'GND',''],['IO 헤더',14,'GND','']]
for i,x in enumerate(['+3V3','JTAG_TDO','JTAG_TDI','JTAG_TCK','JTAG_TMS','JTAG_TRST','DBG_RX','DBG_TX','GND','GND'],1):H.append(['JTAG (HPM5361)',i,x,'baram-hpm-jtag CN1과 같은 순서'])
for i,x in enumerate(['+3V3','FPGA_TDO','FPGA_TDI','FPGA_TCK','FPGA_TMS','GND'],1):H.append(['ECP5 JTAG 패드(뒷면)',i,x,'1.27mm 2x3'])
for c in(1,2):
    for i,x in enumerate(('H','L'),1):H.append([f'CAN{c} 단자',i,f'CAN{c}_{x}',''])
    H.append([f'CAN{c} 단자',3,'GND',''])
for c in(1,2):
    for i,x,y in((1,f'CAN{c}_TX','ECP5에서'),(2,'GND',''),(3,'+5V','0.1uF'),(4,f'CAN{c}_RX','ECP5와 HPM5361 양쪽으로'),(5,'+3V3','VIO, 0.1uF'),(6,f'CAN{c}_L',''),(7,f'CAN{c}_H',''),(8,'GND','STB. 항상 동작')):H.append([f'TCAN1044V #{c}',i,x,y])
sh('커넥터와 CAN',['부품','핀','넷','메모'],H,[24,6,18,44])
wb.save('pinmap.xlsx');print('ECP5 IO',used,[len(x) for x in(R,E,S,H)],[r for r in R if r[3]=='전용 핀' or '확인' in r[5]])
