"""
LIFE 잡지 스타일 커버 생성 (Walter Mitty Final Issue 스타일)
로컬 인물 사진들을 자동으로 LIFE 잡지 커버로 변환합니다.
"""

import os
import sys
import glob
import base64
import requests

# 상위 디렉토리의 shared 모듈 import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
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


def analyze_person_activity(image_path: str) -> str:
    """
    Vision API로 사람의 활동/포즈를 분석하여 프롬프트에 포함
    """
    import base64
    from shared.utils import client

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
                        "text": "이 사진에 있는 사람이 무엇을 하고 있는지, 어떤 포즈인지, 어떤 환경에 있는지 간단히 영어로 설명해주세요. 예: 'sitting on a rooftop reading', 'working at a desk', 'looking out a window'",
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{base64_image}"},
                    },
                ],
            }
        ],
        max_tokens=100,
    )

    return response.choices[0].message.content


def make_cover_prompt(activity_description: str, has_reference: bool = False) -> str:
    """
    LIFE 잡지 스타일 프롬프트 생성 (Walter Mitty Final Issue 스타일)
    """
    base = f"""A cinematic magazine cover in the style of LIFE magazine. A person {activity_description} in their everyday environment. The photo has a contemplative, quiet mood - the subject is absorbed in their moment. 

Vintage LIFE magazine aesthetic with desaturated, muted colors. Color grading: cool teal and warm amber tones blended together, like a film photograph from the 1960s. Soft natural lighting with slight grain texture.

The composition shows the person in their element, candid and authentic. Background shows urban architecture or everyday workspace. The overall feel is introspective, meaningful, celebrating ordinary people doing extraordinary work.

Photographic style: documentary photography, medium format film camera, shallow depth of field, professional editorial quality.

Keep the person exactly as they are in the original image - their face, features, clothing, and pose must remain identical. Only transform the environment, lighting, and add LIFE magazine cover elements.

CRITICAL TEXT REQUIREMENTS - Must include these exact texts on the cover (text rendering is crucial):
1. At the top left: Large red box with white "LIFE" text in bold sans-serif capital letters
2. At the top center: "FINAL ISSUE" in red text
3. Below "FINAL ISSUE", add this EXACT text in white, on three separate lines:
   Line 1: "Dedicated to"
   Line 2: "the People"
   Line 3: "Who Stood By Me"
   (Each line should be clearly separated and readable)
4. Near the bottom: Add this EXACT text in white, on two separate lines:
   Line 1: "Photo Essay"
   Line 2: "by khb"
   (Make sure "khb" is clearly visible and on a separate line below "Photo Essay")
5. Wrap the entire image in a bold red rectangular border

IMPORTANT TEXT RENDERING: 
- All text must be clearly readable and exactly as specified above
- Pay special attention to text rendering - make sure every letter is legible
- Use clear, bold fonts for all text elements
- Ensure proper spacing between lines
- Text should be high contrast (white text on dark background or vice versa)"""

    if has_reference:
        base += "\n\nCRITICAL: Reference 이미지를 최대한 참고하여 정확한 레이아웃, 텍스트 스타일, 색상, 디자인을 정확히 따라주세요. Reference 이미지의 모든 디테일을 그대로 재현해주세요. 특히 LIFE 로고 위치, 'FINAL ISSUE' 텍스트 스타일, 빨간색 테두리 등을 정확히 맞춰주세요. 하지만 텍스트 내용은 위에 명시된 정확한 텍스트로 변경해주세요."

    return base.strip()


def generate_cover_for_image(input_path: str) -> str:
    """
    단일 인물 사진을 받아서 LIFE 커버 이미지로 변환하고, 저장 경로를 반환.
    """
    display_name = guess_display_name_from_filename(input_path)

    print(f"[INFO] Generating LIFE cover for: {input_path}  (label: {display_name})")
    print(f"[INFO] Using model: gpt-image-1.5")

    try:
        # 레퍼런스 이미지 찾기
        reference_path = find_reference_image(REFERENCE_DIR)
        has_reference = reference_path is not None

        if has_reference:
            print(f"[INFO] 레퍼런스 이미지 발견: {reference_path}")
            print(f"[INFO] 레퍼런스 이미지를 최대한 참고하여 생성합니다.")
        else:
            print(
                f"[WARN] 레퍼런스 이미지를 찾을 수 없습니다. {REFERENCE_DIR}/ 폴더에 레퍼런스 이미지를 추가하세요."
            )

        # 사람의 활동 분석
        print("[INFO] 사람의 활동/포즈 분석 중...")
        activity_description = analyze_person_activity(input_path)
        print(f"[INFO] 활동 설명: {activity_description}")

        prompt = make_cover_prompt(activity_description, has_reference)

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
        # "_원본" 부분 모두 제거
        stem = stem.replace("_원본", "")
        # 이미 "_완성"이 있으면 제거 (중복 방지)
        if stem.endswith("_완성"):
            stem = stem.rsplit("_완성", 1)[0]
        # "_완성" 추가
        output_path = os.path.join(OUTPUT_DIR, f"{stem}_완성.png")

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
    print("LIFE 잡지 커버 생성기 (Walter Mitty Final Issue 스타일)")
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
