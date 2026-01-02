#!/bin/bash

# venv 설정 및 실행 스크립트

echo "=========================================="
echo "매거진 커버 생성기 - 환경 설정 및 실행"
echo "=========================================="
echo ""

# 1. venv가 없으면 생성
if [ ! -d "venv" ]; then
    echo "[1/4] 가상환경 생성 중..."
    python3 -m venv venv
    echo "✓ 가상환경 생성 완료"
else
    echo "[1/4] 가상환경이 이미 존재합니다."
fi

# 2. venv 활성화
echo ""
echo "[2/4] 가상환경 활성화 중..."
source venv/bin/activate

# 3. 패키지 설치
echo ""
echo "[3/4] 패키지 설치 중..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ 패키지 설치 완료"

# 4. 스크립트 실행
echo ""
echo "[4/4] 커버 생성 시작..."
echo ""

# 스타일 인자 전달 (없으면 time이 기본값)
STYLE=${1:-time}
python make_covers.py "$STYLE"

echo ""
echo "=========================================="
echo "완료!"
echo "=========================================="

