"""BARAM-CAN 블록도와 설명 그림 생성기.

    python3 docs/images/gen_images.py

block-board.svg     보드 블록도: 부품과 연결, 전원 트리
block-function.svg  기능 블록도: 측정, 송신, PC 로 보내기, 켜는 순서
fpga-info.svg       FPGA 가 알려 주는 여섯 가지
fpga-tap.svg        FPGA 가 CAN 선 어디에 붙어 있는가
fpga-measure.svg    파형을 시각으로 바꾸는 방법
fpga-frame.svg      메시지의 시작과 비트의 자리를 아는 방법
fpga-decode.svg     프레임을 읽으면서 여유를 재는 방법과 그 장점
fpga-inject.svg     원하는 비트에 끼어드는 방법
fpga-link.svg       FPGA 의 기록을 MCU 가 가져오는 방법과 속도
studio-fpga.svg     baram-can-studio 에 들어갔을 때의 예상 화면(아직 없는 화면)

핀 이름은 docs/pinmap/*.csv 에서 읽는다. CAN 비트열, 스터프 비트, CRC 는 여기서 계산한다. PIL 이 있으면 글자의 넘침과 겹침을 검사한다.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Helvetica, Arial, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"
# (선, 바탕)
D, B, K, W_, G, M, F = (("#2f6fd6", "#f5f8fe"), ("#2e9e5b", "#f3fbf6"), ("#b8860b", "#fffaf0"), ("#d64545", "#fef5f5"), ("#777", "#f7f7f7"), ("#7a4fc9", "#f8f5fd"), ("#0b8579", "#effaf8"))
COL = {"g": "#666", "d": D[0], "b": B[0], "k": K[0], "w": W_[0], "m": M[0], "f": F[0]}   # 회색 제어, 파랑 디지털, 초록 CAN 버스, 노랑 클럭, 빨강 전원, 보라 MCU, 청록 FPGA
MCU, FPGA = ("#3563ae", "#1f3f75"), ("#14756b", "#0a4a43")
parts, texts, boxes = [], [], []
add = parts.append
try:
    from PIL import ImageFont
    _f = {b: ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", 100, index=6 if b else 0) for b in (0, 1)}
except Exception:
    _f = None


MONO = "Menlo, Consolas, 'DejaVu Sans Mono', monospace"


def width(s, size, bold, mono=False):
    if mono:
        return sum(.602 if ord(c) < 0x1100 else 1 for c in s.replace("&lt;", "<")) * size
    return _f[bool(bold)].getlength(s.replace("&lt;", "<").replace("&amp;", "&")) * size / 100 if _f else 0


def text(x, y, s, size=14, weight="normal", anchor="start", fill="#222", inside=None, mono=False):
    add(f'<text x="{x:g}" y="{y:g}" font-family="{MONO if mono else FONT}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{s}</text>')
    w = width(s, size, weight == "bold", mono)
    x0 = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
    texts.append((x0, y - size * .78, x0 + w, y + size * .2, s, inside))


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1, extra=""):
    add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')


def path(pts, color="#666", sw=1.8, extra=""):
    add('<path d="M' + "L".join(f"{x:g} {y:g}" for x, y in pts) + f'" stroke="{color}" stroke-width="{sw}" fill="none"{extra}/>')


def dot(x, y, color, r=4.5):
    add(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}"/>')


def begin(w, h, title):
    parts.clear(), texts.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t"><title id="t">{title}</title>')
    rect(0, 0, w, h, "#fff")
    add("<defs>" + "".join(f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                           f'<path d="M0 0L10 5L0 10z" fill="{v}"/></marker>' for k, v in COL.items()) + "</defs>")
    begin.size = w, h


def save(name):
    add("</svg>")
    open(os.path.join(HERE, name), "w", encoding="utf-8").write("\n".join(parts) + "\n")
    bad, (w, h) = [], begin.size
    for i, t in enumerate(texts):
        if t[0] < 4 or t[2] > w - 4 or t[3] > h - 2:
            bad.append(("그림 밖", t[4]))
        if t[5] and (t[0] < t[5][0] + 3 or t[2] > t[5][1] - 3):
            bad.append(("상자 밖", t[4], round(t[2] - t[0]), round(t[5][1] - t[5][0])))
        for u in texts[i + 1:]:
            if min(t[2], u[2]) - max(t[0], u[0]) > 1 and min(t[3], u[3]) - max(t[1], u[1]) > 1:
                bad.append(("글자 겹침", t[4], u[4]))
    print(name, "문제", len(bad) if _f else "검사 안 함(PIL 없음)")
    for q in bad:
        print("  ", *q)


def box(x, y, w, h, t, sub="", c=D, dash=False, size=15):
    """가운데 정렬 상자. sub 는 문자열이나 줄 목록"""
    rect(x, y, w, h, c[1], c[0], 8, 1.8, ' stroke-dasharray="6 4"' if dash else "")
    subs = [sub] if isinstance(sub, str) and sub else list(sub or [])
    y0 = y + h / 2 + 5 - 9 * len(subs)
    text(x + w / 2, y0, t, size, "bold", "middle", inside=(x, x + w))
    for i, s in enumerate(subs):
        text(x + w / 2, y0 + 19 + 17 * i, s, 12.5, "normal", "middle", "#555", inside=(x, x + w))


def wire(pts, k="g", both=False, label=None, at=None, anchor="middle", sw=1.8, dash=False):
    path(pts, COL[k], sw, (f' marker-start="url(#{k})"' if both else "") + f' marker-end="url(#{k})"' + (' stroke-dasharray="6 4"' if dash else ""))
    if label:
        x, y = at or ((pts[0][0] + pts[1][0]) / 2, pts[0][1] - 7)
        text(x, y, label, 12, "normal", anchor, "#444")


def legend(x, y, items):
    for k, s in items:
        path([(x, y), (x + 26, y)], COL[k], 3)
        text(x + 33, y + 5, s, 13, fill="#444")
        x += 33 + len(s) * 11.5 + 26


def lane(W, y, h, name, c):
    rect(24, y, W - 48, h, "#fff", "#d5d5d5", 10)
    text(40, y + 26, name, 16, "bold", fill=c[0])


def pins(f, key):
    o = {}
    for q in csv.DictReader(open(os.path.join(HERE, "..", "pinmap", f), encoding="utf-8-sig")):
        o.setdefault(q["넷"], []).append(q[key].split("/")[0])
    return o


H5, E5 = pins("hpm5361.csv", "핀 이름"), pins("ecp5.csv", "볼")
hp, ep = (lambda n: H5[n][0]), (lambda n: E5[n][0])


# ---- CAN 프레임 계산
def crc15(bits):
    c = 0
    for b in bits:
        c = ((c << 1) & 0x7FFF) ^ (0x4599 if b ^ (c >> 14) else 0)
    return c


def frame(cid, data):
    """표준 ID 데이터 프레임. [(값, 필드, 스터프인가)]"""
    n = lambda v, w: [(v >> (w - 1 - i)) & 1 for i in range(w)]
    raw = [(0, "SOF")] + [(b, "ID") for b in n(cid, 11)] + [(0, "RTR"), (0, "IDE"), (0, "r0")] + [(b, "DLC") for b in n(len(data), 4)] + [(b, "데이터") for d in data for b in n(d, 8)]
    crc = crc15([b for b, _ in raw])
    raw += [(b, "CRC") for b in n(crc, 15)]
    assert crc15([b for b, _ in raw]) == 0        # CRC 까지 넣고 다시 계산하면 0 이어야 한다
    out, run = [], []
    for b, f in raw:
        out.append((b, f, False))
        run = run + [b] if run and run[-1] == b else [b]
        if len(run) == 5:
            out.append((1 - b, f, True))
            run = [1 - b]
    return out + [(1, "구분", False), (0, "ACK", False), (1, "구분", False)] + [(1, "EOF", False)] * 7, crc


FR, CRC = frame(0x123, [0x55])


def wave(x0, y0, h, dx, bits, color, sw=2.4, prev=1, slope=0):
    """1 은 위(y0), 0 은 아래(y0+h)"""
    p, v = [(x0 - dx * .8, y0 if prev else y0 + h)], prev
    for i, b in enumerate(bits):
        x = x0 + i * dx
        if b != v:
            p += [(x, y0 if v else y0 + h), (x + slope, y0 if b else y0 + h)]
            v = b
    p.append((x0 + len(bits) * dx, y0 if v else y0 + h))
    path(p, color, sw, ' stroke-linejoin="round"')


def board():
    W, H = 1400, 1190
    begin(W, H, "BARAM-CAN R1.0 보드 블록도")
    text(40, 50, "BARAM-CAN R1.0 — 보드 블록도", 26, "bold")
    legend(870, 45, (("b", "CAN 버스"), ("d", "디지털"), ("k", "클럭"), ("g", "제어"), ("w", "전원")))
    CY, CH = 150, 650
    HX, HW, EX, EW = 330, 210, 700, 210
    for x, w, c, t, s in ((HX, HW, MCU, "HPM5361ICB1 (U6)", ("RISC-V 480 MHz · LQFP100", "플래시 1 MB · SRAM 288 KB")), (EX, EW, FPGA, "ECP5 (U5)", ("LFE5U-25F · 256볼 BGA", "LUT 24K · 메모리 1,008 Kb"))):
        rect(x, CY, w, CH, c[0], c[1], 14, 2)
        text(x + w / 2, CY + CH - 52, t, 19, "bold", "middle", "#fff")
        for i, q in enumerate(s):
            text(x + w / 2, CY + CH - 31 + 18 * i, q, 12.5, "normal", "middle", "#e3ecf5")
    port = lambda x, y, s, a: text(x, y + 5, s, 12.5, "bold", a, "#fff")
    # 왼쪽: MCU 에 붙은 것
    left = [("USB-C (CN3)", "ESD(D3) · 5 V 입력", "USB HS", D, "d", 2), ("디버그 (CN6)", "JTAG · UART · 10핀", "JTAG · UART0", D, "d", 2), ("플래시 16 MB (U11)", "FPGA 회로 파일 보관", "SPI1", D, "d", 2),
            ("버튼 (SW3 · SW4)", "RESET · BOOT", "RESETN · " + hp("BOOT_MODE0"), G, "g", 1), ("크리스털 (X1)", "24 MHz", "XTAL", K, "k", 1), ("상태 LED (LED5)", "LED", hp("LED_STAT"), G, "g", 0)]
    for i, (t, s, p, c, k, way) in enumerate(left):
        y = CY + 36 + i * 82
        box(40, y, 205, 56, t, s, c)
        a, b = (247, y + 28), (HX - 3, y + 28)
        wire([b, a] if way == 0 else [a, b], k, way == 2)
        port(HX + 12, y + 28, p, "start")
    # 가운데: MCU 와 FPGA 사이
    mid = [("CAN1_TX_MCU", hp("CAN1_TX_MCU"), ep("CAN1_TX_MCU"), "d", 1), ("CAN2_TX_MCU", hp("CAN2_TX_MCU"), ep("CAN2_TX_MCU"), "d", 1), ("데이터 링크 · 4선", "SPI2", " ".join(ep(f"LINK_D{i}") for i in range(4)), "d", 2),
           ("IRQ", hp("LINK_IRQ"), ep("LINK_IRQ"), "g", 0), ("SYNC", hp("LINK_SYNC"), ep("LINK_SYNC"), "g", 1), ("제어 UART · 2선", "UART3", f'{ep("CTL_TO_FPGA")} {ep("CTL_TO_MCU")}', "d", 2), ("회로 올리기 · JTAG", "SPI3", "JTAG", "d", 2), ("PROGRAMN · DONE", f'{hp("FPGA_PROGRAMN")} · {hp("FPGA_DONE")}', f'{ep("FPGA_PROGRAMN")} · {ep("FPGA_DONE")}', "g", 2)]
    for i, (n, p, q, k, way) in enumerate(mid):
        y = CY + 58 + i * 63
        a, b = (HX + HW + 3, y), (EX - 3, y)
        wire([b, a] if way == 0 else [a, b], k, way == 2, n)
        port(HX + HW - 12, y, p, "end")
        port(EX + 12, y, q, "start")
    # 오른쪽: FPGA 에 붙은 것
    R, X1, X2 = EX + EW, 1000, 1210
    for n, y, jx, ty, hx in ((1, CY + 14, 965, 96, HX + 60), (2, CY + 106, 943, 124, HX + 150)):   # 바깥 선이 왼쪽으로 가야 서로 엇갈리지 않는다
        box(X1, y, 165, 72, f"TCAN1044V (U{n})", ("CAN 트랜시버", "차동 ↔ 0/1"), B)
        box(X2, y, 150, 72, f"CAN{n} 단자 (CN{n})", (f"TVS(D{n})", f"120 Ω 스위치(SW{n})"), B, size=14)
        wire([(X1 + 167, y + 36), (X2 - 3, y + 36)], "b", True)
        wire([(X1 - 3, y + 20), (R + 3, y + 20)], "d")
        wire([(R + 3, y + 54), (X1 - 3, y + 54)], "d")
        port(R - 12, y + 20, f'RX {ep(f"CAN{n}_RX")}', "end")
        port(R - 12, y + 54, f'TX {ep(f"CAN{n}_TX")}', "end")
        dot(jx, y + 20, COL["d"])
        hop = "".join(f"L{jx} {q + 6}a6 6 0 0 1 0 -12" for q in ((CY + 68, CY + 34) if n == 2 else ()))   # CAN1 의 TX, RX 를 건너뛴다
        add(f'<path d="M{jx} {y + 20}{hop}L{jx} {ty}L{hx} {ty}L{hx} {CY - 3}" stroke="{COL["d"]}" stroke-width="1.8" fill="none" marker-end="url(#d)"/>')
        text(715, ty - 7, f"CAN{n}_RX — 같은 선을 FPGA 와 MCU 가 함께 받는다", 12.5, "normal", "middle", "#444")
        text(hx, CY + 17, hp(f"CAN{n}_RX"), 12.5, "bold", "middle", "#fff")
    rows = [("SDRAM 32 MB (U7)", "W9825G6KH-6 · 16비트 · 최대 166 MHz", 360, D, "d", 2, "SDRAM 39선"), ("버퍼 74LVC125 (U12~U15)", "입력 5 V 가능 · 출력 3.3 V", 200, D, "d", 2, "EXT IO"), ("오실레이터 (X2)", "25 MHz · 10 ppm", 200, K, "k", 1, "CLK " + ep("CLK_25M")),
            ("LED 1~4", "FPGA 가 켠다", 200, G, "g", 0, "LED"), ("ECP5 JTAG 패드 (CN7)", "부품은 달지 않음", 200, D, "d", 2, "JTAG")]
    for i, (t, s, w, c, k, way, p) in enumerate(rows):
        y = CY + 204 + i * 74
        box(X1, y, w, 56, t, s, c)
        a, b = (R + 3, y + 28), (X1 - 3, y + 28)
        wire([a, b] if way != 1 else [b, a], k, way == 2)
        port(R - 12, y + 28, p, "end")
    y = CY + 278
    box(1240, y, 120, 56, "EXT IO (CN5)", "패드 · 33 Ω · ESD", D, size=14)
    wire([(1202, y + 28), (1237, y + 28)], "d", True)
    text(1300, CY + 356, "IN 1~4 · GPIO 1~4", 12, "normal", "middle", "#444")
    text(1300, CY + 373, "TRIG OUT 1~2", 12, "normal", "middle", "#444")
    # 전원
    PY = 826
    rect(24, PY, W - 48, 340, "#fffdfd", "#e3b5b5", 10)
    text(40, PY + 28, "전원", 16, "bold", fill=W_[0])
    box(40, PY + 142, 110, 60, "USB 5 V", "퓨즈 (F1)", W_)
    r = [PY + 42 + 74 * i for i in range(4)]
    path([(152, PY + 172), (184, PY + 172)], W_[0])
    path([(184, r[0] + 30), (184, r[3] + 30)], W_[0])
    wire([(184, r[0] + 30), (217, r[0] + 30)], "w")
    box(220, r[0], 190, 60, "TPS62826 (U4)", "3.3 V 벅", W_)
    wire([(412, r[0] + 30), (447, r[0] + 30)], "w")
    box(450, r[0], 110, 60, "+3V3", "전원 LED(LED6)", W_)
    wire([(562, r[0] + 30), (647, r[0] + 30)], "w")
    box(650, r[0], 710, 60, "MCU · SDRAM · 플래시 · 버퍼 · ECP5 의 IO · 트랜시버의 IO", "MCU 코어 전압은 칩 안의 DC-DC 가 3.3 V 에서 만든다 (L3)", W_)
    path([(600, r[0] + 30), (600, r[1] + 30)], W_[0])
    dot(600, r[0] + 30, W_[0])
    wire([(600, r[1] + 30), (647, r[1] + 30)], "w")
    box(650, r[1], 190, 60, "ME6211 (U8)", "2.5 V LDO", W_)
    wire([(842, r[1] + 30), (877, r[1] + 30)], "w")
    box(880, r[1], 110, 60, "+2V5", "", W_)
    wire([(992, r[1] + 30), (1027, r[1] + 30)], "w")
    box(1030, r[1], 330, 60, "ECP5 보조 전원", "3.3 V 가 먼저, 2.5 V 가 뒤따른다", W_)
    wire([(184, r[2] + 30), (217, r[2] + 30)], "w")
    box(220, r[2], 190, 60, "TPS62826 (U3)", "1.1 V 벅", W_)
    wire([(412, r[2] + 30), (447, r[2] + 30)], "w")
    box(450, r[2], 110, 60, "+1V1", "", W_)
    wire([(562, r[2] + 30), (647, r[2] + 30)], "w")
    box(650, r[2], 710, 60, "ECP5 코어", f'MCU 의 {hp("FPGA_PWR_EN")}(FPGA_PWR_EN)이 켜 준다. USB 연결 전에는 꺼져 있다', W_)
    wire([(184, r[3] + 30), (647, r[3] + 30)], "w")
    box(650, r[3], 710, 60, "TCAN1044V 두 개의 버스 구동 전원", "5 V 를 바로 쓴다", W_)
    save("block-board.svg")


def function():
    W, H = 1400, 1130
    begin(W, H, "BARAM-CAN R1.0 기능 블록도")
    text(40, 50, "BARAM-CAN R1.0 — 기능 블록도", 26, "bold")
    legend(790, 45, (("b", "CAN 버스"), ("f", "FPGA 회로"), ("m", "MCU 펌웨어"), ("d", "디지털"), ("w", "전원")))
    # 1. 측정
    y = 76
    lane(W, y, 372, "1. 듣기 — 버스의 변화를 시각과 함께 적는다", F)
    rect(384, y + 42, 976, 312, "none", F[0], 10, 1.2, ' stroke-dasharray="5 4"')
    text(398, y + 62, "FPGA (ECP5)", 13, "bold", fill=F[0])
    yy, h = y + 76, 84
    box(40, yy, 130, h, "CAN 버스", ("CAN1 · CAN2",), B)
    box(212, yy, 130, h, "트랜시버", ("전압 차이를", "0 과 1 로"), B)
    ch = [(400, 150, "표본", ("5 ns 마다", "0/1 을 읽는다")), (600, 150, "에지 찾기", ("1→0, 0→1", "짧은 튐도 표시")), (800, 150, "시각 붙이기", ("모든 입력이", "시계 하나를 쓴다"))]
    wire([(172, yy + h / 2), (209, yy + h / 2)], "b")
    wire([(344, yy + h / 2), (397, yy + h / 2)], "d", label="RXD", at=(362, yy + h / 2 - 8))
    for i, (x, w, t, s) in enumerate(ch):
        box(x, yy, w, h, t, s, F)
        if i:
            wire([(x - 48, yy + h / 2), (x - 3, yy + h / 2)], "f")
    box(212, y + 252, 130, h, "외부 신호", ("EXT IN 1~4", "GPIO 1~4"), D)
    path([(344, y + 294), (875, y + 294)], COL["d"])
    wire([(875, y + 294), (875, yy + h + 3)], "d")
    text(610, y + 287, "CAN 과 같은 시계로 기록", 12, fill="#444")
    out = [("에지 기록", "언제 0/1 이 바뀌었나", y + 60), ("비트 해석", "ID · 데이터 · CRC · ACK", y + 134), ("규칙 엔진", "조건이 맞으면 동작", y + 252)]
    path([(952, yy + h / 2), (1000, yy + h / 2)], COL["f"])
    path([(1000, y + 88), (1000, y + 294)], COL["f"])
    for t, s, q in out:
        wh = 56 if t != "규칙 엔진" else 84
        box(1040, q, 200, wh, t, s if wh == 56 else (s, "값만 바꿔 규칙을 바꾼다"), F)
        wire([(1000, q + wh / 2), (1037, q + wh / 2)], "f")
    wire([(1140, y + 192), (1140, y + 249)], "f", label="ID · 데이터", at=(1150, y + 225), anchor="start")
    box(40, y + 252, 130, h, "PC 설정", ("통신 속도 · 규칙", "MCU 가 전달"), M)
    path([(105, y + 338), (105, y + 345), (1256, y + 345), (1256, y + 162)], COL["m"])
    wire([(1256, y + 162), (1243, y + 162)], "m")
    wire([(1256, y + 320), (1243, y + 320)], "m")
    text(610, y + 338, "속도를 알아야 비트를 나누고, 규칙을 알아야 끼어든다", 12, fill="#444")
    text(1300, y + 93, "3번으로", 13, "bold", "middle", F[0])
    text(1300, y + 167, "3번으로", 13, "bold", "middle", F[0])
    text(1300, y + 299, "2 · 3번으로", 13, "bold", "middle", F[0])
    # 2. 송신
    y = 464
    lane(W, y, 196, "2. 보내기와 끼어들기 — 송신선은 FPGA 를 지나야 버스로 나간다", D)
    yy, h = y + 52, 76
    box(40, yy, 150, h, "PC", ("보낼 프레임",), G)
    box(250, yy, 190, h, "MCU 의 CAN 컨트롤러", ("재전송 · ACK · 오류 처리",), M)
    rect(500, y + 36, 520, 144, "none", F[0], 10, 1.2, ' stroke-dasharray="5 4"')
    text(514, y + 170, "FPGA (ECP5)", 13, "bold", fill=F[0])
    box(560, yy, 190, h, "송신 스위치", ("통과 · 차단 · 0 을 끼움",), F)
    box(820, yy, 180, h, "규칙 엔진", ("언제 끼어들지 정한다",), F)
    box(1080, yy, 120, h, "트랜시버", ("0/1 → 전압",), B)
    box(1240, yy, 120, h, "CAN 버스", "", B)
    wire([(192, yy + 38), (247, yy + 38)], "d", label="USB", at=(219, yy + 31))
    wire([(442, yy + 38), (557, yy + 38)], "d", label="TX_MCU", at=(470, yy + 31))
    wire([(817, yy + 38), (753, yy + 38)], "f")
    path([(655, yy + h + 2), (655, y + 156), (1040, y + 156), (1040, yy + 38)], COL["d"])
    wire([(1040, yy + 38), (1077, yy + 38)], "d", label="TXD", at=(1058, yy + 31))
    wire([(1202, yy + 38), (1237, yy + 38)], "b")
    wire([(910, yy - 2), (910, y + 26), (1080, y + 26)], "f", label="TRIG OUT 1~2 → 오실로스코프", at=(1090, y + 31), anchor="start")
    # 3. PC 로
    y = 676
    lane(W, y, 206, "3. PC 로 보내기 — 넘치지 않게 SDRAM 에 먼저 모은다", M)
    yy, h = y + 52, 76
    box(40, yy, 190, h, "에지 · 프레임 · 사건", ("모두 같은 시각을 쓴다",), F)
    box(290, yy, 200, h, "SDRAM 순환 버퍼", ("32 MB", "꽉 차면 오래된 것부터 지움"), F)
    box(560, yy, 190, h, "데이터 링크", ("SPI 4선 + IRQ",), D)
    box(820, yy, 210, h, "MCU", ("묶어서 USB High-Speed 로",), M)
    box(1100, yy, 260, h, "baram-can-studio", ("표 · 파형 · 신호 · 기록 파일",), G)
    for a, b, k in ((232, 287, "f"), (492, 557, "f"), (752, 817, "d"), (1032, 1097, "d")):
        wire([(a, yy + 38), (b, yy + 38)], k)
    path([(135, yy + h + 2), (135, y + 168), (655, y + 168)], COL["f"])
    wire([(655, y + 168), (655, yy + h + 3)], "f")
    text(395, y + 161, "해석한 프레임은 바로 보낸다", 12, "normal", "middle", "#444")
    text(395, y + 188, "에지는 링크가 따라가면 모두, 못 따라가면 조건이 맞은 앞뒤만 보낸다", 12, "normal", "middle", "#444")
    # 4. 켜는 순서
    y = 898
    lane(W, y, 208, "4. 켜는 순서 — FPGA 가 준비되기 전에는 버스를 건드리지 않는다", W_)
    st = [("USB 연결", ("3.3 V → 2.5 V", "PWR LED 켜짐"), W_), ("MCU 시작", ("USB 연결을 마친다", "상태 LED"), M), ("FPGA 코어 켜기", ("FPGA_PWR_EN", "1.1 V"), W_), ("회로 올리기", ("플래시 → MCU", "→ JTAG → ECP5"), M), ("DONE 확인", ("FPGA 동작 시작",), F), ("CAN 열기", ("통과 · 듣기 선택",), M)]
    for i, (t, s, c) in enumerate(st):
        x = 40 + i * 224
        box(x, y + 46, 180, 84, t, s, c)
        if i:
            wire([(x - 42, y + 88), (x - 3, y + 88)], "g")
    rect(40, y + 146, 1076, 44, "#fdf6ec", "#d9a441", 8, 1.4)
    text(56, y + 173, "이 동안 CAN1_TX · CAN2_TX 는 4.7 kΩ 풀업이 1(아무것도 안 보냄)로 잡고, GPIO 출력 버퍼도 풀업으로 꺼 둔다. TRIG OUT 은 풀다운이 0 으로 잡는다", 13.5, fill="#333")
    save("block-function.svg")


def tap():
    W, H = 1400, 1164
    begin(W, H, "FPGA 가 CAN 선에 붙는 자리")
    text(40, 50, "FPGA 는 어디에서 신호를 보나", 26, "bold")
    legend(870, 45, (("b", "CAN 버스"), ("d", "디지털 신호"), ("f", "FPGA 회로"), ("m", "MCU")))

    def bus(y, h, name):
        for x, s in ((1236, "H"), (1254, "L")):
            path([(x, y), (x, y + h)], B[0], 3)
            text(x, y - 7, s, 12, "bold", "middle", B[0])
        text(1245, y + h + 20, name, 12.5, "normal", "middle", "#444")

    def one(y, title, note, sw, rule, rx):
        lane(W, y, 334, title, F)
        for i, s in enumerate(note):
            text(40, y + 52 + 20 * i, s, 13.5, fill="#444")
        t = y + 114
        box(40, t, 170, 190, "MCU", ("CAN 컨트롤러",), M)
        rect(340, t - 10, 520, 210, F[1], F[0], 10, 1.8)
        text(356, t + 188, "FPGA (ECP5)", 13, "bold", fill=F[0])
        box(1000, t, 130, 190, "트랜시버", ("TCAN1044V",), B)
        bus(t, 190, "CAN 버스")
        wire([(1132, t + 95), (1233, t + 95)], "b", True)
        for i, q in enumerate(("장치 A", "장치 B")):
            box(1290, t + 20 + 90 * i, 76, 60, q, "", B, size=14)
            path([(1255, t + 50 + 90 * i), (1290, t + 50 + 90 * i)], B[0], 2)
        # RX: 갈라진다
        ry = t + 34
        box(560, t + 8, 180, 52, "측정", "시각 · 비트 해석", F)
        wire([(997, ry), (743, ry)], "d", sw=2.6)
        dot(930, ry, COL["d"], 6)
        wire([(930, ry), (930, t - 32), (125, t - 32), (125, t - 3)], "d", sw=2.6)
        text(985, ry - 9, "RXD", 12.5, "bold", "end", D[0])
        text(655, t - 40, rx, 12.5, "normal", "middle", "#444")
        # TX: FPGA 를 지난다
        ty = t + 124
        box(560, ty - 26, 180, 52, *sw, F)
        wire([(212, ty), (557, ty)], "d", sw=2.6)
        text(222, ty - 9, "TX_MCU", 12.5, "bold", "start", D[0])
        wire([(743, ty), (997, ty)], "d", sw=2.6)
        text(968, ty - 9, "TXD", 12.5, "bold", "end", D[0])
        if rule:
            wire([(650, t + 62), (650, ty - 29)], "f", sw=2.2, label=rule, at=(662, t + 84), anchor="start")

    one(76, "가. 듣기 — 버스로 아무것도 내보내지 않는다", ("수신선(RXD)은 둘로 갈라져 있다. 송신선은 FPGA 가 1 로 막아 두므로 MCU 의 ACK 도 나가지 않는다.",), ("차단", "TXD = 항상 1"), None, "같은 신호가 MCU 로도 간다. FPGA 는 엿듣기만 하므로 MCU 는 차이를 모른다")
    one(426, "나. 통과와 끼어들기 — 원하는 순간에 0 을 덮어쓴다", ("평소에는 MCU 의 송신을 그대로 통과시킨다. 조건이 맞은 비트에서만 FPGA 가 0 을 낸다. CAN 에서는 0 이 1 을 이긴다.",), ("통과 + 0 끼우기", "둘 중 하나라도 0 이면 0"), "조건이 맞으면", "FPGA 가 끼운 0 도 버스를 거쳐 되돌아오므로 MCU 도 그 결과를 본다")
    y = 776
    lane(W, y, 366, "다. 사이에 끼우기 — 버스를 끊고 두 채널 사이에서 바꿔 전달한다", F)
    text(40, y + 52, "0 을 1 로 바꾸려면 원래 신호가 상대에게 직접 닿지 않아야 한다. 그래서 CAN1 과 CAN2 사이에 보드를 넣는다.", 13.5, fill="#444")
    t = y + 92
    box(40, t + 30, 100, 90, "장치 A", "", B)
    box(210, t, 150, 150, "CAN1", ("단자 + 트랜시버",), B)
    rect(470, t - 14, 460, 178, F[1], F[0], 10, 1.8)
    text(486, t + 155, "FPGA (ECP5)", 13, "bold", fill=F[0])
    box(1040, t, 150, 150, "CAN2", ("단자 + 트랜시버",), B)
    box(1260, t + 30, 100, 90, "장치 B", "", B)
    wire([(142, t + 75), (207, t + 75)], "b", True, sw=2.6)
    wire([(1192, t + 75), (1257, t + 75)], "b", True, sw=2.6)
    box(600, t + 4, 200, 54, "A → B 전달", "그대로 · 바꿔서 · 버림", F)
    box(600, t + 80, 200, 54, "B → A 전달", "그대로 · 바꿔서 · 버림", F)
    for (a, b), yy, s in (((362, 597), t + 31, "RXD"), ((803, 1037), t + 31, "TXD")):
        wire([(a, yy), (b, yy)], "d", sw=2.6)
        text((a + b) / 2 + (-60 if s == "RXD" else 60), yy - 9, s, 12.5, "bold", "middle", D[0])
    for (a, b), yy, s in (((597, 362), t + 107, "TXD"), ((1037, 803), t + 107, "RXD")):
        wire([(a, yy), (b, yy)], "d", sw=2.6)
        text((a + b) / 2 + (-60 if s == "TXD" else 60), yy - 9, s, 12.5, "bold", "middle", D[0])
    rect(40, t + 184, 1320, 72, "#fdf6ec", "#d9a441", 8, 1.4)
    text(56, t + 210, "주의: 내가 낸 0 은 내 RXD 로도 되돌아온다. 되돌아온 0 을 다시 전달하면 두 버스가 0 으로 굳으므로, 어느 쪽이 먼저 0 을 냈는지 기억해야 한다.", 13.5, fill="#333")
    text(56, t + 234, "트랜시버를 두 번 더 지나 신호가 늦어지므로, 쓸 수 있는 속도와 선 길이는 줄어든다.", 13.5, fill="#333")
    save("fpga-tap.svg")


def measure():
    W, H = 1400, 1240
    begin(W, H, "FPGA 가 파형을 시각으로 바꾸는 방법")
    text(40, 50, "파형을 시각으로 바꾼다", 26, "bold")
    text(1360, 48, "예: 500 kbps(1비트 = 2 µs), ID 0x123 의 앞부분", 14, "normal", "end", "#555")
    bits = [b for b, _, _ in FR[:13]]
    X0, dx = 250, 78
    XE = X0 + dx * len(bits)
    # 1. 전압 → 0/1
    y = 76
    lane(W, y, 386, "1. 트랜시버가 전압 차이를 0 과 1 로 바꾼다", B)
    ya, yb, yc = y + 62, y + 180, y + 296
    p = [(X0 - 66, 0)]
    for h_, col, name in ((-1, B[0], "CANH"), (1, D[0], "CANL")):
        p, v = [(X0 - 66, ya + 34)], 1
        for i, b in enumerate(bits):
            if b != v:
                x = X0 + i * dx
                p += [(x, ya + 34 + (0 if v else h_ * 30)), (x + (3 if b == 0 else 6), ya + 34 + (0 if b else h_ * 30))]
                v = b
        p.append((XE, ya + 34 + (0 if v else h_ * 30)))
        path(p, col, 2.6, ' stroke-linejoin="round"')
        text(40, ya + 34 + h_ * 18 + 5, name, 14, "bold", fill=col)
    text(XE + 12, ya + 9, "3.5 V", 12.5, fill="#555"), text(XE + 12, ya + 39, "2.5 V", 12.5, fill="#555"), text(XE + 12, ya + 69, "1.5 V", 12.5, fill="#555")
    text(40, yb + 22, "두 선의 차이", 14, "bold")
    text(40, yb + 42, "CANH − CANL", 12.5, fill="#555")
    q, v = [(X0 - 66, yb + 60)], 1
    for i, b in enumerate(bits):
        if b != v:
            x = X0 + i * dx
            q += [(x, yb + (60 if v else 0)), (x + (3 if b == 0 else 6), yb + (60 if b else 0))]
            v = b
    q.append((XE, yb + (60 if v else 0)))
    rect(X0 - 66, yb + 33, XE - X0 + 66, 12, "#ffe9b8")
    path(q, "#222", 2.6, ' stroke-linejoin="round"')
    text(XE + 12, yb + 5, "2 V = 0", 12.5, fill="#555"), text(XE + 12, yb + 65, "0 V = 1", 12.5, fill="#555")
    text(XE + 12, yb + 43, "판정 0.5~0.9 V", 12.5, fill="#a06a00")
    text(40, yc + 20, "RXD", 14, "bold", fill=D[0])
    text(40, yc + 40, "FPGA 가 보는 것", 12.5, fill="#555")
    wave(X0, yc, 40, dx, bits, D[0], 2.8)
    for i, b in enumerate(bits):
        text(X0 + (i + .5) * dx, yc + (27 if 1 else 0), str(b), 15, "bold", "middle", "#444")
        path([(X0 + i * dx, yc + 48), (X0 + i * dx, yc + 54)], "#999", 1.2)
    names = ["SOF"] + [f"ID{10 - i}" for i in range(11)] + ["RTR"]
    for i, n in enumerate(names):
        text(X0 + (i + .5) * dx, yc + 68, n, 12, "normal", "middle", "#666")
    # 2. 표본
    y = 478
    lane(W, y, 300, "2. FPGA 가 5 ns 마다 읽어서, 값이 바뀐 순간의 시계를 적는다 (에지 하나를 크게 본 것)", F)
    n, sx, s0 = 20, 50, 250
    e = 9.45                               # 에지 자리(표본 단위)
    yk, yr, ys = y + 60, y + 122, y + 206
    text(40, yk + 14, "200 MHz 시계", 14, "bold", fill=K[0])
    text(40, yk + 33, "25 MHz × 8 (PLL)", 12.5, fill="#555")
    ck = []
    for i in range(n):
        x = s0 + i * sx
        ck += [(x, yk + 24), (x, yk), (x + sx / 2, yk), (x + sx / 2, yk + 24)]
    path(ck + [(s0 + n * sx, yk + 24)], K[0], 1.8)
    text(40, yr + 24, "RXD", 14, "bold", fill=D[0])
    text(40, yr + 43, "확대: 가로 100 ns", 12.5, fill="#555")
    xe = s0 + e * sx
    path([(s0 - 40, yr), (xe - 6, yr), (xe + 8, yr + 46), (s0 + n * sx, yr + 46)], D[0], 2.8)
    text(40, ys + 14, "읽은 값", 14, "bold", fill=F[0])
    text(40, ys + 48, "시계 숫자", 14, "bold")
    base = 1000000
    for i in range(n):
        x = s0 + i * sx
        v = 1 if i < e else 0
        path([(x, yk + 28), (x, ys - 4)], "#ccc", 1, ' stroke-dasharray="3 3"')
        dot(x, yr if v else yr + 46, F[0], 4)
        hot = i == int(e) + 1
        if hot:
            rect(x - 36, ys - 4, 72, 62, "#d9f3ee", F[0], 6, 1.6)
        text(x, ys + 15, str(v), 16, "bold", "middle", F[0] if hot else "#333")
        if hot or i in (0, n - 1):
            text(x, ys + 48, f"{base - (int(e) + 1) + i:,}", 12 if hot else 12, "bold" if hot else "normal", "middle", "#111" if hot else "#777")
    xh = s0 + (int(e) + 1) * sx
    text(xh + 40, ys + 80, "1 다음에 0 이 나왔다 → “RXD 가 0 이 됨, 시각 1,000,000” 을 기록", 13.5, "bold", "start", F[0])
    path([(xh, ys + 60), (xh, ys + 76), (xh + 34, ys + 76)], F[0], 1.6)
    # 3. 기록
    y = 794
    lane(W, y, 422, "3. 적힌 시각의 차이로 비트 수와 어긋남을 안다", D)
    skew = 25                              # 트랜시버: 0→1 은 90 ns, 1→0 은 65 ns 걸린다(데이터시트 대표값)
    ed, v = [], 1
    for i, b in enumerate(bits):
        if b != v:
            ed.append((i, b, i * 2000 + (skew if b else 0)))
            v = b
    cols = [(56, "에지"), (170, "시계 숫자"), (320, "앞 에지와의 간격"), (490, "비트로 나누면"), (640, "읽은 비트"), (770, "딱 맞는 길이와의 차이")]
    ty = y + 60
    rect(40, ty - 18, 880, 28, "#eef3fb")
    for x, s in cols:
        text(x, ty + 1, s, 13, "bold")
    for k, (i, b, t) in enumerate(ed):
        yy = ty + 34 + k * 36
        path([(40, yy + 14), (920, yy + 14)], "#e2e2e2", 1)
        text(56, yy, "1 → 0" if b == 0 else "0 → 1", 14, "bold", fill=D[0] if b == 0 else "#b05a00")
        text(170, yy, f"{base + t // 5:,}", 14)
        if k:
            w = t - ed[k - 1][2]
            m = round(w / 2000)
            text(320, yy, f"{w:,} ns", 14)
            text(490, yy, f"{w / 2000:.3f} → {m}", 14)
            text(640, yy, str(ed[k - 1][1]) * m, 14, "bold")
            text(770, yy, f"{w - m * 2000:+d} ns".replace("-", "−"), 14, fill="#b05a00")
        else:
            text(320, yy, "프레임 시작", 14, fill="#555")
    rect(950, y + 42, 410, 300, "#f7fbff", "#bcd0ee", 8, 1.4)
    text(970, y + 70, "+25, −25 ns 는 왜 생기나", 15, "bold")
    fall = [t for _, b, t in ed if b == 0]
    lines = ["트랜시버는 1→0 을 약 65 ns, 0→1 을 약 90 ns 만에", "전한다. 그래서 0 은 25 ns 길게, 1 은 짧게 보인다.", "버스가 이상한 것이 아니라 부품의 성질이다.", "",
             "1→0 끼리만 재면 이 차이가 사라진다:"]
    for i, s in enumerate(lines):
        text(970, y + 98 + i * 22, s, 13.5, fill="#444")
    for i in range(1, len(fall)):
        w = fall[i] - fall[i - 1]
        text(990, y + 214 + (i - 1) * 24, f"{w:,} ns = 2,000 ns × {w // 2000}", 14, "bold", fill=D[0])
    text(970, y + 296, "상대 장치의 비트 속도는 이 값으로 잰다.", 13.5, fill="#444")
    text(970, y + 320, "CAN 컨트롤러도 1→0 에지로만 박자를 맞춘다.", 13.5, fill="#444")
    text(56, y + 372, "바뀐 순간만 적으므로 버스가 조용하면 기록이 늘지 않는다. 그래도 파형은 그대로 되살릴 수 있다.", 13.5, fill="#444")
    text(56, y + 396, "시계 숫자 1 은 5 ns 이다. 지연 값은 TCAN1044V 데이터시트의 대표값이고, 이 보드에서 잰 값이 아니다.", 13.5, fill="#444")
    save("fpga-measure.svg")


FC = {"SOF": "#d9d9d9", "ID": "#bcd6fb", "RTR": "#e6e6e6", "IDE": "#e6e6e6", "r0": "#e6e6e6", "DLC": "#fbe3a6", "데이터": "#bfe8cc", "CRC": "#dccdf6", "구분": "#eeeeee", "ACK": "#f9c6c6", "EOF": "#eeeeee"}


def decode():
    W, H = 1400, 884
    begin(W, H, "비트를 CAN 프레임으로 읽으면서 여유를 함께 재는 방법")
    text(40, 50, "프레임을 읽으면서 “여유”도 잰다", 26, "bold")
    text(1360, 48, "1칸 = FPGA 시계 한 번 = 5 ns. 500 kbps 는 한 비트가 400칸", 14, "normal", "end", "#555")
    # 1. 프레임
    y = 76
    lane(W, y, 212, "1. 0 과 1 을 잘라 뜻을 읽는다 — 일반 CAN 분석기도 하는 일", G)
    n, X0 = len(FR), 40
    dx, y = 1320 / n, y + 44
    i = 0
    while i < n:
        j = i
        while j < n and FR[j][1] == FR[i][1]:
            j += 1
        f = FR[i][1]
        rect(X0 + i * dx, y + 24, (j - i) * dx, 90, FC[f], "#fff", 0, 1.5)
        if j - i > 2:
            v = {"ID": "ID = 0x123", "DLC": "길이 = 1", "데이터": "데이터 = 0x55", "CRC": f"CRC = 0x{CRC:04X}", "EOF": "끝"}[f]
            text(X0 + (i + j) / 2 * dx, y + 16, v, 13.5, "bold", "middle")
        i = j
    ix = {f: next(k for k, q in enumerate(FR) if q[1] == f) for f in ("SOF", "RTR", "ACK")}
    for f, o, t in (("SOF", .5, "시작"), ("RTR", 1.5, "종류"), ("ACK", .5, "ACK")):
        text(X0 + (ix[f] + o) * dx, y + 16, t, 11.5, "bold", "middle")
    wave(X0, y + 34, 46, dx, [q[0] for q in FR], "#222", 2.2)
    for k, (b, f, s) in enumerate(FR):
        x = X0 + k * dx
        if s:
            rect(x + 1, y + 26, dx - 2, 86, "none", W_[0], 3, 2)
        text(x + dx / 2, y + 106, str(b), 13, "bold", "middle", W_[0] if s else "#333")
    k = next(k for k, q in enumerate(FR) if q[2])
    assert sum(q[2] for q in FR) == 1
    text(X0 + (k + .5) * dx, y + 136, "0 이 5번 이어져서 끼워 넣은 비트. 읽을 때 뺀다", 13, "normal", "middle", W_[0])
    text(1360, y + 136, "결과: ID 0x123, 데이터 55, CRC 맞음", 14, "bold", "end")
    # 2. 여유
    y = 304
    lane(W, y, 382, "2. 읽는 순간까지 얼마나 여유가 있었는지 잰다 — FPGA 가 더 하는 일", F)
    text(40, y + 52, "0 다음에 1 이 오는 비트 하나를 크게 본 것이다. 값은 비트의 80 % 자리(320칸)에서 한 번 읽는다. 그 전에 신호가 1 로 올라와 있어야 한다.", 13.5, fill="#444")
    bit, sp, u = 400, 320, .8
    OK, NG, BAD = B, K, W_
    for m, (name, sub, late, c) in enumerate((("정상", "신호가 바로 올라온다", 20, OK), ("나빠지는 중", "종단 저항이 빠져 천천히 올라온다", 240, NG), ("고장", "읽는 순간까지 못 올라왔다", 360, BAD))):
        px, pw = 40 + m * 448, 424
        rect(px, y + 68, pw, 296, c[1], c[0], 8, 1.6)
        text(px + 18, y + 94, name, 16, "bold", fill=c[0])
        text(px + 18 + width(name, 16, 1) + 12, y + 94, sub, 13, fill="#555")
        bx, hi, lo = px + 58, y + 146, y + 206
        rect(bx, hi - 14, bit * u, lo - hi + 28, "#fff", "#ccc", 0, 1, ' stroke-dasharray="4 4"')
        e, sx = bx + late * u, bx + sp * u
        path([(px + 16, lo), (e - 4, lo), (e + 4, hi), (px + pw - 16, hi)], D[0], 3, ' stroke-linejoin="round"')
        path([(sx, hi - 24), (sx, lo + 14)], F[0], 2.4)
        dot(sx, hi if late < sp else lo, F[0], 7)
        text(sx, hi - 30, "읽는 순간", 13, "bold", "middle", F[0])
        text(px + 22, lo - 8, "0", 14, "bold", fill=D[0])
        text(px + pw - 22, hi + 20, "1", 14, "bold", "end", D[0])
        gap = sp - late
        ay = lo + 28
        for x in (e, sx):
            path([(x, lo + 14), (x, ay + 6)], c[0], 1.2)
        path([(min(e, sx) + 1, ay), (max(e, sx) - 1, ay)], c[0], 2, "" if gap < 0 else f' marker-start="url(#{"b" if c is OK else "k"})" marker-end="url(#{"b" if c is OK else "k"})"')
        text((e + sx) / 2, ay + 22, f"여유 {gap}칸" if gap > 0 else f"{-gap}칸 늦음", 14, "bold", "middle", c[0])
        v = 1 if gap > 0 else 0
        for r, (who, says, col) in enumerate((("일반 분석기", "1 을 읽음 → 정상" if v else "0 을 읽음 → 오류", "#333" if v else W_[0]),
                                              ("FPGA", f"1 을 읽음, 여유 {gap * 5 / 1000:g} µs" + ("" if c is OK else " → 위험") if v else f"0 을 읽음, {-gap * 5 / 1000:g} µs 늦음, 비트 자리", c[0]))):
            yy = y + 272 + r * 44
            rect(px + 14, yy, pw - 28, 36, "#fff", F[0] if r else "#ccc", 5, 1.3)
            text(px + 26, yy + 23, who, 13.5, "bold", fill=F[0] if r else "#666")
            text(px + 126, yy + 23, says, 14, "bold", fill=col, inside=(px + 14, px + pw - 14))
    # 3. 좋은 점
    y = 702
    lane(W, y, 162, "3. 그래서 좋은 점", F)
    for m, (t, s) in enumerate((("고장 나기 전에 안다", ("가운데 그림은 일반 분석기에는 정상으로 보인다", "여유가 300칸에서 80칸으로 준 것은 FPGA 만 안다")),
                                ("오류가 난 자리를 안다", ("몇 번째 비트가 얼마나 늦었는지와", "그때의 파형이 함께 남는다")),
                                ("어느 장치인지 좁힌다", ("여유를 ID 별로 모은다. 한 ID 만 나쁘면 그 장치,", "모두 나쁘면 배선이나 종단 저항을 본다")))):
        box(40 + m * 448, y + 44, 424, 98, t, s, F, size=16)
    save("fpga-decode.svg")


def position():
    W, H = 1400, 1010
    begin(W, H, "FPGA 가 CAN 메시지의 시작과 비트의 자리를 아는 방법")
    text(40, 50, "메시지의 시작과 자리를 아는 방법", 26, "bold")
    text(1360, 48, "모두 FPGA 안에서, 메시지가 지나가는 동안 한다", 14, "normal", "end", "#555")
    # 1. 시작
    y = 76
    lane(W, y, 200, "1. 시작을 찾는다 — 1 이 11번 이어진 뒤 처음 0 이 되는 순간", F)
    pre, idle, nxt = [0, 1, 1, 0], [1] * 11, [0] + [(0x123 >> (10 - i)) & 1 for i in range(9)]
    b = pre + idle + nxt
    dx, X0, yy = 1290 / len(b), 70, y + 62
    a, c = X0 + len(pre) * dx, X0 + (len(pre) + 11) * dx
    rect(X0, yy, a - X0, 88, "#eee", "#fff")
    rect(a, yy, c - a, 88, F[1], "#fff")
    rect(c, yy, dx, 88, FC["SOF"], "#fff")
    rect(c + dx, yy, X0 + len(b) * dx - c - dx, 88, FC["ID"], "#fff")
    for x0, x1, t, col in ((X0, a, "지나가던 메시지", "#666"), (a, c, "버스가 쉰다: 1 이 11번", F[0]), (c, c + dx, "시작", W_[0]), (c + dx, X0 + len(b) * dx, "ID 가 이어진다", D[0])):
        text((x0 + x1) / 2, yy - 8, t, 13.5, "bold", "middle", col)
    wave(X0, yy + 12, 42, dx, b, "#222", 2.4)
    for i in range(11):
        text(a + (i + .5) * dx, yy + 80, str(i + 1), 13, "bold", "middle", F[0])
    path([(c, yy + 4), (c, yy + 92)], W_[0], 2.4)
    text(40, y + 184, "처음 켰을 때와 오류 뒤에도 이렇게 다시 찾는다. 그래서 메시지 중간부터 듣기 시작해도 다음 메시지부터 바로 읽는다.", 13.5, fill="#444")
    # 2. 비트
    y = 292
    lane(W, y, 146, "2. 비트로 나누어 센다", F)
    for m, (t, u) in enumerate((("1→0 마다 다시 맞춘다", ("장치마다 시계가 조금 달라도", "어긋남이 쌓이지 않는다")), ("비트의 정해진 자리에서 읽는다", ("500 kbps 는 400칸 중 320칸째", "속도와 위치는 PC 에서 설정한다")), ("끼워 넣은 비트는 세지 않는다", ("같은 값이 5번 이어지면 다음은 끼운 비트", "자리에서는 빼고 시간은 그대로 잰다")))):
        box(40 + m * 448, y + 42, 424, 86, t, u, F, size=15)
    # 3. 형식
    y = 454
    lane(W, y, 350, "3. 몇 번째 비트인지로 뜻을 안다 — 붉은 비트에서 형식이 갈라진다", F)
    one, S0, A0, E0 = 48, ("시작", "0", 48, "SOF"), ("구분 · ACK", "3비트", 84, "ACK"), ("끝", "7비트", 56, "EOF")
    q = lambda n, p, k=0: (n, p, one, "!" if k else "RTR")
    rows = [("일반 CAN", "11비트 ID", [S0, ("ID", "1~11", 100, "ID"), q("RTR", "12"), q("IDE 0", "13", 1), q("FDF 0", "14", 1), ("길이", "15~18", 64, "DLC"), ("데이터", "19 ~ (0~8 바이트)", 236, "데이터"), ("CRC", "15비트", 118, "CRC"), A0, E0]),
            ("일반 CAN", "29비트 ID", [S0, ("ID 앞", "1~11", 100, "ID"), q("SRR", "12"), q("IDE 1", "13", 1), ("ID 뒤", "14~31", 112, "ID"), q("RTR", "32"), q("FDF 0", "33", 1), q("r0", "34"), ("길이", "35~38", 64, "DLC"), ("데이터", "39 ~ (0~8 바이트)", 176, "데이터"), ("CRC", "15비트", 118, "CRC"), A0, E0]),
            ("CAN-FD", "11비트 ID", [S0, ("ID", "1~11", 100, "ID"), q("RRS", "12"), q("IDE 0", "13", 1), q("FDF 1", "14", 1), q("res", "15"), q("BRS", "16", 1), q("ESI", "17"), ("길이", "18~21", 64, "DLC"), ("데이터", "22 ~ (0~64 바이트)", 210, "데이터"), ("CRC", "21 · 25비트", 118, "CRC"), A0, E0]),
            ("CAN-FD", "29비트 ID", [S0, ("ID 앞", "1~11", 100, "ID"), q("SRR", "12"), q("IDE 1", "13", 1), ("ID 뒤", "14~31", 112, "ID"), q("RRS", "32"), q("FDF 1", "33", 1), q("res", "34"), q("BRS", "35", 1), q("ESI", "36"), ("길이", "37~40", 64, "DLC"), ("데이터", "41 ~ (0~64)", 130, "데이터"), ("CRC", "21 · 25비트", 118, "CRC"), A0, E0])]
    for m, (t, u, fs) in enumerate(rows):
        yy, x = y + 48 + m * 68, 150
        text(40, yy + 19, t, 14, "bold")
        text(40, yy + 37, u, 12.5, fill="#555")
        x0 = x
        for n, p, w, k in fs:
            rect(x, yy, w, 44, "#fdeaea" if k == "!" else FC[k], "#fff", 0, 1.8)
            text(x + w / 2, yy + 19, n, 12.5, "bold", "middle", W_[0] if k == "!" else "#222", inside=(x - 3, x + w + 3))
            text(x + w / 2, yy + 36, p, 11, "normal", "middle", "#555", inside=(x - 3, x + w + 3))
            if n == "ESI":
                fast = x
            if n == "CRC" and t == "CAN-FD":
                path([(fast - 10, yy + 50), (x + w, yy + 50)], K[0], 3)
            x += w
        for n, p, w, k in fs:   # 붉은 테두리는 옆 칸에 가리지 않게 나중에
            if k == "!":
                rect(x0 + 1, yy, w - 2, 44, "none", W_[0], 3, 1.8)
            x0 += w
    text(40, y + 334, "숫자는 시작을 0 으로 센 자리(끼운 비트는 뺌). 노란 줄은 BRS 가 1 일 때 빠른 속도로 바뀌는 구간이다. 데이터의 길이는 “길이” 4비트에서 안다.", 13, fill="#444")
    # 4. 확인
    y = 820
    lane(W, y, 172, "4. 맞게 읽었는지 확인하고, 틀리면 1번으로 돌아간다", F)
    st = [("쉬는 동안 기다림", "1 이 11번", G), ("자리를 세며 읽음", "ID → 길이 → 데이터", F), ("CRC 확인", "맞으면 자리도 맞은 것", F), ("프레임으로 기록", "ID · 데이터 · 여유", F)]
    for i, (t, u, c) in enumerate(st):
        x = 40 + i * 348
        box(x, y + 44, 276, 62, t, u, c)
        if i:
            wire([(x - 70, y + 75), (x - 3, y + 75)], "f")
    for x in (526, 874):
        path([(x, y + 108), (x, y + 136)], COL["w"])
    path([(874, y + 136), (178, y + 136)], COL["w"])
    wire([(178, y + 136), (178, y + 109)], "w")
    text(700, y + 156, "같은 값이 6번 이어지거나 CRC 가 틀리면 오류로 적는다", 13, "bold", "middle", W_[0])
    text(488, y + 38, "ID 를 읽은 순간 규칙 엔진에 알린다", 12.5, "normal", "start", "#444")
    save("fpga-frame.svg")


def broken():
    """ID 0x123 의 데이터 첫 1 이 0 으로 읽혔을 때. (앞쪽 비트 시작, 그 비트 자리, 오류 표시 길이, 0 이 이어진 수)"""
    a = max(k for k, q in enumerate(FR) if q[1] == "ID" and not q[2])
    d0 = next(k for k, q in enumerate(FR) if q[1] == "데이터")
    hit = next(k for k in range(d0, len(FR)) if FR[k][0] == 1 and not FR[k][2])
    run = 1
    while FR[hit - run][0] == 0:
        run += 1
    return a, d0, hit, run, (6 - run) + 6      # 다른 장치는 0 이 6번 이어진 것을 보고 자기 오류 표시 6비트를 더한다


def info():
    W, H = 1400, 700
    begin(W, H, "FPGA 가 알려 주는 여섯 가지")
    text(40, 50, "FPGA 가 알려 주는 여섯 가지", 26, "bold")
    text(1360, 48, "값은 이해를 돕는 예다", 14, "normal", "end", "#555")
    _, d0, hit, _, _ = broken()
    cards = (("지금은 되지만, 곧 오류가 날까?", "여유", "0x456 은 겨우 읽히고 있다", "더 늦어지면 오류. 이 장치 쪽 배선부터 본다", "셋 다 “정상”으로 보인다", W_),
             ("어디서 깨졌나?", "오류 자리", f"데이터의 {hit - d0 + 1}번째 비트", "그 순간의 파형도 함께 본다", "대개 오류 종류만 나온다", W_),
             ("잡음이 들어오나?", "짧은 튐", "35 ns 짜리 튐", "값은 맞게 읽혔지만 잡음이 있다", "보이지 않는다", K),
             ("장치의 속도가 맞나?", "실제 비트 길이", f"{1000 / 2.003:.2f} kbps ({(1 / 1.0015 - 1) * 100:.2f} %)".replace("-", "−"), "이 장치의 클럭이 조금 느리다", "설정한 속도만 안다", F),
             ("전달하는 데 얼마나 걸리나?", "시간 차이", "CAN1 끝 → CAN2 시작 12.340 µs", "게이트웨이가 넘기는 데 걸린 시간", "프레임 시각만, 대개 1 µs 단위", F),
             ("제때 답했나?", "ACK 응답", "0.21 µs 만에 응답", "받은 장치가 있고 답도 빨랐다", "ACK 가 없을 때만 오류로 안다", F))
    for k, (q, name, val, mean, other, c) in enumerate(cards):
        px, py, pw, ph = 24 + k % 3 * 456, 76 + k // 3 * 306, 440, 290
        rect(px, py, pw, ph, "#fff", "#cfcfcf", 10, 1.4)
        dot(px + 30, py + 30, F[0], 14)
        text(px + 30, py + 35.5, str(k + 1), 15, "bold", "middle", "#fff")
        text(px + 54, py + 36, q, 17, "bold")
        text(px + pw - 20, py + 35, name, 13, "bold", "end", F[0])
        x, y, w = px + 24, py + 62, pw - 48
        rect(px + 12, py + 54, pw - 24, 108, "#fafafa", "none", 6)
        if k == 0:
            for i, (d, v, col) in enumerate((("ID 0x123", 300, B[0]), ("ID 0x2A0", 290, B[0]), ("ID 0x456", 80, W_[0]))):
                yy = y + 4 + i * 30
                text(x, yy + 15, d, 13.5, "bold" if v < 100 else "normal", fill=col if v < 100 else "#444")
                rect(x + 80, yy, 240, 20, "#e8e8e8", "none", 4)
                rect(x + 80, yy, v * .8, 20, col, "none", 4)
                text(x + w, yy + 15, f"{v}칸", 13.5, "bold", "end", col)
        elif k == 1:
            dx = w / len(FR)
            for i, (b, fd, _) in enumerate(FR):
                rect(x + i * dx, y + 30, dx + .3, 40, FC[fd])
            wave(x, y + 38, 24, dx, [0 if i == hit else b for i, (b, _, _) in enumerate(FR)], "#222", 1.6)
            rect(x + hit * dx - 3, y + 24, dx + 6, 52, "none", W_[0], 3, 2.6)
            wire([(x + (hit + .5) * dx, y + 2), (x + (hit + .5) * dx, y + 21)], "w", sw=2.2)
            text(x + (hit + .5) * dx + 10, y + 13, "여기", 13.5, "bold", fill=W_[0])
            for fd in ("ID", "데이터", "CRC"):
                ii = [i for i, z in enumerate(FR) if z[1] == fd]
                text(x + (ii[0] + ii[-1] + 1) / 2 * dx, y + 90, fd, 12.5, "normal", "middle", "#555")
        elif k == 2:
            hi, lo, g = y + 24, y + 74, x + 232
            path([(x, hi), (x + 90, hi), (x + 90, lo), (g, lo), (g, hi), (g + 8, hi), (g + 8, lo), (x + 320, lo), (x + 320, hi), (x + w, hi)], D[0], 2.6)
            rect(g - 12, hi - 10, 32, lo - hi + 20, "none", W_[0], 16, 2.2)
            text(g + 28, hi + 6, "35 ns", 14, "bold", fill=W_[0])
            text(x + 160, lo - 12, "0 이어야 하는 구간", 12.5, "normal", "middle", "#555")
        elif k == 3:
            for i, (t, v, L, col) in enumerate((("기준", "2.000 µs", 220, "#999"), ("실제", "2.003 µs", 232, F[0]))):
                yy = y + 10 + i * 40
                text(x, yy + 19, t, 13.5, "bold", fill=col if i else "#555")
                rect(x + 50, yy, L, 28, col, "none", 4, 1, ' opacity="0.75"')
                text(x + w, yy + 19, v, 14, "bold", "end", col if i else "#555")
            path([(x + 270, y + 2), (x + 270, y + 86)], "#444", 1.4, ' stroke-dasharray="4 4"')
            text(x + w, y + 92, "차이는 크게 그렸다", 11.5, "normal", "end", "#888")
        elif k == 4:
            for i, (t, a, b) in enumerate((("CAN1", 56, 196), ("CAN2", 262, 392))):
                yy = y + 6 + i * 44
                text(x, yy + 20, t, 13.5, "bold", fill=B[0])
                path([(x + 50, yy + 15), (x + w, yy + 15)], "#bbb", 1.4)
                rect(x + a, yy, b - a, 30, B[1], B[0], 4, 1.8)
                text(x + (a + b) / 2, yy + 20, "프레임", 13, "normal", "middle", "#444")
            for z in (196, 262):
                path([(x + z, y), (x + z, y + 90)], F[0], 1.2, ' stroke-dasharray="4 4"')
            wire([(x + 198, y + 43), (x + 260, y + 43)], "f", both=True)
        else:
            a, b, e = x + 130, x + 290, x + 130 + 160 * .21 / 2
            rect(a, y + 16, b - a, 66, FC["ACK"], "none")
            text((a + b) / 2 + 14, y + 10, "ACK 자리 (2 µs)", 12.5, "bold", "middle", "#555")
            path([(x, y + 28), (e, y + 28), (e, y + 70), (b + 10, y + 70), (b + 10, y + 28), (x + w, y + 28)], D[0], 2.6)
            path([(a, y + 12), (a, y + 88)], "#444", 1.3, ' stroke-dasharray="4 4"')
            text(a - 10, y + 62, "0.21 µs", 13.5, "bold", "end", F[0])
            path([(a - 8, y + 80), (a, y + 80)], F[0], 2), path([(e, y + 80), (e + 8, y + 80)], F[0], 2)
        text(px + 20, py + 192, val, 19, "bold", fill=c[0], inside=(px, px + pw))
        text(px + 20, py + 217, mean, 14, fill="#333", inside=(px, px + pw))
        rect(px + 12, py + 236, pw - 24, 40, "#f3f3f3", "none", 6)
        text(px + 24, py + 261, "일반 분석기", 13, "bold", fill="#777")
        text(px + 104, py + 261, other, 13.5, fill="#555", inside=(px, px + pw - 12))
    save("fpga-info.svg")


def inject():
    W, H = 1400, 760
    begin(W, H, "FPGA 가 원하는 비트에 끼어드는 방법")
    text(40, 50, "원하는 비트에 끼어든다", 26, "bold")
    text(1360, 48, "예: 다른 장치가 보내는 ID 0x123 의 데이터를 일부러 깨뜨린다", 14, "normal", "end", "#555")
    a, d0, hit, run, total = broken()
    s = a - 1
    pre = FR[s:hit]
    own = 6
    assert 6 <= total <= 12
    seq_bus = [q[0] for q in pre] + [0] + [0] * total + [1] * 8
    seq_dev = [q[0] for q in pre] + [1] + [0] * own + [1] * (total - own + 8)
    X0 = 190
    dx = (1360 - X0) / len(seq_bus)
    xh = X0 + len(pre) * dx
    rows = [("보내는 장치", "장치 A 의 송신", 150), ("FPGA 의 TXD", "평소에는 1", 270), ("버스 (RXD)", "0 이 이긴다", 390), ("TRIG OUT 1", "오실로스코프로", 510)]
    rect(xh, 100, dx, 470, "#fde3e3")
    rect(xh + dx, 100, total * dx, 470, "#fff3e2")
    lab = [(X0, X0 + 2 * dx, "ID 끝"), (X0 + 2 * dx, X0 + (d0 - s) * dx, "종류 · 길이"), (xh, xh + dx, "끼운 비트"), (xh + dx, xh + (1 + total) * dx, f"오류 표시 (0 이 {total}번)"), (xh + (1 + total) * dx, 1360, "오류 구분 (1 이 8번)")]
    for x1, x2, t in lab:
        text((x1 + x2) / 2, 92, t, 12.5, "bold", "middle", W_[0] if t == "끼운 비트" else "#444")
    for t, u, y in rows:
        text(40, y + 18, t, 14, "bold")
        text(40, y + 37, u, 12.5, fill="#555")
    for k in range(len(seq_bus) + 1):
        path([(X0 + k * dx, 106), (X0 + k * dx, 570)], "#e6e6e6", 1)
    wave(X0, 150, 44, dx, seq_dev, D[0], 2.8)
    wave(X0, 270, 44, dx, [1] * len(pre) + [0] + [1] * (total + 8), F[0], 2.8)
    wave(X0, 390, 44, dx, seq_bus, "#222", 2.8)
    for k, b in enumerate(seq_bus):
        text(X0 + (k + .5) * dx, 456, str(b), 13, "bold", "middle", W_[0] if k == len(pre) else "#666")
    for k, b in enumerate(seq_dev[:len(pre) + 1]):
        text(X0 + (k + .5) * dx, 216, str(b), 13, "bold", "middle", D[0])
    xm = X0 + (a - s + .8) * dx
    path([(X0 - dx * .8, 554), (xm, 554), (xm, 510), (xm + 2 * dx, 510), (xm + 2 * dx, 554), (1360, 554)], K[0], 2.8)
    path([(xm, 106), (xm, 508)], F[0], 1.6, ' stroke-dasharray="5 4"')
    dot(xm, 434, F[0], 6)
    y = 590
    notes = [(F, "① ID 가 0x123 임을 안다", "ID 마지막 비트를 읽는 순간. 규칙이 맞았으므로 TRIG OUT 을 낸다"), (W_, "② 1 이어야 할 비트에 0 을 낸다", "보내는 장치는 1 을 냈는데 버스가 0 인 것을 본다(비트 오류)"), (K, "③ 버스의 모두가 오류로 처리한다", "보내는 장치가 오류 표시를 내고, 잠시 뒤 처음부터 다시 보낸다")]
    for i, (c, t, u) in enumerate(notes):
        rect(40 + i * 446, y, 428, 78, c[1], c[0], 8, 1.6)
        text(56 + i * 446, y + 30, t, 15, "bold", fill=c[0])
        text(56 + i * 446, y + 56, u, 12.5, fill="#444", inside=(40 + i * 446, 468 + i * 446))
    text(xm + 6, 128, "①", 16, "bold", fill=F[0])
    text(xh + dx / 2, 128, "②", 16, "bold", "middle", W_[0])
    text(xh + (1 + total / 2) * dx, 128, "③", 16, "bold", "middle", K[0])
    text(40, 702, "이렇게 오류를 만들어 보면 상대 장치가 오류를 제대로 처리하는지, 몇 번 만에 다시 보내는지 확인할 수 있다.", 13.5, fill="#444")
    text(40, 726, "실제로 운행 중인 차량이나 장비의 버스에서는 쓰지 않는다. 시험대에서만 쓴다.", 13.5, "bold", fill=W_[0])
    save("fpga-inject.svg")


def link():
    W, H = 1400, 836
    begin(W, H, "FPGA 의 기록을 MCU 가 가져오는 방법과 속도")
    text(40, 50, "FPGA 의 기록을 MCU 가 가져온다", 26, "bold")
    legend(790, 45, (("f", "FPGA 회로"), ("d", "디지털"), ("m", "MCU 펌웨어"), ("g", "제어")))
    # 순서
    y = 76
    lane(W, y, 162, "1. 순서 — FPGA 가 알리면 MCU 가 DMA 로 한꺼번에 읽는다", F)
    st = [(40, 210, "① 묶음 준비", ("기록을 4 KB 씩 모은다", "덜 찼어도 1 ms 마다"), F), (330, 170, "② IRQ", ("“가져갈 것이 있다”", hp("LINK_IRQ") + " ← " + ep("LINK_IRQ")), G), (580, 230, "③ SPI 4선 읽기", ("MCU 가 클럭을 낸다", "SPI2 + DMA, CPU 는 쉰다"), D), (890, 190, "④ 버퍼 두 개", ("하나를 채우는 동안", "다른 하나를 보낸다"), M), (1160, 200, "⑤ USB High-Speed", ("PC 로",), D)]
    for i, (x, w, t, u, c) in enumerate(st):
        box(x, y + 48, w, 92, t, u, c)
        if i:
            wire([(st[i - 1][0] + st[i - 1][1] + 2, y + 94), (x - 3, y + 94)], "g" if i < 3 else "d")
    # 파형
    y = 254
    lane(W, y, 292, "2. 선에서 일어나는 일 — 클럭 두 번에 1바이트", D)
    X0, dx, n = 170, 44, 17
    top = y + 52
    for t, yy in (("CS", top), ("SCLK", top + 50), ("D0 ~ D3", top + 104)):
        text(40, yy + 20, t, 14, "bold")
    path([(X0 - 30, top), (X0, top), (X0, top + 26), (X0 + n * dx, top + 26), (X0 + n * dx, top), (X0 + n * dx + 30, top)], "#444", 2.2)
    p = [(X0 - 30, top + 76)]
    for i in range(n):
        x = X0 + i * dx
        p += [(x + dx / 2, top + 76), (x + dx / 2, top + 50), (x + dx, top + 50), (x + dx, top + 76)]
    path(p + [(X0 + n * dx + 30, top + 76)], K[0], 2)
    cells = [("명령", 2, "#e3ebfb"), ("위치 · 길이", 4, "#e3ebfb"), ("준비", 3, "#eeeeee")] + [(c, 1, "#d3efe9") for c in "B1000AE6"]
    i = 0
    for t, w, c in cells:
        rect(X0 + i * dx, top + 98, w * dx, 32, c, "#fff", 0, 1.5)
        text(X0 + (i + w / 2) * dx, top + 119, t, 13, "bold", "middle", "#333")
        i += w
    assert i == n
    for a, b, t, c in ((0, 6, "MCU → FPGA", D[0]), (9, 17, "FPGA → MCU  (B1 00 0A E6)", F[0])):
        path([(X0 + a * dx + 4, top + 146), (X0 + b * dx - 4, top + 146)], c, 1.8, f' marker-end="url(#{"d" if c == D[0] else "f"})"')
        text(X0 + (a + b) / 2 * dx, top + 166, t, 13, "bold", "middle", c)
    text(40, top + 200, "준비 시간은 FPGA 가 SDRAM 에서 첫 데이터를 꺼내는 시간이다. 그 뒤로는 4 KB 가 끊기지 않고 이어진다.", 13.5, fill="#444")
    text(40, top + 224, "규칙과 설정은 같은 선으로 반대 방향(MCU → FPGA)에 쓴다.", 13.5, fill="#444")
    co, fly, su = 6.1, .4, 10.0
    need = co + fly + su
    rect(990, y + 40, 370, 236, "#fffaf0", "#e0bd6a", 8, 1.4)
    text(1010, y + 68, "왜 80 MHz 로 읽지 못하나", 15, "bold")
    for i, (a, b) in enumerate((("FPGA 가 데이터를 내는 시간", f"{co} ns"), ("기판의 선(왕복)", f"약 {fly} ns"), ("MCU 가 미리 받아야 하는 시간", f"{su:.0f} ns"))):
        text(1010, y + 98 + i * 24, a, 13.5, fill="#444")
        text(1340, y + 98 + i * 24, b, 13.5, "bold", "end")
    path([(1010, y + 156), (1340, y + 156)], "#cda84e", 1.2)
    text(1010, y + 177, "클럭 한 주기는 이보다 길어야 한다", 13.5, "bold")
    text(1340, y + 177, f"{need:.1f} ns", 13.5, "bold", "end", W_[0])
    text(1010, y + 208, f"계산 한계 약 {1000 / need:.0f} MHz → {1000 / need / 2:.0f} MB/s", 14, "bold", fill="#8a5a00")
    text(1010, y + 232, "설계 목표 50 MHz → 25 MB/s", 14, "bold", fill=F[0])
    text(1010, y + 256, "MCU 의 SPI 자체 한계는 80 MHz(40 MB/s)", 13, fill="#666")
    # 견주기
    y = 562
    lane(W, y, 258, "3. 충분한가 — 만들어지는 양과 보낼 수 있는 양", M)
    bx, k = 420, 13.2
    rows = [("500 kbps", 4, "f"), ("2 Mbps", 16, "f"), ("5 Mbps", 40, "w"), ("8 Mbps", 64, "w")]
    text(40, y + 58, "에지를 모두 적을 때", 13.5, "bold"), text(40, y + 78, "두 채널, 가장 나쁠 때", 12.5, fill="#555")
    for i, (t, v, c) in enumerate(rows):
        yy = y + 44 + i * 36
        text(bx - 14, yy + 17, t, 13.5, "bold", "end")
        rect(bx, yy, v * k, 24, COL[c], "none", 3, 1, ' opacity="0.8"')
        text(bx + v * k + 10, yy + 17, f"{v} MB/s", 13.5, "bold", fill=COL[c])
    x = bx + 25 * k
    path([(x, y + 34), (x, y + 192)], "#222", 2, ' stroke-dasharray="6 4"')
    text(x, y + 28, "링크 25 MB/s", 13.5, "bold", "middle")
    text(40, y + 214, "2 Mbps 까지는 가장 나쁠 때도 모두 실시간으로 보낸다. 그보다 빠르면 SDRAM 에 모아 두고 해석한 프레임과 필요한 구간만 보낸다.", 13.5, fill="#444")
    text(40, y + 238, "가장 나쁠 때란 모든 비트가 0 과 1 로 번갈아 바뀌며 쉬지 않고 이어지는 것이다. 실제 버스에서는 훨씬 적다.", 13.5, fill="#444")
    save("fpga-link.svg")


def studio():
    """앱의 색은 baram-can-studio 의 theme.rs DARK 와 같다."""
    import math
    W, H = 1400, 1142
    P = dict(bg="#1e1e1e", panel="#181818", stripe="#242425", fg="#cccccc", dim="#808080", head="#e0e0e0", hbg="#2c2c2e", line="#343434", border="#505052", sel="#264f78", ok="#50c88c", info="#64b4e6", warn="#dcbe64", err="#f06e6e")
    begin(W, H, "FPGA 분석이 들어간 baram-can-studio 예상 화면")
    text(40, 50, "스튜디오에서는 이렇게 달라진다", 26, "bold")
    rect(1096, 27, 264, 32, "#fdf6ec", "#d9a441", 6, 1.4)
    text(1228, 48, "예상 그림. 아직 없는 화면이다", 13.5, "bold", "middle", "#8a5a00")
    T = lambda x, y, s, c="fg", size=13, bold=False, a="start": text(x, y, s, size, "bold" if bold else "normal", a, P[c], mono=True)

    def sec(x, y, w, t):
        rect(x, y, w, 26, P["hbg"])
        rect(x, y, 4, 26, P["info"])
        T(x + 14, y + 18, t, "head")

    def num(x, y, n):
        add(f'<circle cx="{x}" cy="{y}" r="12" fill="{F[0]}" stroke="#fff" stroke-width="1.6"/>')
        text(x, y + 5, str(n), 14, "bold", "middle", "#fff")

    a, d0, hit, run, total = broken()
    BIT = 2000
    sof = 345611840                                      # 오류가 난 프레임의 시작(ns, 12초 뒤)
    det = sof + (hit + 6 - run) * BIT + 1600              # 0 이 6번째 이어진 비트를 읽은 순간
    again = sof + (hit + 1 + total + 8 + 3) * BIT           # 오류 구분 8비트, 쉬는 3비트 뒤 다시 보낸다
    rows = [(345102330, "100", "STD", "8", "B1 00 0A E6 56 78 9A 13", 385), (345390115, "2A0", "STD", "4", "10 27 00 2D", 310), (det, None, "ERR", "", "", 0), (again, "123", "STD", "1", "55", 380), (again + 152405, "100", "STD", "8", "B2 00 0A E8 56 78 9A 16", 385)]
    # 위: 컨트롤러만 있을 때
    text(40, 92, "CAN 컨트롤러만 있을 때 — 오류가 났다는 것까지 안다", 16, "bold", fill="#555")
    y = 104
    rect(40, y, 1320, 202, P["bg"], P["border"], 0, 1)
    sec(52, y + 10, 1296, "TRACE")
    cx = (66, 220, 300, 372, 452, 520)
    for x, t in zip(cx, ("Time", "Ch", "ID", "Type", "Len", "Data")):
        T(x, y + 56, t, "head")
    for i, (t, cid, ty, ln, da, mg) in enumerate(rows):
        yy = y + 66 + i * 26
        if i % 2 == 0:
            rect(52, yy, 1296, 26, P["stripe"])
        c = "fg" if cid else "err"
        for x, v in zip(cx, (f"12.{t // 1000:06d}", "CAN1", cid or "", ty, ln, da if cid else "stuff error")):
            if v:
                T(x, yy + 18, v, c)
    # 아래: FPGA
    text(40, 344, "FPGA 분석이 들어가면 — 어디서, 왜 났는지까지 안다", 16, "bold", fill=F[0])
    y0 = 356
    rect(40, y0, 1320, 590, P["bg"], P["border"], 0, 1)
    LW = 900
    sec(52, y0 + 10, LW, "TRACE")
    cx = (66, 220, 290, 350, 410, 460, 740)
    for x, t in zip(cx, ("Time", "Ch", "ID", "Type", "Len", "Data", "Margin")):
        T(x, y0 + 56, t, "head")
    for i, (t, cid, ty, ln, da, mg) in enumerate(rows):
        yy = y0 + 66 + i * 26
        if not cid:
            rect(52, yy, LW, 26, P["sel"])
        elif i % 2 == 0:
            rect(52, yy, LW, 26, P["stripe"])
        q = f"{t:09d}"
        c = "fg" if cid else "err"
        for x, v in zip(cx, (f"12.{q[:3]} {q[3:6]} {q[6:]}", "CAN1", cid or "123", ty, ln, da if cid else "stuff · DATA0 bit6 · glitch")):
            if v:
                T(x, yy + 18, v, c)
        k = "err" if mg == 0 else "warn" if mg < 350 else "ok"
        rect(740, yy + 8, 110, 10, "#141414", P["border"], 0, 1)
        if mg:
            rect(741, yy + 9, 108 * mg / 400, 8, P[k])
        T(940, yy + 18, f"{mg} ns", k, a="end")
    # 파형
    wy = y0 + 214
    sec(52, wy, LW, "WAVE — CAN1 · 123")
    s0 = d0 - 5
    n = 14
    seq = [q[0] for q in FR[s0:hit]] + [1] + [0] * total
    seq = seq[:n]
    X0 = 150
    dx = (LW + 40 - X0) / n
    fx = lambda ns: X0 + (ns / BIT) * dx                    # 창 왼쪽 끝부터의 시간
    gh = (hit - s0) * BIT
    g1, g2, ext = gh + 1450, gh + 1750, gh + 550
    fy = wy + 40
    for i1, i2, t, c in ((0, d0 - s0, "DLC 1", "#5d5230"), (d0 - s0, hit - s0 + 1, "DATA", "#2c5a40"), (hit - s0 + 1, n, "ERROR FLAG", "#6b3535")):
        rect(X0 + i1 * dx + 1, fy, (i2 - i1) * dx - 2, 24, c)
        T(X0 + (i1 + i2) / 2 * dx, fy + 17, t, "head", 12.5, a="middle")
    ry, h = fy + 62, 46
    T(66, ry + 28, "RXD", "info", bold=True)
    for i in range(n + 1):
        path([(X0 + i * dx, fy + 30), (X0 + i * dx, ry + 172)], P["line"], 1)
    rect(fx(g1) - 5, fy + 30, fx(g2) - fx(g1) + 10, ry + 70 - fy - 30, "#5a2a2a")
    p, v = [], seq[0]
    p.append((X0, ry if v else ry + h))
    for i, b in enumerate(seq):
        x = X0 + i * dx
        if b != v:
            p += [(x, ry if v else ry + h), (x, ry if b else ry + h)]
            v = b
        if i == hit - s0:
            p += [(fx(g1), ry), (fx(g1), ry + h), (fx(g2), ry + h), (fx(g2), ry)]
    p.append((X0 + n * dx, ry if v else ry + h))
    path(p, P["info"], 2.4, ' stroke-linejoin="round"')
    for i, b in enumerate(seq):
        x = X0 + (i + .8) * dx
        bad = i == hit - s0
        dot(x, ry + h if bad or not b else ry, P["err"] if bad else P["ok"], 4)
        T(x, ry + 70, "0" if bad else str(b), "err" if bad else "dim", a="middle")
    T(66, ry + 70, "sample", "dim", 12)
    T(66, ry + 122, "IN1", "warn", bold=True)
    ey = ry + 96
    path([(X0, ey + 36), (fx(ext), ey + 36), (fx(ext), ey), (X0 + n * dx, ey)], P["warn"], 2.4)
    for x in (fx(ext), fx(g1)):
        path([(x, ey + 40), (x, ey + 66)], P["head"], 1.2)
    path([(fx(ext), ey + 58), (fx(g1), ey + 58)], P["head"], 1.4)
    T(fx(g1) + 12, ey + 63, f"IN1 ↑ → glitch  {(g1 - ext) / 1000:.2f} µs", "head")
    T(fx(g2) + 14, ry + 24, f"glitch {g2 - g1} ns", "err", bold=True)
    T(66, ey + 98, "bit6 = 1, but RXD dropped to 0 across the sample point. All nodes read 0.", "dim", 12.5)
    T(66, ey + 118, f"error flag {total} bits, retransmit after {(again - sof) / 1000:.1f} µs", "dim", 12.5)
    # 오른쪽: 에지 위치
    RX, RW = 966, 382
    sec(RX, y0 + 10, RW, "EDGE TIMING")
    ids = [("100", 0, 11, "500.01 kbps", "+20 ppm", "ok"), ("123", 6, 12, "499.98 kbps", "−40 ppm", "ok"), ("2A0", -85, 17, "501.95 kbps", "+0.39 %", "warn")]
    mid = RX + 214
    for i, (cid, c, sg, rate, pct, k) in enumerate(ids):
        yy = y0 + 54 + i * 74
        T(RX + 14, yy + 14, "ID " + cid, "head", bold=True)
        T(RX + RW - 12, yy + 14, rate + "  " + pct, k, 12.5, a="end")
        path([(RX + 60, yy + 58), (RX + RW - 14, yy + 58)], P["border"], 1)
        path([(mid, yy + 22), (mid, yy + 62)], P["dim"], 1, ' stroke-dasharray="3 3"')
        for j in range(-37, 38):
            hh = 34 * math.exp(-((j * 4 - c) / sg) ** 2 / 2)
            if hh > .6:
                rect(mid + j * 4 - 1.5, yy + 58 - hh, 3, hh, P[k])
    T(RX + 60, y0 + 288, "−150 ns", "dim", 12), T(mid, y0 + 288, "0", "dim", 12, a="middle"), T(RX + RW - 14, y0 + 288, "+150 ns", "dim", 12, a="end")
    # 규칙
    qy = y0 + 312
    sec(RX, qy, RW, "RULES")
    rules = [(True, "any error", "TRIG OUT 1 · save ±5 ms", "ok"), (True, "ID 123 and DATA0 = 55", "TRIG OUT 2", "ok"), (True, "IN1 ↑", "mark in trace", "ok"), (False, "ID 123, DATA0 bit6", "drive 0  (TEST only)", "err")]
    for i, (on, c, act, k) in enumerate(rules):
        yy = qy + 40 + i * 54
        rect(RX + 14, yy, 16, 16, "#141414", P["border"], 0, 1.2)
        if on:
            path([(RX + 17, yy + 8), (RX + 21, yy + 12), (RX + 27, yy + 4)], P["head"], 1.8)
        T(RX + 42, yy + 13, "IF   " + c, "fg" if on else "dim")
        T(RX + 42, yy + 33, "THEN " + act, k if on else "dim")
    rect(40, y0 + 556, 1320, 34, P["panel"], P["border"], 0, 1)
    dot(58, y0 + 573, P["ok"], 4)
    T(70, y0 + 578, "CAN1 OPEN 500k", "fg"), T(230, y0 + 578, "FPGA 5 ns", "ok"), T(340, y0 + 578, "BUFFER 32 MB", "fg"), T(480, y0 + 578, "ERR 1", "err")
    # 번호
    num(118, y0 + 51, 1), num(808, y0 + 51, 2), num(700, y0 + 131, 3), num(LW + 36, wy + 13, 4), num(RX + RW - 16, y0 + 23, 5), num(RX + RW - 16, qy + 13, 6)
    notes = [("시각이 5 ns 단위", "CAN1 · CAN2 · 외부 신호가 같은 시계를 쓴다"), ("여유(Margin) 열", "오류가 나기 전에 위험한 ID 를 찾는다. 2A0 이 그렇다"), ("오류의 자리와 이유", "“데이터 첫 바이트의 비트 6 에서 짧은 튐”까지 나온다"),
             ("오류 줄을 누르면 그 순간의 파형", "튐이 읽는 자리와 겹쳤고, 0.9 µs 앞에서 IN1 이 켜졌다"), ("ID 마다 에지 위치와 비트 속도", "2A0 을 보내는 장치의 시계가 0.39 % 빠르다"), ("조건과 동작", "오실로스코프 트리거, 앞뒤 파형 저장, 시험용 끼어들기")]
    for i, (t, u) in enumerate(notes):
        x, yy = 52 + (i % 3) * 444, 980 + (i // 3) * 74
        num(x, yy, i + 1)
        text(x + 22, yy + 5, t, 15, "bold", fill=F[0])
        text(x + 22, yy + 28, u, 12.5, fill="#444", inside=(x + 10, x + 436))
    text(40, 1118, "숫자는 예시다. 오류가 난 비트, 오류 표시 길이, 다시 보내는 시각은 500 kbps · ID 0x123 · 데이터 0x55 로 계산했다.", 13, fill="#666")
    save("studio-fpga.svg")


if __name__ == "__main__":
    for f in (board, function, tap, measure, position, decode, info, inject, link, studio):
        f()
