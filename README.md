# 매거진 커버 이미지 생성 프로젝트

65명의 사진을 **TIME Person of the Year** 또는 **LIFE 잡지** (Walter Mitty Final Issue 스타일) 커버로 자동 변환하는 프로젝트입니다.

## 📁 프로젝트 구조

```
image_2025/
├── time/                    # TIME Person of the Year
│   ├── input_images/       # TIME용 인물 사진
│   ├── reference_images/    # TIME 템플릿 이미지
│   ├── output_images/       # TIME 결과물
│   ├── make_covers_time.py # TIME 전용 스크립트
│   └── run.sh              # TIME 실행 스크립트
│
├── life/                    # LIFE 잡지 (Walter Mitty 스타일)
│   ├── input_images/       # LIFE용 인물 사진
│   ├── reference_images/    # LIFE 템플릿 이미지 (Walter Mitty)
│   ├── output_images/       # LIFE 결과물
│   ├── make_covers_life.py # LIFE 전용 스크립트
│   └── run.sh              # LIFE 실행 스크립트
│
├── shared/                  # 공통 코드
│   └── utils.py            # 공통 함수
│
├── requirements.txt
└── README.md
```

## 🚀 빠른 시작

### 1단계: 설치

```bash
pip install -r requirements.txt
```

### 2단계: API 키 설정

`.env` 파일에 OpenAI API 키 설정:

```
OPENAI_API_KEY=your_api_key_here
```

### 3단계: 이미지 준비

#### TIME 커버 생성
```bash
# time/input_images/ 폴더에 인물 사진 넣기
# time/reference_images/ 폴더에 TIME 템플릿 이미지 넣기 (선택사항)
```

#### LIFE 커버 생성
```bash
# life/input_images/ 폴더에 인물 사진 넣기
# life/reference_images/ 폴더에 Walter Mitty LIFE 템플릿 이미지 넣기 (권장)
```

### 4단계: 실행

#### TIME 커버 생성
```bash
cd time
./run.sh
# 또는
python make_covers_time.py
```

#### LIFE 커버 생성
```bash
cd life
./run.sh
# 또는
python make_covers_life.py
```

## ✨ 주요 기능

- **TIME 커버**
  - TIME Person of the Year 스타일
  - 레퍼런스 이미지 자동 인식 및 활용
  - 원본 인물 사진 반영

- **LIFE 커버**
  - Walter Mitty Final Issue 스타일
  - 빈티지 필름 사진 느낌
  - 사람의 활동/포즈 자동 분석
  - 레퍼런스 이미지 최대한 참고

## 📝 레퍼런스 이미지

레퍼런스 이미지를 사용하면 더 정확한 결과를 얻을 수 있습니다:

- **TIME**: `time/reference_images/`에 TIME Person of the Year 템플릿 이미지
- **LIFE**: `life/reference_images/`에 Walter Mitty LIFE 템플릿 이미지

파일명은 자동으로 인식됩니다 (예: `reference.png`, `template.jpg` 등).

## 💡 사용 팁

1. **레퍼런스 이미지 사용**: 더 정확한 레이아웃과 스타일을 위해 레퍼런스 이미지를 추가하세요.
2. **이미지 품질**: 원본 사진이 선명할수록 더 좋은 결과를 얻을 수 있습니다.
3. **배치 처리**: 각 폴더에 여러 이미지를 넣으면 자동으로 모두 처리됩니다.
