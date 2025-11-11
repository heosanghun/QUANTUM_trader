"""시스템 전체 테스트 스크립트

각 컴포넌트의 동작을 단계별로 검증합니다.
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from config.model_config import SynthesisModelConfig
from src.utils.logger import logger
from src.data_pipeline.loaders import MarketDataLoader
from src.classical_ai.triage import TechnicalIndicators, TriageModel
from src.classical_ai.synthesis import SynthesisModel
from src.agent import TSEAgent

def test_1_config():
    """테스트 1: 설정 확인"""
    print("\n" + "="*80)
    print("테스트 1: 설정 확인")
    print("="*80)
    
    config = Config()
    print(f"✓ Config 로드 성공")
    print(f"  - 프로젝트 루트: {config.PROJECT_ROOT}")
    print(f"  - 초기 자본: {config.INITIAL_CAPITAL}")
    print(f"  - 테스트 모드: {config.TEST_MODE}")
    
    synthesis_config = SynthesisModelConfig()
    print(f"✓ SynthesisModelConfig 로드 성공")
    print(f"  - 모델 경로: {synthesis_config.model_path}")
    print(f"  - HuggingFace 모델: {synthesis_config.model_name}")
    
    return True

def test_2_local_model_path():
    """테스트 2: 로컬 모델 경로 확인"""
    print("\n" + "="*80)
    print("테스트 2: 로컬 모델 경로 확인")
    print("="*80)
    
    model_path = os.getenv("SYNTHESIS_MODEL_PATH")
    if model_path:
        path_obj = Path(model_path)
        if path_obj.exists() and path_obj.is_dir():
            print(f"✓ 로컬 모델 경로 발견: {model_path}")
            print(f"  - 경로 존재: {path_obj.exists()}")
            print(f"  - 디렉토리: {path_obj.is_dir()}")
            print(f"  - 절대 경로: {path_obj.absolute()}")
            return True
        else:
            print(f"✗ 모델 경로가 존재하지 않거나 디렉토리가 아닙니다: {model_path}")
            return False
    else:
        print("⚠ 환경 변수 SYNTHESIS_MODEL_PATH가 설정되지 않았습니다.")
        print("  다음 명령으로 설정하세요:")
        print("  $env:SYNTHESIS_MODEL_PATH='D:/AI/Quantum/model/InternVL2_8B'")
        return False

def test_3_data_loader():
    """테스트 3: 데이터 로더"""
    print("\n" + "="*80)
    print("테스트 3: 데이터 로더 테스트")
    print("="*80)
    
    try:
        loader = MarketDataLoader()
        print("✓ MarketDataLoader 초기화 성공")
        
        # 모의 데이터 생성 테스트
        from datetime import datetime
        from scripts.generate_mock_data import generate_mock_market_data
        
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 1, 2)
        data = generate_mock_market_data(start_date, end_date, "1h")
        
        print(f"✓ 모의 데이터 생성 성공: {len(data)}개 행")
        print(f"  - 컬럼: {list(data.columns)}")
        print(f"  - 데이터 범위: {data.index[0]} ~ {data.index[-1]}")
        
        return True
    except Exception as e:
        print(f"✗ 데이터 로더 테스트 실패: {e}")
        return False

def test_4_technical_indicators():
    """테스트 4: 기술적 지표"""
    print("\n" + "="*80)
    print("테스트 4: 기술적 지표 계산")
    print("="*80)
    
    try:
        from datetime import datetime
        from scripts.generate_mock_data import generate_mock_market_data
        
        # 샘플 데이터 생성
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 1, 10)
        data = generate_mock_market_data(start_date, end_date, "1h")
        
        indicators = TechnicalIndicators()
        features = indicators.calculate_all_indicators(data)
        
        print(f"✓ 기술적 지표 계산 성공")
        print(f"  - 원본 데이터: {len(data)}개 행")
        print(f"  - 특징 데이터: {len(features)}개 행, {len(features.columns)}개 컬럼")
        print(f"  - 특징 목록: {list(features.columns[:10])}... (총 {len(features.columns)}개)")
        
        return True
    except Exception as e:
        print(f"✗ 기술적 지표 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_5_triage_model():
    """테스트 5: Triage 모델"""
    print("\n" + "="*80)
    print("테스트 5: Triage 모델 로드")
    print("="*80)
    
    try:
        config = Config()
        model_path = config.TRIAGE_MODEL_PATH
        
        if model_path.exists():
            model = TriageModel()
            model.load(model_path)
            print(f"✓ Triage 모델 로드 성공: {model_path}")
            print(f"  - 모델 훈련 여부: {model.is_trained}")
            print(f"  - 레이블 인코더: {list(model.label_encoder.keys()) if hasattr(model, 'label_encoder') else 'N/A'}")
            return True
        else:
            print(f"⚠ Triage 모델 파일이 없습니다: {model_path}")
            print("  다음 명령으로 학습하세요:")
            print("  python scripts/train_triage.py")
            return False
    except Exception as e:
        print(f"✗ Triage 모델 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_6_synthesis_model():
    """테스트 6: Synthesis 모델 (로컬 경로)"""
    print("\n" + "="*80)
    print("테스트 6: Synthesis 모델 (로컬 경로 확인)")
    print("="*80)
    
    try:
        config = SynthesisModelConfig()
        model = SynthesisModel(config)
        
        print(f"✓ SynthesisModel 초기화 성공")
        print(f"  - 모델 경로: {model.config.model_path}")
        print(f"  - HuggingFace 모델: {model.config.model_name}")
        print(f"  - 로드 여부: {model.is_loaded}")
        
        if model.config.model_path:
            path_obj = Path(model.config.model_path)
            if path_obj.exists():
                print(f"✓ 로컬 모델 경로 확인: {path_obj.absolute()}")
                print("  (실제 모델 로딩은 시간이 오래 걸리므로 여기서는 경로만 확인)")
                return True
            else:
                print(f"⚠ 로컬 모델 경로가 존재하지 않습니다: {model.config.model_path}")
                return False
        else:
            print("⚠ 로컬 모델 경로가 설정되지 않았습니다.")
            return False
    except Exception as e:
        print(f"✗ Synthesis 모델 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_7_agent_initialization():
    """테스트 7: TSE 에이전트 초기화"""
    print("\n" + "="*80)
    print("테스트 7: TSE 에이전트 초기화")
    print("="*80)
    
    try:
        config = Config()
        agent = TSEAgent(config)
        
        print(f"✓ TSEAgent 초기화 성공")
        print(f"  - Triage 모델: {'있음' if agent.triage_model is not None else '없음 (나중에 로드)'}")
        print(f"  - Synthesis 모델: {'초기화됨' if agent.synthesis_model is not None else '없음'}")
        print(f"  - Synthesis 모델 경로: {agent.synthesis_model.config.model_path if agent.synthesis_model else 'N/A'}")
        print(f"  - QUBO Converter: {'있음' if agent.qubo_converter is not None else '없음'}")
        print(f"  - QAOA Solver: {'있음' if agent.qaoa_solver is not None else '없음'}")
        
        return True
    except Exception as e:
        print(f"✗ TSE 에이전트 초기화 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """메인 함수"""
    print("\n" + "="*80)
    print("양자-고전 하이브리드 프레임워크 시스템 테스트")
    print("="*80)
    
    results = []
    
    # 각 테스트 실행
    results.append(("설정 확인", test_1_config()))
    results.append(("로컬 모델 경로", test_2_local_model_path()))
    results.append(("데이터 로더", test_3_data_loader()))
    results.append(("기술적 지표", test_4_technical_indicators()))
    results.append(("Triage 모델", test_5_triage_model()))
    results.append(("Synthesis 모델", test_6_synthesis_model()))
    results.append(("TSE 에이전트", test_7_agent_initialization()))
    
    # 결과 요약
    print("\n" + "="*80)
    print("테스트 결과 요약")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 통과" if result else "✗ 실패"
        print(f"{status}: {name}")
    
    print(f"\n총 {total}개 테스트 중 {passed}개 통과 ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 모든 테스트 통과!")
    else:
        print(f"\n⚠ {total - passed}개 테스트 실패. 위의 오류 메시지를 확인하세요.")

if __name__ == "__main__":
    # 환경 변수 설정
    if not os.getenv("SYNTHESIS_MODEL_PATH"):
        os.environ["SYNTHESIS_MODEL_PATH"] = "D:/AI/Quantum/model/InternVL2_8B"
        print("환경 변수 SYNTHESIS_MODEL_PATH를 자동으로 설정했습니다.")
    
    main()

