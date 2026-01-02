"""
이미지 합성 스크립트
65명의 사진을 LIFE 잡지 템플릿에 자동으로 합성합니다.
"""
from PIL import Image, ImageFilter, ImageEnhance
import os
import json

class LifeMagazineCompositor:
    def __init__(self, template_path="template/life_template.png"):
        """
        초기화
        
        Args:
            template_path: 템플릿 이미지 경로
        """
        self.template_path = template_path
        self.template = None
        self.region_config = None
        
    def load_template(self):
        """템플릿 이미지 로드"""
        if os.path.exists(self.template_path):
            self.template = Image.open(self.template_path).convert("RGB")
            print(f"템플릿 로드 완료: {self.template_path}")
        else:
            raise FileNotFoundError(f"템플릿을 찾을 수 없습니다: {self.template_path}")
    
    def load_region_config(self, config_path="template/region_config.json"):
        """
        영역 설정 파일 로드
        
        Args:
            config_path: 설정 파일 경로
        """
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                self.region_config = json.load(f)
        else:
            # 기본 설정 (실제 이미지에 맞게 조정 필요)
            self.region_config = {
                "x": 360,      # 월터 미티 영역 시작 x
                "y": 640,      # 월터 미티 영역 시작 y
                "width": 480,  # 영역 너비
                "height": 800, # 영역 높이
                "mask_type": "ellipse",  # 마스크 타입: "ellipse", "rectangle", "auto"
                "blend_mode": "normal"   # 블렌드 모드
            }
            # 설정 파일 저장
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.region_config, f, indent=2, ensure_ascii=False)
            print(f"기본 설정 파일 생성: {config_path}")
    
    def prepare_person_image(self, person_image_path, target_size):
        """
        사람 이미지를 준비합니다 (크기 조정, 마스킹 등)
        
        Args:
            person_image_path: 사람 이미지 경로
            target_size: 목표 크기 (width, height)
            
        Returns:
            준비된 이미지 (PIL Image)
        """
        # 이미지 로드
        person_img = Image.open(person_image_path).convert("RGB")
        
        # 얼굴 중심으로 크롭 (간단한 버전 - 실제로는 얼굴 인식 API 사용 권장)
        # 여기서는 중앙 크롭 사용
        width, height = person_img.size
        min_dim = min(width, height)
        left = (width - min_dim) // 2
        top = (height - min_dim) // 2
        person_img = person_img.crop((left, top, left + min_dim, top + min_dim))
        
        # 목표 크기로 리사이즈
        person_img = person_img.resize(target_size, Image.Resampling.LANCZOS)
        
        # 마스크 생성 (타원형)
        if self.region_config.get("mask_type") == "ellipse":
            mask = Image.new("L", target_size, 0)
            draw = ImageDraw.Draw(mask)
            # 타원형 마스크
            draw.ellipse([(0, 0), target_size], fill=255)
            # 가장자리 부드럽게
            mask = mask.filter(ImageFilter.GaussianBlur(radius=5))
            person_img.putalpha(mask)
        
        # 약간의 색상 조정 (빈티지 느낌)
        enhancer = ImageEnhance.Color(person_img)
        person_img = enhancer.enhance(0.9)  # 채도 약간 감소
        enhancer = ImageEnhance.Contrast(person_img)
        person_img = enhancer.enhance(1.1)  # 대비 약간 증가
        
        return person_img
    
    def composite_person(self, person_image_path, output_path):
        """
        한 명의 사진을 템플릿에 합성합니다.
        
        Args:
            person_image_path: 사람 이미지 경로
            output_path: 출력 이미지 경로
        """
        if self.template is None:
            self.load_template()
        
        if self.region_config is None:
            self.load_region_config()
        
        # 템플릿 복사
        result = self.template.copy()
        
        # 사람 이미지 준비
        target_size = (
            self.region_config["width"],
            self.region_config["height"]
        )
        person_img = self.prepare_person_image(person_image_path, target_size)
        
        # 합성 위치
        position = (
            self.region_config["x"],
            self.region_config["y"]
        )
        
        # 이미지 합성
        if person_img.mode == "RGBA":
            result.paste(person_img, position, person_img)
        else:
            result.paste(person_img, position)
        
        # 출력 디렉토리 생성
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 저장
        result.save(output_path, "PNG", quality=95)
        print(f"합성 완료: {output_path}")
        
        return result
    
    def batch_composite(self, input_dir="input_images", output_dir="output_images"):
        """
        여러 이미지를 배치로 처리합니다.
        
        Args:
            input_dir: 입력 이미지 디렉토리
            output_dir: 출력 이미지 디렉토리
        """
        if not os.path.exists(input_dir):
            print(f"입력 디렉토리를 찾을 수 없습니다: {input_dir}")
            return
        
        # 지원하는 이미지 확장자
        image_extensions = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}
        
        # 이미지 파일 목록
        image_files = [
            f for f in os.listdir(input_dir)
            if any(f.endswith(ext) for ext in image_extensions)
            and not f.startswith('original_')  # 원본 템플릿 제외
        ]
        
        if not image_files:
            print(f"처리할 이미지를 찾을 수 없습니다: {input_dir}")
            return
        
        print(f"\n총 {len(image_files)}개의 이미지를 처리합니다...")
        
        # 각 이미지 처리
        for idx, image_file in enumerate(image_files, 1):
            input_path = os.path.join(input_dir, image_file)
            output_filename = f"life_cover_{idx:03d}_{os.path.splitext(image_file)[0]}.png"
            output_path = os.path.join(output_dir, output_filename)
            
            try:
                self.composite_person(input_path, output_path)
                print(f"[{idx}/{len(image_files)}] 완료: {image_file}")
            except Exception as e:
                print(f"[{idx}/{len(image_files)}] 오류 ({image_file}): {str(e)}")
        
        print(f"\n모든 처리가 완료되었습니다! 출력 디렉토리: {output_dir}")

if __name__ == "__main__":
    # 컴포지터 생성
    compositor = LifeMagazineCompositor()
    
    # 템플릿 및 설정 로드
    compositor.load_template()
    compositor.load_region_config()
    
    # 배치 처리 실행
    compositor.batch_composite()

