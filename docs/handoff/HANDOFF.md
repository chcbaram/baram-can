# BARAM-CAN (CAN-FD 분석기 보드) 인수인계

작성 2026-12-27. 새 세션에서는 이 문서를 먼저 읽고, 핀은 `pinmap/`, 위치는 `layout/`을 기준으로 이어가면 됩니다.

## 지금 상태

개념 설계, 부품 선정, 배치, 핀 배정, 4층 배선 가능성 확인까지 끝났습니다. **회로도는 아직 없습니다. 다음 작업은 회로도입니다.**

프로젝트 이름은 **`baram-can`** 입니다. 보드 글자는 `BARAM-CAN`, `R1.0`이고, PC 앱은 `baram-can-studio`입니다.

## 사용자가 정한 것

- 부품은 모두 JLCPCB에 재고가 있어야 합니다.
- CAN-FD 2채널, 크기 80×45 mm, 모서리 반지름 3 mm.
- HPM5361ICB1(LQFP100)과 ECP5를 함께 씁니다. 48핀은 작고, 무리해서 64핀으로 가지 않습니다.
- SDRAM을 넣습니다.
- 추가 IO를 빼서 트리거, 오실로스코프 연동, 스크립트에 씁니다.
- 종단 저항과 트랜시버는 `baram-ecat-h6e` 방식(1P DIP 스위치 + 120Ω, TCAN1044V)입니다.
- ECP5, SDRAM, HPM5361은 보드 세로 중앙에 맞추고, 정렬과 대칭을 우선합니다.
- 보드를 볼 때 USB가 왼쪽입니다. CAN은 오른쪽, IO 헤더와 JTAG는 위쪽입니다(라우팅에 유리한 배치로 결정).

## 제안했고 이의가 없었던 것

- `STB`는 GND에 고정. TCAN1044V는 STB High가 대기 모드라 듣기 전용으로 쓸 수 없습니다. 듣기 전용은 FPGA가 TXD를 High로 유지해 만듭니다.
- 외부 플래시와 HPM이 비트스트림을 관리하고, 부팅할 때 HPM이 JTAG으로 ECP5에 올립니다.
- 4층: 윗면 신호 / GND / 전원 / 아랫면 신호.

## 구조

- **HPM5361:** USB High-Speed, 정상 CAN 송수신과 ACK(내장 MCAN0, MCAN2), ECP5 설정, PC 명령 처리.
- **ECP5:** 비트 단위 해석, 공통 시계 기록, 트리거, 오류 주입, SDRAM 순환 버퍼. CAN 컨트롤러 전체를 넣을 필요는 없습니다.
- **TXD 경로:** HPM(`CANx_TX_MCU`) → ECP5(통과/차단/주입) → 트랜시버(`CANx_TX`). RXD는 양쪽이 함께 받습니다.
- **규칙 엔진:** 조건과 동작을 레지스터 표로 받아 재합성 없이 바꿉니다. PC의 Python API를 먼저 만들고, HPM 스크립트는 나중에 붙입니다.
- **한계:** 버스에 병렬로 붙은 상태에서는 1→0만 만들 수 있습니다. 0→1은 버스를 끊고 두 채널 사이에 끼워야 합니다.

## 핀 배정 요약

전체는 `pinmap/pinmap.xlsx`(시트 4개)와 같은 내용의 CSV입니다.

| 용도 | HPM5361 |
|---|---|
| USB | 72(DP), 73(DM). **LQFP100에서는 전용 핀이며 PA24/25가 아님** |
| ECP5 JTAG | PB04 TMS(GPIO), PB05 TCK, PB06 TDO, PB07 TDI (SPI3) |
| ECP5 설정 | PA10 PROGRAMN, PA11 INITN, PA12 DONE |
| ECP5 데이터 | PB10~PB15 (SPI2 쿼드), PB02 IRQ, PB03 SYNC |
| CAN1 / CAN2 | PB00, PB01 (MCAN0) / PB08, PB09 (MCAN2) |
| 외부 플래시 | PA26~PA31, **SPI1로 사용**. XPI0은 내장 플래시와 같은 포트를 쓸 위험이 있어 피함 |
| 디버그 | PA04~PA08 JTAG, PA00/PA01 UART0 |
| 부트 | PA02, PA03. 00이면 플래시 부팅, BOOT 버튼(PA02)을 누르면 ISP |

