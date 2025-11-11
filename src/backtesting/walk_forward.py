"""Walk-Forward 교차 검증 모듈

시간 순서를 고려한 Walk-Forward 교차 검증을 구현합니다.
"""

import sys
from pathlib import Path
from typing import Iterator, Tuple, Optional
import pandas as pd
from datetime import datetime, timedelta

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.utils.logger import logger


class WalkForwardValidator:
    """Walk-Forward 교차 검증 클래스
    
    논문 4.3절을 참조하여 Walk-Forward 교차 검증을 구현합니다.
    """
    
    def __init__(
        self,
        train_days: Optional[int] = None,
        test_days: Optional[int] = None,
        step_days: Optional[int] = None
    ):
        """초기화
        
        Args:
            train_days: 학습 기간 (일)
            test_days: 테스트 기간 (일)
            step_days: 이동 간격 (일)
        """
        self.train_days = train_days or Config.WALK_FORWARD_TRAIN_DAYS
        self.test_days = test_days or Config.WALK_FORWARD_TEST_DAYS
        self.step_days = step_days or Config.WALK_FORWARD_STEP_DAYS
        
        logger.info(
            f"WalkForwardValidator 초기화: "
            f"학습={self.train_days}일, 테스트={self.test_days}일, 이동={self.step_days}일"
        )
    
    def split_data(
        self,
        data: pd.DataFrame
    ) -> Iterator[Tuple[pd.DataFrame, pd.DataFrame]]:
        """데이터를 학습/테스트 세트로 분할
        
        Args:
            data: 전체 데이터프레임 (DatetimeIndex 필요)
        
        Yields:
            tuple: (train_data, test_data)
        """
        try:
            if not isinstance(data.index, pd.DatetimeIndex):
                raise ValueError("인덱스가 DatetimeIndex가 아닙니다.")
            
            # 데이터 정렬
            data = data.sort_index()
            
            # 시작 날짜
            start_date = data.index[0]
            end_date = data.index[-1]
            
            current_date = start_date
            
            while current_date + pd.Timedelta(days=self.train_days + self.test_days) <= end_date:
                # 학습 기간
                train_start = current_date
                train_end = train_start + pd.Timedelta(days=self.train_days)
                
                # 테스트 기간
                test_start = train_end
                test_end = test_start + pd.Timedelta(days=self.test_days)
                
                # 데이터 분할
                train_data = data[(data.index >= train_start) & (data.index < train_end)]
                test_data = data[(data.index >= test_start) & (data.index < test_end)]
                
                if len(train_data) > 0 and len(test_data) > 0:
                    logger.info(
                        f"분할: 학습={train_start.date()}~{train_end.date()}, "
                        f"테스트={test_start.date()}~{test_end.date()}"
                    )
                    yield train_data, test_data
                
                # 다음 기간으로 이동
                current_date += pd.Timedelta(days=self.step_days)
                
        except Exception as e:
            logger.error(f"데이터 분할 중 오류 발생: {e}")
            raise

