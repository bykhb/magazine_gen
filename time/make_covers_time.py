"""
TIME Person of the Year 스타일 커버 생성
로컬 인물 사진들을 자동으로 TIME Person of the Year 커버로 변환합니다.
"""
import os
import sys
import glob
import base64
import requests

# 상위 디렉토리의 shared 모듈 import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from shared.utils import (
    client,
    find_reference_image,
    guess_display_name_from_filename,
    call_images_edit_with_retry,
)

# 폴더 경로 설정
INPUT_DIR = "input_images"
REFERENCE_DIR = "reference_images"
OUTPUT_DIR = "output_images"

# 폴더 생성
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(REFERENCE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_cover_prompt(display_name: str | None = None, has_reference: bool = False) -> str:
    """
    TIME Person of the Year 스타일 프롬프트 생성
    """
    base = """time person of year를 템플릿으로 사용하고 싶어. 이미지 만들어 줄 수 있니?

Keep the person exactly as they are in the original image. Only add the TIME Person of the Year magazine cover design around them."""

    if has_reference:
        base += "\n\nReference 이미지를 최대한 참고하여 정확한 레이아웃, 텍스트 스타일, 색상, 디자인을 정확히 따라주세요. Reference 이미지의 모든 디테일을 그대로 재현해주세요."

    if display_name:
        base += f"\nIf you show a name on the cover, use this exact text: '{display_name}'."

    return base.strip()


def generate_cover_for_image(input_path: str) -> str:
    """
    단일 인물 사진을 받아서 TIME 커버 이미지로 변환하고, 저장 경로를 반환.
    """
    display_name = guess_display_name_from_filename(input_path)

    print(f"[INFO] Generating TIME cover for: {input_path}  (label: {display_name})")
    print(f"[INFO] Using model: gpt-image-1.5")

    try:
        # 레퍼런스 이미지 찾기
        reference_path = find_reference_image(REFERENCE_DIR)
        has_reference = reference_path is not None
        
        if has_reference:
            print(f"[INFO] 레퍼런스 이미지 발견: {reference_path}")

        prompt = make_cover_prompt(display_name, has_reference)

        # OpenAI images.edit API 사용
        print("[INFO] OpenAI images.edit API 호출 중...")
        
        # 이미지 파일들 준비
        image_files = [open(input_path, "rb")]
        if has_reference:
            image_files.append(open(reference_path, "rb"))
            print(f"[INFO] 원본 이미지 + 레퍼런스 이미지 함께 전달")
        
        try:
            # Rate limit을 고려한 API 호출 (재시도 로직 포함)
            result = call_images_edit_with_retry(
                model="gpt-image-1.5",
                image_files=image_files,
                prompt=prompt,
            )
        finally:
            # 파일 핸들 닫기
            for f in image_files:
                f.close()

        # 결과 처리
        if hasattr(result.data[0], "b64_json") and result.data[0].b64_json:
            image_base64 = result.data[0].b64_json
            image_bytes = base64.b64decode(image_base64)
        elif hasattr(result.data[0], "url") and result.data[0].url:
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
        
    except Exception as e:
        print(f"[ERROR] Failed for {input_path}: {e}")
        import traceback
        traceback.print_exc()
        raise


def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("TIME Person of the Year 커버 생성기")
    print("=" * 60)

    # 이미지 파일 찾기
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

    image_paths = [
        p for p in image_paths if not os.path.basename(p).startswith("original_")
    ]

    if not image_paths:
        print(f"[WARN] No images found in folder: {INPUT_DIR}")
        print(f"       Please add portrait images to {INPUT_DIR}/")
        return

    print(f"[INFO] Found {len(image_paths)} images. Starting generation...")
    print()

    success_count = 0
    error_count = 0

    for idx, path in enumerate(image_paths, 1):
        try:
            generate_cover_for_image(path)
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

