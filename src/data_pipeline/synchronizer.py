"""데이터 동기화 및 전처리 모듈

여러 데이터 소스를 타임스탬프 기준으로 병합하고 전처리합니다.
"""

import sys
from pathlib import Path
from typing import Dict, Optional
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


class DataSynchronizer:
    """데이터 동기화 및 전처리
    
    시세, 뉴스, 온체인 데이터를 타임스탬프 기준으로 병합하고 전처리합니다.
    """
    
    def __init__(self, resample_freq: str = "1H"):
        """초기화
        
        Args:
            resample_freq: 리샘플링 주기 (기본값: '1H' - 1시간)
        """
        self.resample_freq = resample_freq
    
    def synchronize(
        self,
        market_data: pd.DataFrame,
        news_data: Optional[pd.DataFrame] = None,
        onchain_data: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """모든 데이터를 타임스탬프 기준으로 병합
        
        Args:
            market_data: 시세 데이터프레임 (필수)
            news_data: 뉴스 데이터프레임 (선택)
            onchain_data: 온체인 데이터프레임 (선택)
        
        Returns:
            pd.DataFrame: 병합된 데이터프레임
        """
        try:
            logger.info("데이터 동기화 시작")
            
            # 시세 데이터를 기준으로 병합
            if market_data.empty:
                raise ValueError("시세 데이터가 비어있습니다.")
            
            # 시세 데이터를 지정된 주기로 리샘플링
            # 'H' -> 'h'로 변경 (pandas 경고 해결)
            resample_freq = self.resample_freq.replace('H', 'h')
            df = market_data.resample(resample_freq).agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            })
            
            # 뉴스 데이터 병합
            if news_data is not None and not news_data.empty:
                # 뉴스 데이터를 시간별로 집계
                news_agg = news_data.resample(self.resample_freq).agg({
                    'title': lambda x: ' | '.join(x.astype(str)) if len(x) > 0 else '',
                    'description': lambda x: ' | '.join(x.astype(str)) if len(x) > 0 else '',
                    'content': lambda x: ' | '.join(x.astype(str)) if len(x) > 0 else '',
                })
                news_agg.columns = ['news_title', 'news_description', 'news_content']
                news_agg['news_count'] = news_data.resample(self.resample_freq).size()
                
                df = df.join(news_agg, how='left')
                logger.info("뉴스 데이터 병합 완료")
            
            # 온체인 데이터 병합
            if onchain_data is not None and not onchain_data.empty:
                # 온체인 데이터를 지정된 주기로 리샘플링 (평균값 사용)
                onchain_resampled = onchain_data.resample(self.resample_freq).mean()
                df = df.join(onchain_resampled, how='left')
                logger.info("온체인 데이터 병합 완료")
            
            # 결측치 처리
            df = self.handle_missing_values(df)
            
            # 데이터 검증
            if not self.validate_data(df):
                raise ValueError("데이터 검증 실패")
            
            logger.info(f"데이터 동기화 완료: {len(df)}개 행, {len(df.columns)}개 컬럼")
            return df
            
        except Exception as e:
            logger.error(f"데이터 동기화 중 오류 발생: {e}")
            raise
    
    def handle_missing_values(self, data: pd.DataFrame) -> pd.DataFrame:
        """결측치 처리
        
        Args:
            data: 처리할 데이터프레임
        
        Returns:
            pd.DataFrame: 결측치가 처리된 데이터프레임
        """
        try:
            logger.info("결측치 처리 시작")
            
            df = data.copy()
            
            # 시세 데이터는 전진 채움(forward fill) 후 후진 채움(backward fill)
            price_columns = ['open', 'high', 'low', 'close']
            for col in price_columns:
                if col in df.columns:
                    df[col] = df[col].ffill().bfill()
            
            # 거래량은 0으로 채움
            if 'volume' in df.columns:
                df['volume'] = df['volume'].fillna(0)
            
            # 뉴스 데이터는 빈 문자열로 채움
            news_columns = [col for col in df.columns if col.startswith('news_')]
            for col in news_columns:
                if col in df.columns:
                    df[col] = df[col].fillna('')
            
            # 온체인 데이터는 선형 보간
            onchain_columns = [col for col in df.columns 
                             if col not in price_columns + ['volume'] + news_columns]
            for col in onchain_columns:
                if col in df.columns:
                    df[col] = df[col].interpolate(method='linear', limit_direction='both')
            
            # 여전히 결측치가 있으면 0으로 채움
            df = df.fillna(0)
            
            logger.info("결측치 처리 완료")
            return df
            
        except Exception as e:
            logger.error(f"결측치 처리 중 오류 발생: {e}")
            raise
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """데이터 검증
        
        Args:
            data: 검증할 데이터프레임
        
        Returns:
            bool: 검증 통과 여부
        """
        try:
            # 빈 데이터프레임 체크
            if data.empty:
                logger.error("데이터프레임이 비어있습니다.")
                return False
            
            # 필수 컬럼 체크
            required_columns = ['open', 'high', 'low', 'close', 'volume']
            missing_columns = [col for col in required_columns if col not in data.columns]
            if missing_columns:
                logger.error(f"필수 컬럼이 없습니다: {missing_columns}")
                return False
            
            # 가격 데이터 유효성 체크
            price_columns = ['open', 'high', 'low', 'close']
            for col in price_columns:
                if (data[col] <= 0).any():
                    logger.warning(f"{col}에 0 이하 값이 있습니다.")
                if data[col].isna().any():
                    logger.warning(f"{col}에 결측치가 있습니다.")
            
            # high >= low 체크
            if (data['high'] < data['low']).any():
                logger.error("high가 low보다 작은 값이 있습니다.")
                return False
            
            # high >= close >= low 체크
            if (data['close'] > data['high']).any() or (data['close'] < data['low']).any():
                logger.error("close가 high/low 범위를 벗어난 값이 있습니다.")
                return False
            
            logger.info("데이터 검증 통과")
            return True
            
        except Exception as e:
            logger.error(f"데이터 검증 중 오류 발생: {e}")
            return False

