"""데이터 검증 모듈

데이터의 유효성을 검증하는 모듈입니다.
"""

import sys
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


class DataValidator:
    """데이터 검증 클래스"""
    
    @staticmethod
    def validate_ohlcv(data: pd.DataFrame) -> Dict[str, Any]:
        """OHLCV 데이터 검증
        
        Args:
            data: 검증할 데이터프레임
        
        Returns:
            dict: 검증 결과
        """
        results = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # 필수 컬럼 체크
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        if missing_columns:
            results['is_valid'] = False
            results['errors'].append(f"필수 컬럼 누락: {missing_columns}")
        
        # 가격 데이터 유효성
        for col in ['open', 'high', 'low', 'close']:
            if col in data.columns:
                if (data[col] <= 0).any():
                    results['warnings'].append(f"{col}에 0 이하 값이 있습니다.")
                if data[col].isna().any():
                    results['warnings'].append(f"{col}에 결측치가 있습니다.")
        
        # high >= low 체크
        if 'high' in data.columns and 'low' in data.columns:
            invalid_rows = (data['high'] < data['low']).sum()
            if invalid_rows > 0:
                results['is_valid'] = False
                results['errors'].append(f"high < low인 행이 {invalid_rows}개 있습니다.")
        
        # high >= close >= low 체크
        if all(col in data.columns for col in ['high', 'low', 'close']):
            invalid_high = (data['close'] > data['high']).sum()
            invalid_low = (data['close'] < data['low']).sum()
            if invalid_high > 0 or invalid_low > 0:
                results['is_valid'] = False
                results['errors'].append(
                    f"close가 범위를 벗어난 행: high={invalid_high}, low={invalid_low}"
                )
        
        return results
    
    @staticmethod
    def validate_timeseries(data: pd.DataFrame) -> Dict[str, Any]:
        """시계열 데이터 검증
        
        Args:
            data: 검증할 데이터프레임
        
        Returns:
            dict: 검증 결과
        """
        results = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # 인덱스가 DatetimeIndex인지 확인
        if not isinstance(data.index, pd.DatetimeIndex):
            results['is_valid'] = False
            results['errors'].append("인덱스가 DatetimeIndex가 아닙니다.")
        
        # 시간 순서 확인
        if not data.index.is_monotonic_increasing:
            results['warnings'].append("인덱스가 시간 순서대로 정렬되지 않았습니다.")
        
        # 중복 인덱스 확인
        if data.index.duplicated().any():
            duplicate_count = data.index.duplicated().sum()
            results['warnings'].append(f"중복 인덱스가 {duplicate_count}개 있습니다.")
        
        # 시간 간격 확인
        if len(data) > 1:
            time_diffs = data.index.to_series().diff().dropna()
            if time_diffs.nunique() > 1:
                results['warnings'].append("시간 간격이 일정하지 않습니다.")
        
        return results

