# 상세 사용 가이드

## OpenAI API 기반 이미지 생성

이 프로젝트는 OpenAI의 DALL-E API를 사용하여 고품질의 매거진 커버를 생성합니다.

## 설치 및 설정

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

필요한 패키지:
- `openai`: OpenAI API 클라이언트
- `python-dotenv`: 환경변수 관리
- `requests`: 이미지 다운로드

### 2. OpenAI API 키 발급

1. https://platform.openai.com/ 접속
2. 계정 생성 또는 로그인
3. API Keys 메뉴에서 새 키 생성
4. 키를 복사하여 저장

### 3. API 키 설정

#### 방법 1: .env 파일 사용 (권장)

```bash
# .env.example을 복사
cp .env.example .env

# .env 파일 편집
nano .env  # 또는 원하는 에디터 사용
```

`.env` 파일 내용:
```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

#### 방법 2: 환경변수로 직접 설정

```bash
export OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

#### 방법 3: 스크립트에서 직접 설정 (비권장)

`make_covers.py`를 수정하여 직접 키를 입력할 수 있지만, 보안상 권장하지 않습니다.

## 사용 방법

### 기본 사용법

```bash
# TIME Person of the Year 스타일 (기본)
python make_covers.py

# LIFE 잡지 스타일
python make_covers.py life
```

### 입력 이미지 준비

1. `input_images/` 폴더 생성 (이미 존재)
2. 인물 사진들을 폴더에 복사
3. 지원 형식: `.jpg`, `.jpeg`, `.png`, `.webp`
4. 파일명 예시:
   - `daehwan_kim.jpg`
   - `alice_smith.png`
   - `홍길동.jpg`

### 출력 결과

- 모든 커버 이미지는 `output_images/` 폴더에 저장됩니다.
- 파일명 형식: `원본파일명_cover.png`
- 예: `daehwan_kim.jpg` → `daehwan_kim_cover.png`

## 스타일 커스터마이징

### TIME 스타일 수정

`make_covers.py`의 `make_cover_prompt()` 함수에서:

```python
# 연도 변경
base += "- Near the bottom, add the year '2024' in a small black box..."

# 컬러 버전 (흑백 제거)
# "Convert the overall image to black and white." 문장 삭제

# 배경 변경
base += "- Use a bright, modern office background instead of dark."
```

### LIFE 스타일 수정

```python
# 타이틀 변경
base += "- At the top center, add 'SPECIAL EDITION' in red text..."

# 사진작가 이름 변경
base += "- Near the bottom, add 'Photo Essay by YOUR NAME'..."
```

## 고급 기능

### 이름 매핑 파일 사용

여러 이미지에 특정 이름을 지정하려면:

```python
# make_covers.py에 추가
NAME_MAPPING = {
    "photo1.jpg": "홍길동",
    "photo2.jpg": "김철수",
    # ...
}

def get_display_name(filename):
    return NAME_MAPPING.get(filename, guess_display_name_from_filename(filename))
```

### 배치 크기 제한

API 사용량을 제한하려면:

```python
# make_covers.py의 main() 함수 수정
MAX_IMAGES = 10  # 최대 처리 개수
image_paths = image_paths[:MAX_IMAGES]
```

### 재시도 로직 추가

네트워크 오류 시 자동 재시도:

```python
import time

def generate_cover_with_retry(input_path, max_retries=3):
    for attempt in range(max_retries):
        try:
            return generate_cover_for_image(input_path)
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 지수 백오프
                print(f"재시도 중... ({attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                raise
```

## 문제 해결

### API 키 오류

```
Error: Incorrect API key provided
```

해결:
1. `.env` 파일에 올바른 키가 있는지 확인
2. 환경변수 확인: `echo $OPENAI_API_KEY`
3. API 키가 활성화되어 있는지 확인

### 이미지를 찾을 수 없음

```
[WARN] No images found in folder: input_images
```

해결:
1. `input_images/` 폴더에 이미지가 있는지 확인
2. 파일 확장자가 `.jpg`, `.jpeg`, `.png`, `.webp`인지 확인
3. 파일명이 `original_`로 시작하지 않는지 확인

### API 사용량 초과

```
Error: You exceeded your current quota
```

해결:
1. OpenAI 대시보드에서 사용량 확인
2. 결제 정보 확인
3. 사용량 제한 확인

### 이미지 생성 실패

```
[ERROR] Failed for image.jpg: ...
```

해결:
1. 원본 이미지가 손상되지 않았는지 확인
2. 이미지 크기가 너무 크지 않은지 확인 (권장: 1024x1024 이하)
3. 네트워크 연결 확인
4. API 상태 확인: https://status.openai.com/

## 비용 예상

OpenAI DALL-E 2 가격 (2024 기준):
- 1024x1024: $0.020 per image
- 1024x1536: $0.024 per image

65개 이미지 처리 시:
- 약 $1.56 (1024x1536 기준)

실제 비용은 OpenAI 가격 정책을 확인하세요.

## 최적화 팁

1. **이미지 품질**: 원본이 선명할수록 좋은 결과
2. **파일 크기**: 너무 큰 이미지는 리사이즈 후 사용
3. **배치 처리**: 한 번에 처리하여 시간 절약
4. **에러 처리**: 실패한 이미지만 재처리

## 다음 단계

- [ ] 다른 스타일 추가 (Forbes, Vogue 등)
- [ ] 한글 이름 지원 개선
- [ ] 자동 얼굴 인식 및 크롭
- [ ] 웹 인터페이스 추가
