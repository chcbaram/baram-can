#!/bin/sh
# 45 mm 확정판: 배치 검사 -> 넷 생성 -> 배선 -> 간격 검사 -> 그림 -> 핀 표
# 필요: g++, python3, numpy, scipy, cairocffi, openpyxl
set -e; cd "$(dirname "$0")"; export BD=D HR=0 FLIP=0
g++ -O3 -march=native -std=c++20 router.cpp -o r
python3 place.py; python3 net.py 0 90; ./r 12 300; python3 chk.py; python3 pic.py
cp net.json h_0_90.json; python3 sheet.py 0_90
{ cat head.html; cat place.json; cat tail.html; } > board-3d.html
