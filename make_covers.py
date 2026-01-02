"""
OpenAI API를 사용한 TIME Person of the Year 스타일 커버 생성
로컬 인물 사진들을 자동으로 매거진 커버로 변환합니다.
"""

import os
import glob
import base64
from openai import OpenAI
from dotenv import load_dotenv
from PIL import Image
import io

# 환경변수 로드
load_dotenv()

# OpenAI 클라이언트 생성
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 입력/출력 폴더
INPUT_DIR = "input_images"  # 인물 사진들 넣어두는 폴더
REFERENCE_DIR = "reference_images"  # 레퍼런스 이미지 폴더 (TIME/LIFE 템플릿 등)
OUTPUT_DIR = "output_images"  # 결과 커버 이미지가 저장될 폴더
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REFERENCE_DIR, exist_ok=True)


def find_reference_image(style: str = "time") -> str | None:
    """
    레퍼런스 이미지 파일 찾기

    Args:
        style: "time" 또는 "life"

    Returns:
        레퍼런스 이미지 경로 또는 None
    """
    if not os.path.exists(REFERENCE_DIR):
        return None

    # 가능한 파일명 패턴
    patterns = [
        f"reference_{style}.*",
        f"{style}_reference.*",
        f"{style}_template.*",
        f"template_{style}.*",
        "reference.*",
        "template.*",
    ]

    import fnmatch

    for pattern in patterns:
        for file in os.listdir(REFERENCE_DIR):
            if fnmatch.fnmatch(file.lower(), pattern.lower()):
                return os.path.join(REFERENCE_DIR, file)

    return None


