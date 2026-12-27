# 진행 상태

2026-12-27 기준. 회로도, 배치, 실크, 배선, 생산 파일까지 했다(4층, DRC 0). **다음은 발주.**

![윗면](images/placement-top.png)
![아랫면](images/placement-bottom.png)
![층별 동박](images/layers.png)

회로도: [POWER](images/sch-power.png), [MCU](images/sch-mcu.png), [FPGA](images/sch-fpga.png), [SDRAM](images/sch-sdram.png), [CAN](images/sch-can.png), [IO](images/sch-io.png)

블록도와 FPGA 신호 분석 설명: [architecture.md](architecture.md)

## 지금

- [x] 부품 선정과 재고 (조립 159개, 44종. CN5 와 CN7 은 패드만. 모두 JLCPCB 재고 있음. 가장 적은 것은 HPM5361ICB1 112개)
- [x] 핀맵 검토 (`docs/pinmap/`, 초안과 다른 점은 `changes.md`)
- [x] 회로도: `run.py` 오류 0 모양 0, 설계 표 159 넷 일치, EasyEDA 넷리스트와 데이터시트 표(`expect.py`) 일치, 회로도 DRC 0
- [x] 배치와 실크: `place.py` 문제 0, `jlc_spacing.py` 기준 미만 0, PCB DRC 0
- [x] 물리 적층 4층 JLC04161H-7628 (`pcb/stackup.py`)
- [x] ECP5 전원 순서 확인, TRIG_OUT 풀다운과 R107 반영(`changes.md`)
- [x] GitHub 공개 저장소 https://github.com/chcbaram/baram-can
- [x] 배선: 159 넷 모두 연결, 간격 위반 0, PCB DRC 0, L2 GND 한 장, 전원마다 L3 영역 한 조각. 보드에서 다시 읽어 확인함. 선 2,291개, 비아 678개. 전류(가정한 값)는 비아와 선이 모두 한도의 60 % 아래. L3 면은 두 곳이 모서리 기준의 80 % 를 넘어 실제 폭으로 다시 계산함: +5V (-33.1, -15.5) 폭 1.2 mm 에 0.5 A(한도 0.75), +1V1 (15.6, -8.3) 폭 0.75 mm 에 0.4 A(한도 0.53)
- [x] 배선을 사용자가 검토: USB, 확장 IO, 1.1 V 지적을 반영함
- [x] 실크: 사용자가 손봄. `place.py` 문제 0
- [x] 생산 파일: `hardware/production/`(거버, BOM 44종 159개, 좌표). 거버를 따로 그려 대조함(끊김 0, 단락 0, 비아 678). 44종 모두 JLCPCB 재고 있음(2026-12-27). 가장 적은 것은 HPM5361ICB1 112개
- [x] FPGA 기능이 이 보드로 되는지 확인: 실제 핀 78개로 200 MHz 배치(12번 모두 만족, 216 MHz 이상), 해석 21,381개와 오류 2,939개 모두 맞음, 끼어들기 192/192, 시각 기록과 링크, 제어용 UART 도 모두 맞음(모의실험, `architecture.md` 13절). 회로는 `fpga/`, 기능마다의 상태는 [fpga-features.md](fpga-features.md)
- [x] 제어용 UART 2선(MCU PA14, PA15 ↔ ECP5 N16, K16)을 더함. 회로도, 배선, 생산 파일, 검사를 모두 다시 함. 제어는 JTAG 공용 SPI(SPI3)를 먼저 써 보고 문제가 있으면 이 UART 로 바꾼다(`fpga-features.md` 7절)
- [ ] 발주 <- 여기. 조건은 아래

## 발주할 때

- 비용 점검: `python3 cost.py 5`(tools/easyeda, 5 는 장 수). 5장이면 조립 고정 비용이 약 $163, 부품 값이 한 장에 약 $47 로 어림된다(기판 값, 배송비 제외. 실제 값은 견적 화면)
- 4층, 1.6 mm, 적층 JLC04161H-7628, 바깥 1 oz / 안쪽 0.5 oz, Via Covering = Plugged, 표면은 ENIG(0.8 mm BGA)
- 조립은 Standard, 윗면. 최소 70 x 70 mm 이므로 Panel by JLCPCB 로 두 장을 세로로 붙이고(80 x 90) 긴 변에 레일 5 mm 를 단다(80 x 100). USB 와 CAN 단자가 짧은 변으로 나오므로 레일은 긴 변에만
- 비아는 모두 구멍 0.2 이상, 지름 0.45 이상이라 비아 크기로 붙는 추가 비용은 없다(다른 추가 비용은 견적에서 본다)
- Confirm Parts Placement = Yes. 미리보기에서 U5, U6, U7 의 1번 핀, LED 방향, CN1~CN3, CN6 방향을 본다
- 보드를 뗄 때 윗변의 CN6 패드가 끝에서 0.6 mm 라 그쪽을 잡고 꺾지 않는다

## 이어서 할 때

