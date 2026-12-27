# 진행 상태

2026-12-27 기준. 회로도 6쪽을 그리고 PCB 로 가져와 배치와 실크까지 했다. **다음은 배선(ECP5 - SDRAM 부터).**

![윗면](images/placement-top.png)
![아랫면](images/placement-bottom.png)

회로도: [POWER](images/sch-power.png), [MCU](images/sch-mcu.png), [FPGA](images/sch-fpga.png), [SDRAM](images/sch-sdram.png), [CAN](images/sch-can.png), [IO](images/sch-io.png)

블록도와 FPGA 신호 분석 설명: [architecture.md](architecture.md)

## 지금

- [x] 부품 선정과 재고 (조립 159개, 44종. CN5 와 CN7 은 패드만. 모두 JLCPCB 재고 있음. 가장 적은 것은 HPM5361ICB1 112개)
- [x] 핀맵 검토 (`docs/pinmap/`, 초안과 다른 점은 `changes.md`)
- [x] 회로도: `run.py` 오류 0 모양 0, 설계 표 157 넷 일치, EasyEDA 넷리스트와 데이터시트 표(`expect.py`) 일치, 회로도 DRC 0
- [x] 배치와 실크: `place.py` 문제 0, `jlc_spacing.py` 기준 미만 0, PCB DRC 는 미연결만(배선 전)
- [x] 물리 적층 4층 JLC04161H-7628 (`pcb/stackup.py`)
- [x] ECP5 전원 순서 확인, TRIG_OUT 풀다운과 R107 반영(`changes.md`)
- [x] GitHub 공개 저장소 https://github.com/chcbaram/baram-can
- [ ] 배선 <- 여기
- [ ] 생산 파일

## 이어서 할 때

- 부품과 연결의 기준은 `tools/easyeda/design.py` 와 `docs/pinmap/*.csv`. 회로도를 고치면 `run.py -q` → `check_design.py` → `build/<PAGE>.js` → `nets.js` → `check_netlist.py` → `erc.js`.
- 배치의 기준은 `tools/easyeda/pcb/layout.py`. `python3 pcb/place.py`(문제 0) → `build/pcb_apply.js`.
- 회로도에서 다시 가져온 뒤에는 `pcb/no3d.js` 를 실행한다(조립하지 않는 CN5, CN7 의 3D 모델을 뗀다).
- 새 부품을 그리면 `setup/geo_text.js` → `python3 style.py merge` (번호와 값 글자의 겹침 검사에 쓴다).

## 이 보드에서 고친 도구 (킷에는 아직 없다)

`tools/easyeda` 의 복사본만 고쳤다. 보드가 끝나면 킷에 넣을지 사용자에게 물어본다.

- `sch.py`, `run.py`, `draw.tpl.js`: 여러 조각 심볼(ECP5 9조각), 번호·값 글자 옮기기(`tags`), 핀끼리만 닿은 연결을 오류로, 이름만 바뀐 선도 다시 그리기
- `style.py`, `setup/geo_text.js`: 부품 번호·값, 포트, 전원 심볼의 겹침 검사
- `pcb/place.py`: 아랫면 글자는 관통 패드와만 비교. `pcb/view3d.js`: 아랫면 그림. `pcb/no3d.js`: 조립하지 않는 부품의 3D 모델 떼기
- `draw.tpl.js`: 이미 있는 부품의 BOM 표시도 맞춘다. `design.py`: 조립하지 않는 부품은 `bom.csv` 에서 뺀다
- `nets.js`, `erc.js`: 회로도를 먼저 연다. `check_netlist.py`: 이름 없는 넷은 핀으로 찾는다
- `design.py` + `check_design.py`, `pcb/preview.py`: 회로도 전에 배치를 보는 방법

## 아직 확인하지 않은 것

- 배선. ECP5 와 SDRAM 사이가 4층에서 풀리는지 먼저 본다. 막히면 6층
- HPM5361 이 쓰는 전류, 3.3 V 와 1.1 V 의 실제 부하
- ME6211 이 켜지는 첫 순간의 2.5 V 기울기(데이터시트에 없음). 첫 보드에서 오실로스코프로 3.3 V, 2.5 V, 1.1 V 를 함께 잰다
- 3.3 V 벅의 안정도. 3.3 V 에 달린 커패시터 합이 76 uF 인데 TPS62826 표에서 확인된 조합은 47 uF 까지다
