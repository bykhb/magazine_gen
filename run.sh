#!/bin/bash

# 간단한 실행 스크립트 (venv가 이미 설정된 경우)

# venv 활성화
source venv/bin/activate

# 스타일 인자 전달 (없으면 time이 기본값)
STYLE=${1:-time}
python make_covers.py "$STYLE"