- 부품과 연결의 기준은 `tools/easyeda/design.py` 와 `docs/pinmap/*.csv`. 회로도를 고치면 `run.py -q` → `check_design.py` → `build/<PAGE>.js` → `nets.js` → `check_netlist.py` → `erc.js`.
- 배치의 기준은 `tools/easyeda/pcb/layout.py`. `python3 pcb/place.py`(문제 0) → `build/pcb_apply.js`.
- 배선의 기준은 `tools/easyeda/route/plan.py`(손배선, 전원 영역)와 `build/routes.json`. 순서는 `tools/easyeda/README.md`. **사용자가 선을 고친 뒤에는 `adopt.py` 를 먼저 하고 `run.py` 를 다시 돌리지 않는다.**
- 회로도에서 다시 가져온 뒤에는 `pcb/no3d.js` 를 실행한다(조립하지 않는 CN5, CN7 의 3D 모델을 뗀다).
- FPGA 회로를 고치면 `python3 fpga/run.py test` 와 `pnr`(둘 다 `틀린 것 0`)을 돌리고 `docs/fpga-features.md` 의 상태를 고친다.
- 새 부품을 그리면 `setup/geo_text.js` → `python3 style.py merge` (번호와 값 글자의 겹침 검사에 쓴다).

## 이 보드에서 고친 도구 (킷에는 아직 없다)

`tools/easyeda` 의 복사본만 고쳤다. 보드가 끝나면 킷에 넣을지 사용자에게 물어본다.

- `sch.py`, `run.py`, `draw.tpl.js`: 여러 조각 심볼(ECP5 9조각), 번호·값 글자 옮기기(`tags`), 핀끼리만 닿은 연결을 오류로, 이름만 바뀐 선도 다시 그리기
- `style.py`, `setup/geo_text.js`: 부품 번호·값, 포트, 전원 심볼의 겹침 검사
- `pcb/place.py`: 아랫면 글자는 관통 패드와만 비교. `pcb/view3d.js`: 아랫면 그림. `pcb/no3d.js`: 조립하지 않는 부품의 3D 모델 떼기
- `draw.tpl.js`: 이미 있는 부품의 BOM 표시도 맞춘다. `design.py`: 조립하지 않는 부품은 `bom.csv` 에서 뺀다
- `nets.js`, `erc.js`: 회로도를 먼저 연다. `check_netlist.py`: 이름 없는 넷은 핀으로 찾는다
- `design.py` + `check_design.py`, `pcb/preview.py`: 회로도 전에 배치를 보는 방법
- `route/nr.cpp`, `route/run.py`, `route/planlib.py`: 0.8 mm BGA(공 사이 격자선, 동그란 공), 풀린 뒤 돌아가는 선 줄이기, 이어서 풀기
- `route/pegs.py`: 커넥터의 도금 없는 구멍을 PCB 파일에서 찾는다. `check.py`, `run.py`, `pour.py`, `smooth.py` 가 피한다
- 아래 다섯 가지는 2026-12-27 에 킷에도 넣었다: `cost.py`(발주 비용을 늘리는 것), `route/loops.py`(갈라졌다 다시 붙는 선, 스치기만 하는 같은 넷, 보호 소자를 거치지 않는 길. `check.py` 가 부른다), `poured.py`(L3 영역에 걸치기만 한 비아), `power.py`(비아·선·면에 흐르는 전류), `route/audit.py`(모양 점검 목록)
- `pcb/production.py`: 조립하지 않는 부품(CN5, CN7)을 좌표 파일에서 뺀다. `route/pour.py`: GND 동박을 보드 끝에서 0.65 물린다(V-cut 레일). `board.json` 의 고정 구멍 고리 5.1(킷 기본값은 5.4)
- `route/smooth.py`: 간격을 지키면서 선을 곧게 편다(꺾임 1,851 → 1,317)
- `route/pour.py`: 아랫면에 떠 있는 조각에도 GND 비아. `route/check.py`, `route/tidy.py`: 비아와 선 사이 간격을 따로. `pcb/rules.js`: 비아-선 0.1. `route/nudge.py`: 비아 지름을 키운 뒤 패드에 가까운 비아만 0.05 안에서 옮긴다

## 아직 확인하지 않은 것

- FPGA 는 핵심 부분만 모의실험했다. SDRAM 컨트롤러, 링크의 실제 속도, 빠른 구간의 끼어들기, JTAG 공용 SPI 제어는 아직이다(`fpga-features.md`). 처음 켤 때는 CAN 송신을 통과만 시키는 회로부터 올린다
- 배선은 계산과 DRC 로만 확인했다. SDRAM 신호의 모양과 최대 속도는 첫 보드에서 잰다
- HPM5361 이 쓰는 전류, 3.3 V 와 1.1 V 의 실제 부하
- ME6211 이 켜지는 첫 순간의 2.5 V 기울기(데이터시트에 없음). 첫 보드에서 오실로스코프로 3.3 V, 2.5 V, 1.1 V 를 함께 잰다
- 3.3 V 벅의 안정도. 3.3 V 에 달린 커패시터 합이 76 uF 인데 TPS62826 표에서 확인된 조합은 47 uF 까지다
