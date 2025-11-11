"""모의 데이터 생성 스크립트

실제 API 없이 테스트할 수 있도록 모의 데이터를 생성합니다.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.utils.logger import logger


def generate_mock_market_data(
    start_date: datetime,
    end_date: datetime,
    interval: str = "1h"
) -> pd.DataFrame:
    """모의 시세 데이터 생성
    
    Args:
        start_date: 시작 날짜
        end_date: 종료 날짜
        interval: 시간 간격
    
    Returns:
        pd.DataFrame: 모의 OHLCV 데이터
    """
    try:
        logger.info("모의 시세 데이터 생성 중...")
        
        # 시간 범위 생성
        if interval == "1h":
            freq = "1h"
        elif interval == "4h":
            freq = "4h"
        elif interval == "1d":
            freq = "1D"
        else:
            freq = "1h"
        
        dates = pd.date_range(start=start_date, end=end_date, freq=freq)
        n = len(dates)
        
        # 랜덤 워크로 가격 생성
        np.random.seed(42)
        base_price = 50000.0
        returns = np.random.randn(n) * 0.02  # 2% 변동성
        prices = base_price * np.exp(np.cumsum(returns))
        
        # OHLCV 생성
        data = pd.DataFrame(index=dates)
        data['close'] = prices
        
        # High, Low, Open 생성
        data['open'] = data['close'].shift(1).fillna(base_price)
        data['high'] = data[['open', 'close']].max(axis=1) * (1 + np.abs(np.random.randn(n) * 0.01))
        data['low'] = data[['open', 'close']].min(axis=1) * (1 - np.abs(np.random.randn(n) * 0.01))
        data['volume'] = np.random.rand(n) * 1000 + 100
        
        # 첫 행 처리
        data.loc[data.index[0], 'open'] = base_price
        
        logger.info(f"모의 시세 데이터 생성 완료: {len(data)}개 행")
        return data
        
    except Exception as e:
        logger.error(f"모의 데이터 생성 중 오류 발생: {e}")
        raise


def main():
    """메인 함수"""
    try:
        logger.info("모의 데이터 생성 시작")
        
        config = Config()
        config.ensure_directories()
        
        # 날짜 설정
        start_date = datetime.strptime(config.MARKET_START_DATE, "%Y-%m-%d")
        end_date = datetime.strptime(config.MARKET_END_DATE, "%Y-%m-%d")
        
        # 모의 시세 데이터 생성
        market_data = generate_mock_market_data(
            start_date=start_date,
            end_date=end_date,
            interval=config.MARKET_INTERVAL
        )
        
        # 데이터 저장
        market_file = config.MARKET_DATA_DIR / "mock_btcusdt_1h.csv"
        market_data.to_csv(market_file, encoding='utf-8')
        logger.info(f"모의 데이터 저장: {market_file}")
        
        logger.info("모의 데이터 생성 완료")
        
    except Exception as e:
        logger.error(f"모의 데이터 생성 중 오류 발생: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()

