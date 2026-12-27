# BARAM-CAN

USB 로 연결하는 2채널 CAN-FD 분석기 보드입니다. MCU 가 CAN 통신을 맡고, FPGA 가 같은 신호를 5 ns 단위로 함께 재도록 설계했습니다. 어떤 프레임이 왔는지뿐 아니라 **그 신호가 얼마나 건강했는지**까지 보는 것이 목표입니다.

<img src="docs/images/placement-3d.png" width="760" alt="BARAM-CAN R1.0 3D 모습. 왼쪽 USB-C, 가운데 HPM5361 과 SDRAM 과 ECP5, 오른쪽 CAN 단자 두 개, 위쪽 JTAG 과 확장 IO">

> **현재 상태:** 회로도, 배치, 배선, 생산 파일(`hardware/production`)까지 끝났습니다. **아직 만들어 보지 않았습니다.** FPGA 는 핵심 회로만 [`fpga`](fpga/README.md) 에 있고, 모의실험과 배치로 [가능한지 확인](docs/architecture.md#13-만들-수-있는지-미리-확인한-것-2026-12-27)했습니다. MCU 펌웨어는 아직 없습니다. 아래 성능은 데이터시트와 계산으로 정한 목표이며 측정한 값이 아닙니다.

## 프로젝트 개요

- **MCU 와 FPGA 가 일을 나눕니다.** HPM5361 이 USB 와 정상적인 CAN 송수신을 맡고, ECP5 는 신호의 시각을 재고, 조건을 찾고, 원하는 비트에 끼어듭니다.
- **고장 나기 전에 알 수 있게 합니다.** 비트를 읽는 순간까지 신호가 얼마나 여유 있게 도착했는지 재므로, 오류가 나기 전에 배선이나 종단 저항의 문제를 볼 수 있습니다.
- **외부 신호도 같은 시계로 기록합니다.** 입력 4개, 입출력 4개, 트리거 출력 2개가 있어 오실로스코프와 함께 쓸 수 있습니다.
- **PC 프로그램은 [baram-can-studio](https://github.com/chcbaram/baram-can-studio) 입니다.** 이 보드의 FPGA 기능은 아직 지원하지 않습니다.
- **AI 와 함께 설계했습니다.** Claude Code 를 EasyEDA Pro 에 연결해 회로도, 배치, 검사를 진행했습니다. 그때 쓴 스크립트가 [`tools/easyeda`](tools/easyeda/README.md) 에 있습니다.
- **JLCPCB 조립을 기준으로 했습니다.** 부품은 모두 JLCPCB 재고품이고 윗면에만 있습니다. 확장 IO 와 ECP5 JTAG 의 핀 헤더는 조립하지 않고 필요할 때 땜합니다.

## FPGA 가 알려 주는 것

<a href="docs/images/fpga-info.svg"><img src="docs/images/fpga-info.svg" width="900" alt="여유, 오류 자리, 짧은 튐, 실제 비트 길이, 시간 차이, ACK 응답의 여섯 가지와 일반 분석기의 차이"></a>

신호를 어떻게 가로채고, 재고, PC 로 보내는지는 [구조와 신호 분석](docs/architecture.md) 에 그림으로 설명했습니다. 기능마다 어디까지 됐는지는 [FPGA 기능 목록](docs/fpga-features.md) 에 있습니다.

## 주요 사양

| 항목 | 내용 |
|---|---|
| CAN | 2채널, CAN-FD 최대 8 Mbps (TCAN1044V 트랜시버) |
| MCU | HPM5361ICB1 (RISC-V 480 MHz, 내장 플래시 1 MB, SRAM 288 KB, LQFP-100) |
| FPGA | Lattice ECP5 LFE5U-25F (LUT 24K, 0.8 mm BGA-256) |
| 측정 간격 | 5 ns (목표) |
| 기록 메모리 | SDRAM 32 MB |
| USB | USB-C, USB 2.0 High-Speed (MCU 내장 PHY), USB 전원으로 동작 |
| FPGA → MCU | SPI 4선, 25 MB/s (목표) |
| 외부 플래시 | 16 MB (W25Q128JV). FPGA 회로를 담고 MCU 가 올림 |
| 확장 IO | 입력 4, 입출력 4, 트리거 출력 2. 입력은 5 V 까지, 출력은 3.3 V |
| 종단 저항 | 채널마다 120 Ω, 스위치로 켜고 끔 |
| 보호 | USB·CAN·확장 IO ESD, 복귀형 퓨즈 (유지 1.1 A) |
| 버튼·LED | RESET, BOOT / PWR, LED(MCU 상태), 1 ~ 4 |
| 기판 | 80 × 45 mm, 4층, M3 홀 4개 (간격 74 × 39 mm) |

CAN 과 USB 사이에 절연은 없습니다.

## 블록도

### 보드

<a href="docs/images/block-board.svg"><img src="docs/images/block-board.svg" width="900" alt="BARAM-CAN 보드 블록도"></a>

### 기능

<a href="docs/images/block-function.svg"><img src="docs/images/block-function.svg" width="900" alt="BARAM-CAN 기능 블록도"></a>

## 커넥터

### CAN1, CAN2 (나사 단자)

| 핀 | 보드 글자 | 신호 |
|---|---|---|
| 1 | H | CAN_H |
| 2 | L | CAN_L |
| 3 | G | GND |

### 확장 IO (CN5, 2.54 mm 2 × 7 패드, 실크는 EXT)

핀 헤더는 조립하지 않습니다. 필요할 때 땜해서 씁니다. 보호 소자와 버퍼는 조립되어 있습니다.

| 핀 | 신호 | 핀 | 신호 |
|---|---|---|---|
| 1 | 3V3 | 2 | GND |
| 3 | IN1 | 4 | IN2 |
| 5 | IN3 | 6 | IN4 |
| 7 | IO1 | 8 | IO2 |
| 9 | IO3 | 10 | IO4 |
| 11 | TR1 (트리거 출력) | 12 | TR2 (트리거 출력) |
| 13 | GND | 14 | GND |

### JTAG

| 핀 | MCU JTAG (CN6, 10핀) | ECP5 JTAG (CN7, 2.54 mm 2 × 3 패드) |
|---|---|---|
| 1 | 3V3 | 3V3 |
| 2 | TDO | GND |
| 3 | TDI | TCK |
| 4 | TCK | TMS |
| 5 | TMS | TDI |
| 6 | TRST | TDO |
| 7 | RX (MCU 입력) | |
| 8 | TX (MCU 출력) | |
| 9, 10 | GND | |

MCU JTAG 은 [BARAM-HPM-JTAG](https://github.com/chcbaram/baram-hpm-jtag) 의 CN1 과 순서가 같습니다. ECP5 JTAG 은 패드만 있고 핀 헤더는 조립하지 않습니다. 윗면 실크는 둘 다 JTAG 이고, 아랫면에는 ECP5 JTAG 으로 나누어 적혀 있습니다.

## 보드

| 윗면 | 아랫면 |
|---|---|
| <img src="docs/images/placement-top.png" width="430" alt="BARAM-CAN R1.0 윗면"> | <img src="docs/images/placement-bottom.png" width="430" alt="BARAM-CAN R1.0 아랫면. 커넥터 핀 이름표"> |

<a href="docs/images/layers.png"><img src="docs/images/layers.png" width="880" alt="층별 동박. L1 부품과 신호, L2 GND, L3 전원 영역, L4 신호와 GND"></a>

회로도: [전원](docs/images/sch-power.png), [MCU](docs/images/sch-mcu.png), [FPGA](docs/images/sch-fpga.png), [SDRAM](docs/images/sch-sdram.png), [CAN](docs/images/sch-can.png), [확장 IO](docs/images/sch-io.png)

## 폴더

| 위치 | 내용 |
|---|---|
| [`hardware/BARAM-CAN`](hardware/BARAM-CAN) | EasyEDA Pro 프로젝트 (회로도 6페이지, PCB) |
| [`hardware/production`](hardware/production) | 발주 파일: 거버, 부품 목록(44종 159개), 부품 좌표 |
| [`docs/architecture.md`](docs/architecture.md) | 블록도, FPGA 의 신호 분석 방법 |
| [`docs/fpga-features.md`](docs/fpga-features.md) | FPGA 기능 목록과 상태, 만드는 순서 |
| [`fpga`](fpga/README.md) | FPGA 핵심 회로, 모의실험, 배치 |
| [`docs/STATUS.md`](docs/STATUS.md) | 진행 상태, 남은 일 |
| [`docs/changes.md`](docs/changes.md) | 설계 결정과 이유 |
| [`docs/pinmap`](docs/pinmap) | MCU, FPGA, SDRAM, 커넥터 핀 배정표 |
| [`docs/bom-r1.0-draft.csv`](docs/bom-r1.0-draft.csv) | 부품 목록 (용도 설명이 있는 설계용. 발주에는 위의 `production` 을 쓴다) |
| [`docs/handoff`](docs/handoff/HANDOFF.md) | 처음 기획·설계 문서 |
| [`tools/easyeda`](tools/easyeda/README.md) | 회로도·배치·배선 생성, 검사, 발주 비용 점검 스크립트 |

그림은 `python3 docs/images/gen_images.py` 로 다시 만듭니다.

## 라이선스

[MIT](LICENSE)
