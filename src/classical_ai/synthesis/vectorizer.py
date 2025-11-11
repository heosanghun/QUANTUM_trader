"""전략 벡터화 모듈

전략 텍스트를 벡터로 변환합니다.
"""

import sys
from pathlib import Path
from typing import Optional
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None
    raise ImportError("sentence-transformers가 설치되지 않았습니다. pip install sentence-transformers")

from config.model_config import SynthesisModelConfig
from src.utils.logger import logger


class StrategyVectorizer:
    """전략 벡터화 클래스
    
    Sentence-BERT를 사용하여 전략 텍스트를 벡터로 변환합니다.
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """초기화
        
        Args:
            model_name: Sentence-BERT 모델명 (None이면 기본값 사용)
        """
        if SentenceTransformer is None:
            raise ImportError("sentence-transformers가 설치되지 않았습니다.")
        
        if model_name is None:
            config = SynthesisModelConfig()
            model_name = config.vectorizer_model
        
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.vector_dim = self.model.get_sentence_embedding_dimension()
        
        logger.info(f"StrategyVectorizer 초기화 완료: {model_name} (차원: {self.vector_dim})")
    
    def vectorize(self, strategy_text: str) -> np.ndarray:
        """전략 텍스트를 벡터로 변환
        
        Args:
            strategy_text: 전략 텍스트
        
        Returns:
            np.ndarray: 벡터 (차원: vector_dim)
        """
        try:
            vector = self.model.encode(strategy_text, convert_to_numpy=True)
            return vector
        except Exception as e:
            logger.error(f"벡터화 중 오류 발생: {e}")
            raise
    
    def vectorize_batch(self, strategy_texts: list) -> np.ndarray:
        """여러 전략 텍스트를 벡터로 변환
        
        Args:
            strategy_texts: 전략 텍스트 리스트
        
        Returns:
            np.ndarray: 벡터 배열 (shape: [n_texts, vector_dim])
        """
        try:
            vectors = self.model.encode(strategy_texts, convert_to_numpy=True)
            return vectors
        except Exception as e:
            logger.error(f"배치 벡터화 중 오류 발생: {e}")
            raise

