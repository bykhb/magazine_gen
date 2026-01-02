"""
API를 활용한 이미지 합성 스크립트
외부 API 서비스를 사용하여 이미지 합성을 수행합니다.
"""
import requests
import os
import json
from typing import Optional

class APIImageCompositor:
    """
    외부 API를 사용한 이미지 합성 클래스
    
    지원 가능한 API:
    - Remove.bg API (배경 제거)
    - Replicate API (이미지 합성)
    - Clipdrop API (이미지 편집)
    """
    
    def __init__(self, api_type: str = "local", api_key: Optional[str] = None):
        """
        초기화
        
        Args:
            api_type: API 타입 ("local", "removebg", "replicate", "clipdrop")
            api_key: API 키 (필요한 경우)
        """
        self.api_type = api_type
        self.api_key = api_key
        
    def remove_background_api(self, image_path: str, output_path: str) -> bool:
        """
        Remove.bg API를 사용하여 배경 제거
        
        Args:
            image_path: 입력 이미지 경로
            output_path: 출력 이미지 경로
            
        Returns:
            성공 여부
        """
        if not self.api_key:
            print("Remove.bg API 키가 필요합니다.")
            return False
        
        url = "https://api.remove.bg/v1.0/removebg"
        
        with open(image_path, 'rb') as f:
            files = {'image_file': f}
            data = {'size': 'auto'}
            headers = {'X-Api-Key': self.api_key}
            
            try:
                response = requests.post(url, files=files, data=data, headers=headers)
                if response.status_code == 200:
                    with open(output_path, 'wb') as out:
                        out.write(response.content)
                    return True
                else:
                    print(f"API 오류: {response.status_code} - {response.text}")
                    return False
            except Exception as e:
                print(f"API 호출 오류: {e}")
                return False
    
    def composite_with_api(self, template_path: str, person_image_path: str, 
                          output_path: str, position: dict) -> bool:
        """
        API를 사용하여 이미지 합성
        
        Args:
            template_path: 템플릿 이미지 경로
            person_image_path: 사람 이미지 경로
            output_path: 출력 이미지 경로
            position: 합성 위치 정보
            
        Returns:
            성공 여부
        """
        if self.api_type == "local":
            # 로컬 처리 (composite_images.py 사용)
            from composite_images import LifeMagazineCompositor
            compositor = LifeMagazineCompositor(template_path)
            compositor.load_template()
            compositor.load_region_config()
            compositor.composite_person(person_image_path, output_path)
            return True
        
        # 다른 API들은 구현 필요
        print(f"API 타입 '{self.api_type}'는 아직 구현되지 않았습니다.")
        return False
    
    def batch_composite_api(self, input_dir: str, output_dir: str, 
                           template_path: str = "template/life_template.png"):
        """
        API를 사용한 배치 처리
        
        Args:
            input_dir: 입력 이미지 디렉토리
            output_dir: 출력 이미지 디렉토리
            template_path: 템플릿 경로
        """
        if not os.path.exists(input_dir):
            print(f"입력 디렉토리를 찾을 수 없습니다: {input_dir}")
            return
        
        image_extensions = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}
        image_files = [
            f for f in os.listdir(input_dir)
            if any(f.endswith(ext) for ext in image_extensions)
            and not f.startswith('original_')
        ]
        
        if not image_files:
            print(f"처리할 이미지를 찾을 수 없습니다.")
            return
        
        print(f"\nAPI를 사용하여 {len(image_files)}개의 이미지를 처리합니다...")
        print(f"API 타입: {self.api_type}")
        
        # 설정 로드
        config_path = "template/region_config.json"
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                position = json.load(f)
        else:
            position = {"x": 360, "y": 640, "width": 480, "height": 800}
        
        # 각 이미지 처리
        for idx, image_file in enumerate(image_files, 1):
            input_path = os.path.join(input_dir, image_file)
            output_filename = f"life_cover_{idx:03d}_{os.path.splitext(image_file)[0]}.png"
            output_path = os.path.join(output_dir, output_filename)
            
            try:
                success = self.composite_with_api(
                    template_path, input_path, output_path, position
                )
                if success:
                    print(f"[{idx}/{len(image_files)}] 완료: {image_file}")
                else:
                    print(f"[{idx}/{len(image_files)}] 실패: {image_file}")
            except Exception as e:
                print(f"[{idx}/{len(image_files)}] 오류 ({image_file}): {str(e)}")
        
        print(f"\n처리 완료! 출력 디렉토리: {output_dir}")

if __name__ == "__main__":
    import sys
    
    # API 키는 환경변수나 설정 파일에서 로드 권장
    api_key = os.getenv("REMOVEBG_API_KEY") or os.getenv("API_KEY")
    
    # 기본값은 로컬 처리
    api_type = sys.argv[1] if len(sys.argv) > 1 else "local"
    
    compositor = APIImageCompositor(api_type=api_type, api_key=api_key)
    compositor.batch_composite_api("input_images", "output_images")

