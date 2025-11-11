"""로컬 모델 경로 설정 스크립트

로컬에 있는 InternVL2 모델을 사용하도록 환경 변수를 설정합니다.
"""

import os
import sys
from pathlib import Path

# 기본 모델 경로
DEFAULT_MODEL_PATH = "D:/AI/Quantum/model/InternVL2_8B"

def setup_model_path(model_path: str = None):
    """모델 경로 설정
    
    Args:
        model_path: 모델 경로 (None이면 기본값 사용)
    """
    if model_path is None:
        model_path = DEFAULT_MODEL_PATH
    
    model_path_obj = Path(model_path)
    
    if not model_path_obj.exists():
        print(f"경고: 모델 경로가 존재하지 않습니다: {model_path}")
        print("경로를 확인해주세요.")
        return False
    
    if not model_path_obj.is_dir():
        print(f"경고: 모델 경로가 디렉토리가 아닙니다: {model_path}")
        return False
    
    # 환경 변수 설정
    os.environ["SYNTHESIS_MODEL_PATH"] = str(model_path_obj.absolute())
    
    print(f"✓ 모델 경로 설정 완료: {os.environ['SYNTHESIS_MODEL_PATH']}")
    print("\n이제 다음 명령으로 실행할 수 있습니다:")
    print("  python main.py")
    print("\n또는 .env 파일에 다음을 추가하세요:")
    print(f"  SYNTHESIS_MODEL_PATH={os.environ['SYNTHESIS_MODEL_PATH']}")
    
    return True

if __name__ == "__main__":
    # 명령줄 인자로 경로 지정 가능
    if len(sys.argv) > 1:
        model_path = sys.argv[1]
    else:
        model_path = DEFAULT_MODEL_PATH
    
    setup_model_path(model_path)