def make_cover_prompt(
    display_name: str | None = None, style: str = "time", has_reference: bool = False
) -> str:
    """
    TIME 'Person of the Year' 또는 LIFE 잡지 스타일 프롬프트 생성

    Args:
        display_name: 표시할 이름 (선택사항)
        style: "time" 또는 "life"
        has_reference: 레퍼런스 이미지가 있는지 여부
    """
    if style == "life":
        base = """time person of year를 템플릿으로 사용하고 싶어. 이미지 만들어 줄 수 있니?

Keep the person exactly as they are in the original image. Only add the LIFE magazine cover design around them."""
    else:  # time style
        base = """time person of year를 템플릿으로 사용하고 싶어. 이미지 만들어 줄 수 있니?

Keep the person exactly as they are in the original image. Only add the TIME Person of the Year magazine cover design around them."""

    if has_reference:
        base += "\n\nReference 이미지를 참고하여 정확한 레이아웃, 텍스트 스타일, 색상, 디자인을 따라주세요."

    if display_name:
        base += (
            f"\nIf you show a name on the cover, use this exact text: '{display_name}'."
        )

    return base.strip()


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
    DALL-E 3에서 사용할 프롬프트를 만들기 위해 사용됩니다.
    """
    import base64

    with open(image_path, "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode("utf-8")

    response = client.chat.completions.create(
        model="gpt-4o",  # 또는 "gpt-4-vision-preview"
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


def generate_cover_for_image(
    input_path: str, style: str = "time", model: str = "dall-e-2"
) -> str:
    """
    단일 인물 사진을 받아서 커버 이미지로 변환하고, 저장 경로를 반환.

    Args:
        input_path: 입력 이미지 경로
        style: "time" 또는 "life"
        model: "gpt-image-1.5" (기본, 최고 품질), "dall-e-3" (fallback, 고품질), 또는 "dall-e-2" (구버전)
    """
    display_name = guess_display_name_from_filename(input_path)

    print(
        f"[INFO] Generating {style.upper()} cover for: {input_path}  (label: {display_name})"
    )
    print(f"[INFO] Using model: {model}")

    try:
        import requests

        # 모델별 처리
        result = None

        if model in ["gpt-image-1.5", "gpt-image-1", "gpt-image"]:
            # gpt-image-1.5 사용: images.edit API (원본 이미지를 직접 사용)

            # 레퍼런스 이미지 찾기
            reference_path = find_reference_image(style)
            has_reference = reference_path is not None

            if has_reference:
                print(f"[INFO] 레퍼런스 이미지 발견: {reference_path}")

            prompt = make_cover_prompt(display_name, style, has_reference)

            # OpenAI 공식 문서에 따른 images.edit 사용
            # image 파라미터는 파일 핸들 또는 리스트를 받을 수 있습니다
            print("[INFO] OpenAI images.edit API 호출 중...")

            # 이미지 파일들 준비
            image_files = [open(input_path, "rb")]
            if has_reference:
                image_files.append(open(reference_path, "rb"))
                print(f"[INFO] 원본 이미지 + 레퍼런스 이미지 함께 전달")

            try:
                if len(image_files) > 1:
                    # 여러 이미지 전달 (원본 + 레퍼런스)
                    result = client.images.edit(
                        model="gpt-image-1.5",
                        image=image_files,  # 리스트로 전달
                        prompt=prompt,
                    )
                else:
                    # 단일 이미지 전달
                    result = client.images.edit(
                        model="gpt-image-1.5",
                        image=image_files[0],  # 단일 파일 핸들
                        prompt=prompt,
                    )
            finally:
                # 파일 핸들 닫기
                for f in image_files:
                    f.close()

            # 결과는 b64_json으로 받을 수 있음
            if hasattr(result.data[0], "b64_json") and result.data[0].b64_json:
                image_base64 = result.data[0].b64_json
                image_bytes = base64.b64decode(image_base64)
            elif hasattr(result.data[0], "url") and result.data[0].url:
                # URL로 받는 경우
                import requests

                image_url = result.data[0].url
                response = requests.get(image_url)
                response.raise_for_status()
                image_bytes = response.content
            else:
                raise ValueError("이미지 데이터를 받을 수 없습니다.")

            # 이미지 저장
            filename = os.path.basename(input_path)
            stem, _ = os.path.splitext(filename)
            output_path = os.path.join(OUTPUT_DIR, f"{stem}_cover.png")

            with open(output_path, "wb") as f:
                f.write(image_bytes)

            print(f"[OK] Saved: {output_path}")
            return output_path

        if model == "dall-e-2":
            # DALL-E 2 사용: images.edit API (fallback 또는 직접 선택)
            prompt = make_cover_prompt(display_name, style)

            print("[INFO] OpenAI images.edit API 호출 중...")
            with open(input_path, "rb") as img_file:
                result = client.images.edit(
                    image=img_file,  # 파일 핸들 직접 전달
                    prompt=prompt,
                    size="1024x1024",  # DALL-E 2는 정사각형만 지원
                    n=1,
                )

            # URL에서 이미지 다운로드
            image_url = result.data[0].url
            response = requests.get(image_url)
            response.raise_for_status()
            image_bytes = response.content

            # 이미지 저장
            filename = os.path.basename(input_path)
            stem, _ = os.path.splitext(filename)
            output_path = os.path.join(OUTPUT_DIR, f"{stem}_cover.png")

            with open(output_path, "wb") as f:
                f.write(image_bytes)

            print(f"[OK] Saved: {output_path}")
            return output_path
        elif model == "dall-e-3":
            # DALL-E 3 사용: Vision API로 이미지 분석 후 프롬프트 생성
            print("[INFO] Analyzing image with Vision API...")
            image_description = analyze_image_with_vision(input_path)

            base_prompt = make_cover_prompt(display_name, style)
            enhanced_prompt = f"{base_prompt}\n\nBased on this person's appearance: {image_description}. Make sure the generated cover image matches this person's face, features, and style exactly."

            # DALL-E 3는 images.generate만 지원
            result = client.images.generate(
                model="dall-e-3",
                prompt=enhanced_prompt,
                size="1024x1792",  # 세로형 커버 (DALL-E 3 지원 크기)
                quality="hd",  # 고화질
                n=1,
            )

            # URL에서 이미지 다운로드
            image_url = result.data[0].url
            response = requests.get(image_url)
            response.raise_for_status()
            image_bytes = response.content

            # 이미지 저장
            filename = os.path.basename(input_path)
            stem, _ = os.path.splitext(filename)
            output_path = os.path.join(OUTPUT_DIR, f"{stem}_cover.png")

            with open(output_path, "wb") as f:
                f.write(image_bytes)

            print(f"[OK] Saved: {output_path}")
            return output_path

    except Exception as e:
        print(f"[ERROR] Failed for {input_path}: {e}")
        raise


def main():
    """메인 실행 함수"""
    import sys

    # 스타일 선택 (기본값: time)
    style = "time"
    # 모델 우선순위: gpt-image-1.5 > dall-e-3 > dall-e-2
    model = "gpt-image-1.5"  # 기본값: gpt-image-1.5 (최고 품질, 원본 이미지 반영 우수)

    if len(sys.argv) > 1:
        style = sys.argv[1].lower()
        if style not in ["time", "life"]:
            # 모델 옵션 체크
            if style in [
                "dall-e-2",
                "dall-e-3",
                "dalle2",
                "dalle3",
                "gpt-image-1.5",
                "gpt-image-1",
                "gpt-image",
            ]:
                if style in ["gpt-image-1.5", "gpt-image-1", "gpt-image"]:
                    model = "gpt-image-1.5"
                elif style in ["dall-e-2", "dalle2"]:
                    model = "dall-e-2"
                else:
                    model = "dall-e-3"
                style = "time"  # 기본 스타일
            else:
                print(f"[WARN] Unknown style '{style}', using 'time'")
                style = "time"

    # 모델 옵션 체크 (두 번째 인자)
    if len(sys.argv) > 2:
        model_arg = sys.argv[2].lower()
        if model_arg in [
            "dall-e-2",
            "dall-e-3",
            "dalle2",
            "dalle3",
            "gpt-image-1.5",
            "gpt-image-1",
            "gpt-image",
        ]:
            if model_arg in ["gpt-image-1.5", "gpt-image-1", "gpt-image"]:
                model = "gpt-image-1.5"
            elif model_arg in ["dall-e-2", "dalle2"]:
                model = "dall-e-2"
            else:
                model = "dall-e-3"

    print("=" * 60)
    print(f"매거진 커버 생성기 - {style.upper()} 스타일")
    print(f"모델: {model.upper()}")
    print("=" * 60)

    # jpg, jpeg, png 모두 처리
    pattern_list = [
        os.path.join(INPUT_DIR, "*.jpg"),
        os.path.join(INPUT_DIR, "*.jpeg"),
        os.path.join(INPUT_DIR, "*.png"),
        os.path.join(INPUT_DIR, "*.webp"),
        os.path.join(INPUT_DIR, "*.JPG"),
        os.path.join(INPUT_DIR, "*.JPEG"),
        os.path.join(INPUT_DIR, "*.PNG"),
    ]

    image_paths = []
    for pattern in pattern_list:
        image_paths.extend(glob.glob(pattern))

    # 원본 템플릿 파일 제외
    image_paths = [
        p for p in image_paths if not os.path.basename(p).startswith("original_")
    ]

    if not image_paths:
        print(f"[WARN] No images found in folder: {INPUT_DIR}")
        print(f"       Please add portrait images to {INPUT_DIR}/")
        return

    print(f"[INFO] Found {len(image_paths)} images. Starting generation...")
    print(f"[INFO] Style: {style.upper()}")
    print()

    success_count = 0
    error_count = 0

    for idx, path in enumerate(image_paths, 1):
        try:
            generate_cover_for_image(path, style, model)
            success_count += 1
            print(f"[{idx}/{len(image_paths)}] ✓ Success")
        except Exception as e:
            error_count += 1
            print(f"[{idx}/{len(image_paths)}] ✗ Failed: {e}")
        print()

    print("=" * 60)
    print(f"완료! 성공: {success_count}, 실패: {error_count}")
    print(f"출력 폴더: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
