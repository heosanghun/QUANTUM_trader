"""데이터 파이프라인 테스트"""

import sys
from pathlib import Path
import unittest
import pandas as pd
import numpy as np
from datetime import datetime

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.data_pipeline.synchronizer import DataSynchronizer
from src.data_pipeline.validators import DataValidator


class TestDataPipeline(unittest.TestCase):
    """데이터 파이프라인 테스트 클래스"""
    
    def setUp(self):
        """테스트 설정"""
        # 샘플 데이터 생성
        dates = pd.date_range('2021-01-01', periods=100, freq='1H')
        self.market_data = pd.DataFrame({
            'open': np.random.randn(100).cumsum() + 50000,
            'high': np.random.randn(100).cumsum() + 51000,
            'low': np.random.randn(100).cumsum() + 49000,
            'close': np.random.randn(100).cumsum() + 50000,
            'volume': np.random.rand(100) * 1000
        }, index=dates)
        
        # high >= low 보장
        self.market_data['high'] = np.maximum(
            self.market_data['high'],
            np.maximum(self.market_data['open'], self.market_data['close'])
        )
        self.market_data['low'] = np.minimum(
            self.market_data['low'],
            np.minimum(self.market_data['open'], self.market_data['close'])
        )
    
    def test_data_synchronizer(self):
        """DataSynchronizer 테스트"""
        synchronizer = DataSynchronizer()
        result = synchronizer.synchronize(self.market_data)
        
        self.assertFalse(result.empty)
        self.assertIn('open', result.columns)
        self.assertIn('close', result.columns)
    
    def test_data_validator(self):
        """DataValidator 테스트"""
        validator = DataValidator()
        
        # OHLCV 검증
        ohlcv_result = validator.validate_ohlcv(self.market_data)
        self.assertTrue(ohlcv_result['is_valid'])
        
        # 시계열 검증
        ts_result = validator.validate_timeseries(self.market_data)
        self.assertTrue(ts_result['is_valid'])


if __name__ == '__main__':
    unittest.main()

