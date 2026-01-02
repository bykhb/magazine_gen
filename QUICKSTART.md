# 빠른 시작 가이드

## 첫 실행 (venv 설정 포함)

```bash
./setup_and_run.sh
```

또는

```bash
bash setup_and_run.sh
```

이 스크립트는:
1. venv 가상환경 생성 (없는 경우)
2. 패키지 설치
3. 커버 생성 실행

## 이후 실행 (venv가 이미 있는 경우)

```bash
./run.sh
```

또는

```bash
bash run.sh
```

## 스타일 선택

```bash
# TIME Person of the Year 스타일 (기본)
./run.sh time

# 또는
./run.sh

# LIFE 잡지 스타일
./run.sh life
```

## 수동 실행 (선택사항)

```bash
# venv 활성화
source venv/bin/activate

# 실행
python make_covers.py

# 또는 특정 스타일
python make_covers.py life

# venv 비활성화 (선택사항)
deactivate
```

