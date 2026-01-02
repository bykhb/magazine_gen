#!/bin/bash

# TIME 커버 생성 실행 스크립트

# 현재 디렉토리로 이동
cd "$(dirname "$0")"

# venv 활성화 (상위 디렉토리)
if [ -d "../venv" ]; then
    source ../venv/bin/activate
fi

# 스크립트 실행
python make_covers_time.py

