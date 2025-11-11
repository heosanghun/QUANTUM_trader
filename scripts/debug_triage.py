"""Triage 모델 디버깅 스크립트"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.classical_ai.triage.model import TriageModel
from src.classical_ai.triage.indicators import TechnicalIndicators
from src.data_pipeline.loaders import MarketDataLoader
from datetime import datetime
import pandas as pd
import numpy as np

def main():
    config = Config()
    
    # 모델 로드
    print("모델 로드 중...")
    model = TriageModel()
    model_path = config.TRIAGE_MODEL_PATH
    
    if not model_path.exists():
        print(f"모델 파일이 없습니다: {model_path}")
        return
    
    model.load(model_path)
    print(f"모델 로드 완료")
    print(f"  - is_trained: {model.is_trained}")
    print(f"  - model: {model.model is not None}")
    print(f"  - label_encoder: {model.label_encoder}")
    print(f"  - reverse_label_encoder: {model.reverse_label_encoder}")
    print(f"  - feature_names: {hasattr(model, 'feature_names') and model.feature_names is not None}")
    
    # 테스트 데이터 생성 (충분한 데이터)
    print("\n테스트 데이터 생성 중...")
    loader = MarketDataLoader()
    market_data = loader.fetch_ohlcv(
        symbol="BTCUSDT",
        interval="1h",
        start_date=datetime(2023, 1, 1),
        end_date=datetime(2023, 1, 10),  # 더 많은 데이터
        use_mock=True
    )
    
    print(f"데이터: {len(market_data)}개 행")
    
    # 기술적 지표 계산
    print("\n기술적 지표 계산 중...")
    indicators = TechnicalIndicators()
    features_df = indicators.calculate_all_indicators(market_data)
    features = features_df.select_dtypes(include=[np.number]).fillna(0)
    
    print(f"특징: {len(features.columns)}개 컬럼")
    
    # 예측 테스트
    print("\n예측 테스트 중...")
    try:
        # 충분한 데이터 사용
        features_test = features.tail(10)
        print(f"테스트 데이터: {len(features_test)}개 행")
        
        for idx, row in features_test.iterrows():
            features_last = pd.DataFrame([row])
            print(f"\n행 {idx} 예측:")
            
            try:
                predictions, predictions_labels, confidence_scores = model.predict_with_labels(features_last)
                
                print(f"  - predictions: {predictions}")
                print(f"  - predictions_labels: {predictions_labels}")
                print(f"  - confidence_scores: {confidence_scores}")
                print(f"  - 성공!")
                
            except Exception as e:
                print(f"  - 실패: {e}")
                import traceback
                traceback.print_exc()
                break
        
    except Exception as e:
        print(f"예측 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

