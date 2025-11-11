"""데이터 전처리 모듈

데이터 정규화, 스케일링 등의 전처리 기능을 제공합니다.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


class DataPreprocessor:
    """데이터 전처리 클래스"""
    
    def __init__(self, scaler_type: str = "standard"):
        """초기화
        
        Args:
            scaler_type: 스케일러 타입 ('standard' 또는 'minmax')
        """
        if scaler_type == "standard":
            self.scaler = StandardScaler()
        elif scaler_type == "minmax":
            self.scaler = MinMaxScaler()
        else:
            raise ValueError(f"지원하지 않는 scaler_type: {scaler_type}")
        
        self.scaler_type = scaler_type
        self.is_fitted = False
    
    def fit(self, data: pd.DataFrame, columns: Optional[list] = None) -> None:
        """스케일러 학습
        
        Args:
            data: 학습할 데이터프레임
            columns: 스케일링할 컬럼 리스트 (None이면 모든 수치형 컬럼)
        """
        if columns is None:
            columns = data.select_dtypes(include=[np.number]).columns.tolist()
        
        self.scaler.fit(data[columns])
        self.is_fitted = True
        logger.info(f"스케일러 학습 완료: {len(columns)}개 컬럼")
    
    def transform(self, data: pd.DataFrame, columns: Optional[list] = None) -> pd.DataFrame:
        """데이터 변환
        
        Args:
            data: 변환할 데이터프레임
            columns: 스케일링할 컬럼 리스트
        
        Returns:
            pd.DataFrame: 변환된 데이터프레임
        """
        if not self.is_fitted:
            raise ValueError("스케일러가 학습되지 않았습니다. fit()을 먼저 호출하세요.")
        
        df = data.copy()
        
        if columns is None:
            columns = data.select_dtypes(include=[np.number]).columns.tolist()
        
        df[columns] = self.scaler.transform(df[columns])
        return df
    
    def fit_transform(self, data: pd.DataFrame, columns: Optional[list] = None) -> pd.DataFrame:
        """학습 및 변환
        
        Args:
            data: 학습 및 변환할 데이터프레임
            columns: 스케일링할 컬럼 리스트
        
        Returns:
            pd.DataFrame: 변환된 데이터프레임
        """
        self.fit(data, columns)
        return self.transform(data, columns)

