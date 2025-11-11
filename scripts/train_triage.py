"""Triage 모델 학습 스크립트"""

import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.data_pipeline.loaders import MarketDataLoader
from src.data_pipeline.synchronizer import DataSynchronizer
from src.classical_ai.triage import TechnicalIndicators, TriageModel
from src.utils.logger import logger
import pandas as pd
import numpy as np
from datetime import datetime


def create_labels(data: pd.DataFrame) -> pd.Series:
    """시장 국면 레이블 생성
    
    Args:
        data: OHLCV 데이터프레임
    
    Returns:
        pd.Series: 레이블 ('상승', '하락', '횡보')
    """
    # 미래 24시간 수익률 계산
    future_returns = data['close'].shift(-24) / data['close'] - 1
    
    # 레이블 생성
    labels = pd.Series('횡보', index=data.index)
    labels[future_returns > 0.02] = '상승'  # 2% 이상 상승
    labels[future_returns < -0.02] = '하락'  # 2% 이상 하락
    
    return labels


def main():
    """메인 함수"""
    try:
        logger.info("Triage 모델 학습 시작")
        
        config = Config()
        config.ensure_directories()
        
        # 데이터 로드
        logger.info("데이터 로드 중...")
        loader = MarketDataLoader()
        
        start_date = datetime.strptime(config.MARKET_START_DATE, "%Y-%m-%d")
        end_date = datetime.strptime(config.MARKET_END_DATE, "%Y-%m-%d")
        
        # API 키가 없으면 모의 데이터 사용
        use_mock = not (config.BINANCE_API_KEY and config.BINANCE_API_SECRET)
        market_data = loader.fetch_ohlcv(
            symbol=config.MARKET_SYMBOL,
            interval=config.MARKET_INTERVAL,
            start_date=start_date,
            end_date=end_date,
            use_mock=use_mock
        )
        
        if market_data.empty:
            logger.error("데이터가 없습니다.")
            return
        
        # 기술적 지표 계산
        logger.info("기술적 지표 계산 중...")
        indicators = TechnicalIndicators()
        features_df = indicators.calculate_all_indicators(market_data)
        
        # 레이블 생성
        logger.info("레이블 생성 중...")
        labels = create_labels(market_data)
        
        # 데이터 정리
        valid_idx = features_df.index.intersection(labels.index)
        features_df = features_df.loc[valid_idx]
        labels = labels.loc[valid_idx]
        
        # 결측치 제거
        features_df = features_df.fillna(0)
        labels = labels.dropna()
        
        valid_idx = features_df.index.intersection(labels.index)
        features_df = features_df.loc[valid_idx]
        labels = labels.loc[valid_idx]
        
        # 특징 선택 (수치형 컬럼만)
        X = features_df.select_dtypes(include=[np.number])
        y = labels
        
        logger.info(f"학습 데이터: {len(X)}개 행, {len(X.columns)}개 특징")
        
        # 모델 학습
        logger.info("모델 학습 중...")
        model = TriageModel()
        results = model.train(X, y, validation_split=0.2)
        
        logger.info(f"학습 결과: {results}")
        
        # 모델 저장
        logger.info("모델 저장 중...")
        model.save(config.TRIAGE_MODEL_PATH)
        
        logger.info("Triage 모델 학습 완료")
        
    except Exception as e:
        logger.error(f"학습 중 오류 발생: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()

