"""
이미지 분석 스크립트
원본 LIFE 잡지 이미지에서 월터 미티 영역을 시각적으로 확인하고 설정합니다.
"""
from PIL import Image, ImageDraw
import json
import os

def analyze_and_mark_region(image_path, output_path="template/analyzed_image.png"):
    """
    이미지를 분석하고 영역을 표시합니다.
    
    Args:
        image_path: 분석할 이미지 경로
        output_path: 분석 결과 저장 경로
    """
    if not os.path.exists(image_path):
        print(f"이미지를 찾을 수 없습니다: {image_path}")
        return None
    
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    
    print(f"\n이미지 크기: {width} x {height}")
    print(f"\n월터 미티 영역을 설정해주세요.")
    print(f"현재 기본값:")
    
    # 기본 영역 (중앙 하단)
    default_region = {
        "x": int(width * 0.3),
        "y": int(height * 0.4),
        "width": int(width * 0.4),
        "height": int(height * 0.5)
    }
    
    print(f"  X: {default_region['x']} (전체의 {default_region['x']/width*100:.1f}%)")
    print(f"  Y: {default_region['y']} (전체의 {default_region['y']/height*100:.1f}%)")
    print(f"  너비: {default_region['width']} (전체의 {default_region['width']/width*100:.1f}%)")
    print(f"  높이: {default_region['height']} (전체의 {default_region['height']/height*100:.1f}%)")
    
    # 영역 표시
    draw = ImageDraw.Draw(img)
    x, y = default_region['x'], default_region['y']
    w, h = default_region['width'], default_region['height']
    
    # 빨간색 사각형으로 영역 표시
    draw.rectangle([x, y, x + w, y + h], outline="red", width=5)
    
    # 좌표 텍스트 추가
    draw.text((x, y - 30), f"({x}, {y})", fill="red")
    draw.text((x + w - 100, y + h + 10), f"{w}x{h}", fill="red")
    
    # 저장
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG")
    print(f"\n분석 이미지 저장: {output_path}")
    print(f"이미지를 확인하고 필요시 template/region_config.json을 수정하세요.")
    
    # 설정 파일 저장
    config = {
        "x": default_region['x'],
        "y": default_region['y'],
        "width": default_region['width'],
        "height": default_region['height'],
        "mask_type": "ellipse",
        "blend_mode": "normal"
    }
    
    config_path = "template/region_config.json"
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print(f"설정 파일 저장: {config_path}")
    
    return config

if __name__ == "__main__":
    # 원본 이미지 경로
    original_image = "input_images/original_life_cover.jpg"
    
    if os.path.exists(original_image):
        analyze_and_mark_region(original_image)
    else:
        print(f"\n원본 이미지를 찾을 수 없습니다: {original_image}")
        print(f"원본 LIFE 잡지 이미지를 {original_image}에 저장해주세요.")

