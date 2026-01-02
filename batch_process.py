"""
배치 처리 스크립트
간단한 실행을 위한 래퍼 스크립트
"""
from composite_images import LifeMagazineCompositor
import sys
import os

def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("LIFE 잡지 커버 이미지 생성기")
    print("=" * 60)
    
    # 경로 설정
    template_path = "template/life_template.png"
    input_dir = "input_images"
    output_dir = "output_images"
    
    # 디렉토리 생성
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs("template", exist_ok=True)
    
    # 입력 확인
    if not os.path.exists(input_dir) or not os.listdir(input_dir):
        print(f"\n⚠️  경고: {input_dir} 폴더에 이미지가 없습니다.")
        print(f"   {input_dir} 폴더에 65명의 사진을 넣어주세요.")
        return
    
    # 컴포지터 생성 및 실행
    try:
        compositor = LifeMagazineCompositor(template_path)
        compositor.batch_composite(input_dir, output_dir)
        
        print("\n✅ 모든 작업이 완료되었습니다!")
        
    except FileNotFoundError as e:
        print(f"\n❌ 오류: {e}")
        print("\n먼저 템플릿을 생성해주세요:")
        print("  python create_template.py")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

