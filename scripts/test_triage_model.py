"""Triage 모델 테스트 스크립트"""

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
    print(f"  - label_encoder: {model.label_encoder}")
    print(f"  - reverse_label_encoder: {model.reverse_label_encoder}")
    
    # 테스트 데이터 생성
    print("\n테스트 데이터 생성 중...")
    loader = MarketDataLoader()
    market_data = loader.fetch_ohlcv(
        symbol="BTCUSDT",
        interval="1h",
        start_date=datetime(2023, 1, 1),
        end_date=datetime(2023, 1, 2),
        use_mock=True
    )
    
    # 기술적 지표 계산
    indicators = TechnicalIndicators()
    features_df = indicators.calculate_all_indicators(market_data)
    features = features_df.select_dtypes(include=[np.number]).fillna(0)
    
    # 예측 테스트
    print("\n예측 테스트 중...")
    try:
        features_last = features.iloc[[-1]]
        print(f"입력 특징: {len(features_last.columns)}개")
        
        predictions, predictions_labels, confidence_scores = model.predict_with_labels(features_last)
        
        print(f"예측 성공!")
        print(f"  - predictions: {predictions}")
        print(f"  - predictions_labels: {predictions_labels}")
        print(f"  - confidence_scores: {confidence_scores}")
        
    except Exception as e:
        print(f"예측 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

