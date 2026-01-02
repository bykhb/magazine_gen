"""
공통 유틸리티 함수
TIME과 LIFE 스크립트에서 공통으로 사용하는 함수들
"""
import os
import fnmatch
import base64
import time
from openai import OpenAI
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# OpenAI 클라이언트 생성
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Rate limiting 설정
REQUEST_DELAY = 2  # 요청 간격 (초) - rate limit 방지
MAX_RETRIES = 3  # 최대 재시도 횟수


def find_reference_image(reference_dir: str) -> str | None:
    """
    레퍼런스 이미지 파일 찾기
    
    Args:
        reference_dir: 레퍼런스 이미지 폴더 경로
    
    Returns:
        레퍼런스 이미지 경로 또는 None
    """
    if not os.path.exists(reference_dir):
        return None
    
    # 가능한 파일명 패턴
    patterns = [
        "reference.*",
        "template.*",
        "*.png",
        "*.jpg",
        "*.jpeg",
    ]
    
    for pattern in patterns:
        for file in os.listdir(reference_dir):
            if fnmatch.fnmatch(file.lower(), pattern.lower()):
                return os.path.join(reference_dir, file)
    
    return None


def guess_display_name_from_filename(filename: str) -> str:
    """
    파일명에서 간단히 이름 라벨을 추출하는 헬퍼.
    예: 'daehwan_kim.jpg' -> 'Daehwan Kim'
    """
    name, _ = os.path.splitext(os.path.basename(filename))
    parts = name.replace("-", " ").replace(".", " ").split("_")
    parts = [p for p in parts if p]  # 빈 문자열 제거
    return " ".join(p.capitalize() for p in parts) if parts else "Person of the Year"


def analyze_image_with_vision(image_path: str) -> str:
    """
    Vision API를 사용하여 이미지를 분석하고 설명을 생성합니다.
    """
    with open(image_path, "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode("utf-8")

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "이 사진에 있는 사람을 자세히 설명해주세요. 얼굴 특징, 헤어스타일, 옷차림, 표정, 포즈 등을 포함해서요. 영어로 작성해주세요.",
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{base64_image}"},
                    },
                ],
            }
        ],
        max_tokens=300,
    )

    return response.choices[0].message.content


def call_images_edit_with_retry(model: str, image_files: list, prompt: str, delay: float = REQUEST_DELAY):
    """
    images.edit API를 rate limit을 고려하여 호출 (재시도 로직 포함)
    
    Args:
        model: 모델명 ("gpt-image-1.5" 등)
        image_files: 이미지 파일 핸들 리스트
        prompt: 프롬프트
        delay: 요청 간격 (초)
    
    Returns:
        API 응답 결과
    """
    import requests
    
    for attempt in range(MAX_RETRIES):
        try:
            # Rate limit 방지를 위한 딜레이 (첫 요청 제외)
            if attempt > 0:
                wait_time = delay * (2 ** (attempt - 1))  # 지수 백오프
                print(f"[INFO] 재시도 전 대기 중... ({wait_time:.1f}초)")
                time.sleep(wait_time)
            
            # API 호출
            if len(image_files) > 1:
                result = client.images.edit(
                    model=model,
                    image=image_files,
                    prompt=prompt,
                )
            else:
                result = client.images.edit(
                    model=model,
                    image=image_files[0],
                    prompt=prompt,
                )
            
            # 성공 시 요청 간격 유지 (rate limit 방지)
            time.sleep(delay)
            return result
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Rate limit 오류 감지
            if "rate limit" in error_msg or "429" in error_msg:
                if attempt < MAX_RETRIES - 1:
                    wait_time = 60  # Rate limit 시 1분 대기
                    print(f"[WARN] Rate limit 감지. {wait_time}초 대기 후 재시도...")
                    time.sleep(wait_time)
                    continue
                else:
                    raise Exception(f"Rate limit 오류: 최대 재시도 횟수 초과")
            
            # 다른 오류는 즉시 재시도
            if attempt < MAX_RETRIES - 1:
                print(f"[WARN] API 호출 실패 (시도 {attempt + 1}/{MAX_RETRIES}): {e}")
                continue
            else:
                raise
    
    raise Exception("API 호출 실패: 최대 재시도 횟수 초과")

