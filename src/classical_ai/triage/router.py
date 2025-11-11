"""동적 라우팅 로직

신뢰도 점수에 따라 Triage 계층에서 직접 실행할지 Synthesis 계층으로 전달할지 결정합니다.
"""

import sys
from pathlib import Path
from typing import Tuple, Optional

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.utils.logger import logger


class DynamicRouter:
    """동적 라우팅 로직
    
    신뢰도 점수에 따라 의사결정을 라우팅합니다.
    """
    
    def __init__(self, confidence_threshold: Optional[float] = None):
        """초기화
        
        Args:
            confidence_threshold: 신뢰도 임계값 (None이면 Config에서 가져옴)
        """
        if confidence_threshold is None:
            confidence_threshold = Config.TRIAGE_CONFIDENCE_THRESHOLD
        
        self.threshold = confidence_threshold
        logger.info(f"DynamicRouter 초기화 완료 (임계값: {self.threshold})")
    
    def route(
        self,
        prediction: int,
        confidence: float
    ) -> Tuple[bool, str]:
        """라우팅 결정
        
        Args:
            prediction: 예측된 레이블 인덱스
            confidence: 신뢰도 점수 (0~1)
        
        Returns:
            tuple: (should_execute_directly, reason)
                - should_execute_directly: True면 직접 실행, False면 Synthesis 계층으로 전달
                - reason: 라우팅 이유
        """
        if confidence >= self.threshold:
            reason = f"high_confidence_{confidence:.3f}"
            logger.debug(f"높은 신뢰도로 직접 실행: {confidence:.3f} >= {self.threshold}")
            return True, reason
        else:
            reason = f"low_confidence_{confidence:.3f}_needs_synthesis"
            logger.debug(f"낮은 신뢰도로 Synthesis 계층으로 전달: {confidence:.3f} < {self.threshold}")
            return False, reason
    
    def get_statistics(self) -> dict:
        """라우팅 통계 반환
        
        Returns:
            dict: 통계 정보
        """
        return {
            'confidence_threshold': self.threshold
        }