- 데이터 링크 클럭은 ECP5 M1(PCLKT6_0), 25 MHz는 M16(PCLKT3_0)입니다.
- ECP5 CFG[2:0]은 000(JTAG 전용)입니다.
- ECP5의 사용자 IO는 197개 중 76개를 씁니다.
- JTAG 커넥터 순서는 `baram-hpm-jtag` CN1과 같습니다. ECP5용 6핀 패드는 뒷면에 있습니다.

## 배선 시험 결과

`tools/run.sh`의 자동 배선기로 확인했습니다. 선폭/간격 0.1 mm, 비아 0.45/0.2 mm(`baram-ecat-h6e`와 같은 비아).

- 신호 넷 139개 모두 연결, 전원/GND 비아 320곳 배치, 간격 위반 0건, 비아 464개.
- SDRAM 선 4~20 mm, 데이터 링크 23~33 mm, USB 26~29 mm.
- 칩 방향: ECP5는 A1 볼이 왼쪽 위, SDRAM은 1번 핀이 오른쪽 아래, HPM5361은 1번 핀이 왼쪽 위.

**가능성 확인용이며 제작용 배선이 아닙니다.** 벅 주변 전원 동박, 내층 전원 분할, USB 90Ω 차동 배선, SDRAM 길이와 타이밍은 하지 않았습니다. 부품 외곽은 실제 풋프린트와 어림값이 섞여 있어 EasyEDA 풋프린트로 다시 확인해야 합니다.

## 확인이 필요한 것

1. HPM5361 `USBVBUS`(68) 연결 방식, `WAKEUP`(27) 처리, `VDD_PMCCAP` 커패시터 값, `VPLL` 필터. HPM5300 하드웨어 설계 가이드로 확인.
2. HPM5361 내장 플래시와 외부 플래시를 SPI1로 함께 쓸 때의 제약.
3. 벅 피드백 저항, 인덕터 값, 전원 켜지는 순서(ECP5: 1.1 V, 2.5 V, 3.3 V). 피드백 저항은 배치에 아직 없습니다.
4. 24 MHz 크리스털 부하 커패시터 값.
5. ECP5 BGA가 JLCPCB Economic 조립이 되는지, Standard만 되는지.
6. 전류. 평소 약 0.3 A, 최대 약 0.5 A로 어림했습니다(데이터시트로 확인한 값이 아님). ECP5는 USB 연결이 끝난 뒤 켜고, 헤더의 3.3 V는 0.1 A 이하, VBUS 커패시터는 10 µF 이하로 권장.
7. HPM5361 재고가 112개로 적습니다. `bom-draft.csv`에서 "재고 미확인"인 부품도 다시 봐야 합니다.
8. HPM 핀 번호는 데이터시트 Rev 0.7을 기계로 읽어 옮긴 것입니다. 회로도 심볼과 대조하세요.

## 다음 순서

1. `baram-can` 저장소를 만든다. 앱 저장소와 헷갈리지 않게 설명에 "ECP5 기반 2채널 CAN-FD 분석기 보드"라고 적는다.
2. 위 1~4번을 데이터시트로 확인한다.
3. 회로도: 전원 → HPM5361 → ECP5 → SDRAM → CAN → IO 순서. `baram-ecat-h6e`의 `tools/easyeda/` 방식과 CAN 회로를 재사용할 수 있다.
4. 넷리스트를 `pinmap/netlist-draft.csv`와 비교한다. 전원 넷은 이 파일에 없고 핀 표에 있다.
5. EasyEDA에서 배치하고 ECP5-SDRAM 구간부터 배선한다.

## 파일

| 위치 | 내용 |
|---|---|
| `bom-draft.csv` | 부품, LCSC 번호, 재고 |
| `pinmap/` | 핀 표(xlsx, csv), 신호 넷리스트 초안 |
| `layout/board-3d.html` | 돌려보는 3D(인터넷 연결 필요) |
| `layout/placement-80x45.csv` | 부품 중심 좌표. 왼쪽 위 원점, 아래가 + |
| `route/` | 배선 시험 그림과 원본 데이터(격자 0.1 mm) |
| `images/` | 3D 화면 |
| `tools/` | 배치, 넷, 배선, 검사 스크립트. `sh tools/run.sh` |

온라인: 3D https://claude.ai/artifact/Ttr2NkE92U3QAHVHkbq745 , 핀 표 https://claude.ai/artifact/DQUcpawhLGidf3VmozoMhq (본인 계정에서만 열림)

참고: https://github.com/chcbaram/baram-ecat-h6e , https://github.com/chcbaram/baram-hpm-jtag , HPM5300 데이터시트 https://www.hpmicro.com/Public/Uploads/uploadfile/files/20240620/HPM5300DSV07.pdf
