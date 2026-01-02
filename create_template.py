"""
LIFE 잡지 템플릿 생성 스크립트
원본 이미지를 분석하여 템플릿 구조를 생성합니다.
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_life_template(base_image_path, output_path="template/life_template.png"):
    """
    LIFE 잡지 템플릿을 생성합니다.
    
    Args:
        base_image_path: 원본 LIFE 잡지 이미지 경로
        output_path: 템플릿 저장 경로
    """
    # 출력 디렉토리 생성
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 원본 이미지 로드
    if os.path.exists(base_image_path):
        template = Image.open(base_image_path).convert("RGB")
    else:
        # 원본 이미지가 없으면 기본 템플릿 생성
        template = Image.new("RGB", (1200, 1600), color="white")
        print(f"원본 이미지를 찾을 수 없습니다. 기본 템플릿을 생성합니다.")
    
    # 템플릿 저장
    template.save(output_path, "PNG")
    print(f"템플릿이 저장되었습니다: {output_path}")
    
    return output_path

def analyze_image_regions(image_path):
    """
    이미지에서 월터 미티가 있는 영역을 분석합니다.
    좌표와 크기를 반환합니다.
    """
    img = Image.open(image_path)
    width, height = img.size
    
    # 월터 미티 영역 (예상 좌표 - 실제 이미지에 맞게 조정 필요)
    # 중앙 하단 부분에 위치할 것으로 예상
    region = {
        "x": int(width * 0.3),      # 시작 x 좌표
        "y": int(height * 0.4),     # 시작 y 좌표
        "width": int(width * 0.4),   # 영역 너비
        "height": int(height * 0.5)  # 영역 높이
    }
    
    return region

if __name__ == "__main__":
    # 원본 이미지 경로 (사용자가 제공한 이미지)
    base_image = "input_images/original_life_cover.jpg"
    
    # 템플릿 생성
    template_path = create_life_template(base_image)
    
    # 영역 분석
    if os.path.exists(base_image):
        region = analyze_image_regions(base_image)
        print(f"\n월터 미티 영역 정보:")
        print(f"  위치: ({region['x']}, {region['y']})")
        print(f"  크기: {region['width']} x {region['height']}")
        print(f"\n이 정보를 composite_images.py에서 사용하세요.")

