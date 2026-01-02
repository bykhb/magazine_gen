# 환경 설정 가이드

## OpenAI API 키 발급 및 설정

### 1. OpenAI 계정 생성

1. https://platform.openai.com/ 접속
2. 계정 생성 또는 로그인
3. 결제 정보 등록 (API 사용을 위해 필요)

### 2. API 키 발급

1. 로그인 후 왼쪽 메뉴에서 **API Keys** 클릭
2. **Create new secret key** 버튼 클릭
3. 키 이름 입력 (선택사항)
4. **Create secret key** 클릭
5. **키를 복사하여 안전한 곳에 저장** (한 번만 표시됨!)

### 3. API 키 설정

#### 방법 1: .env 파일 사용 (권장)

프로젝트 루트 디렉토리에 `.env` 파일을 생성:

```bash
# 터미널에서
cd /Users/1112150/Desktop/project_bykhb/image_2025
nano .env
```

`.env` 파일 내용:
```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

저장 후 종료 (nano: Ctrl+X, Y, Enter)

#### 방법 2: 환경변수로 설정

```bash
export OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

이 방법은 터미널 세션이 끝나면 사라지므로, 영구적으로 사용하려면 `~/.bashrc` 또는 `~/.zshrc`에 추가:

```bash
echo 'export OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"' >> ~/.zshrc
source ~/.zshrc
```

### 4. 설정 확인

```bash
# .env 파일 사용 시
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('OK' if os.getenv('OPENAI_API_KEY') else 'NOT SET')"

# 환경변수 사용 시
echo $OPENAI_API_KEY
```

## 비용 확인

OpenAI API는 사용량에 따라 비용이 발생합니다:

- **DALL-E 2**: 약 $0.02-0.024 per image (1024x1024-1536)
- **65개 이미지**: 약 $1.30-1.56

실제 비용은 OpenAI 가격 페이지에서 확인:
https://openai.com/api/pricing/

## 문제 해결

### "API key not found" 오류

1. `.env` 파일이 프로젝트 루트에 있는지 확인
2. `.env` 파일 내용이 올바른지 확인 (공백 없이)
3. 환경변수 확인: `echo $OPENAI_API_KEY`

### "Incorrect API key" 오류

1. API 키가 올바른지 확인 (sk-로 시작)
2. OpenAI 대시보드에서 키가 활성화되어 있는지 확인

### "You exceeded your current quota" 오류

1. OpenAI 대시보드에서 결제 정보 확인
2. 사용량 한도 확인
3. 필요시 결제 정보 추가

