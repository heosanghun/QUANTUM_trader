"""전략 생성기

멀티모달 입력을 받아 거래 전략을 생성합니다.
"""

import sys
from pathlib import Path
from typing import Dict, Optional, Union
import numpy as np
import pandas as pd
from PIL import Image

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.classical_ai.synthesis.model import SynthesisModel
from config.model_config import SynthesisModelConfig
from src.utils.logger import logger


class StrategyGenerator:
    """전략 생성기
    
    차트 이미지, 뉴스 텍스트, 온체인 데이터를 입력받아 거래 전략을 생성합니다.
    """
    
    def __init__(self, model: Optional[SynthesisModel] = None):
        """초기화
        
        Args:
            model: Synthesis 모델 (None이면 새로 생성)
        """
        if model is None:
            config = SynthesisModelConfig()
            model = SynthesisModel(config)
            model.load_base_model()
        
        self.model = model
        logger.info("StrategyGenerator 초기화 완료")
    
    def generate_strategy(
        self,
        chart_image: Optional[Union[np.ndarray, Image.Image]] = None,
        news_text: str = "",
        onchain_data: Optional[Dict[str, float]] = None
    ) -> str:
        """거래 전략 생성
        
        Args:
            chart_image: 차트 이미지 (numpy array 또는 PIL Image)
            news_text: 뉴스 텍스트
            onchain_data: 온체인 데이터 딕셔너리
        
        Returns:
            str: 구조화된 전략 텍스트
        """
        try:
            logger.info("전략 생성 시작")
            
            # 프롬프트 구성
            prompt = self._build_prompt(chart_image, news_text, onchain_data)
            
            # 모델로 전략 생성
            strategy = self.model.generate(prompt)
            
            logger.info("전략 생성 완료")
            return strategy
            
        except Exception as e:
            logger.error(f"전략 생성 중 오류 발생: {e}")
            raise
    
    def _build_prompt(
        self,
        chart_image: Optional[Union[np.ndarray, Image.Image]],
        news_text: str,
        onchain_data: Optional[Dict[str, float]]
    ) -> str:
        """프롬프트 구성
        
        Args:
            chart_image: 차트 이미지
            news_text: 뉴스 텍스트
            onchain_data: 온체인 데이터
        
        Returns:
            str: 구성된 프롬프트
        """
        prompt_parts = []
        
        # 시스템 프롬프트
        prompt_parts.append("당신은 암호화폐 거래 전문가입니다. 주어진 정보를 바탕으로 구체적이고 실행 가능한 거래 전략을 생성하세요.")
        prompt_parts.append("")
        
        # 온체인 데이터
        if onchain_data:
            prompt_parts.append("온체인 데이터:")
            for key, value in onchain_data.items():
                prompt_parts.append(f"- {key}: {value:.4f}")
            prompt_parts.append("")
        
        # 뉴스 데이터
        if news_text:
            prompt_parts.append("뉴스 정보:")
            prompt_parts.append(news_text[:500])  # 최대 500자
            prompt_parts.append("")
        
        # 차트 이미지 (이미지가 있으면 언급)
        if chart_image is not None:
            prompt_parts.append("차트 이미지를 분석하여 기술적 패턴을 파악하세요.")
            prompt_parts.append("")
        
        # 전략 생성 요청
        prompt_parts.append("위 정보를 바탕으로 다음 형식으로 거래 전략을 생성하세요:")
        prompt_parts.append("- 시장 상황 분석")
        prompt_parts.append("- 거래 방향 (롱/숏/대기)")
        prompt_parts.append("- 목표가")
        prompt_parts.append("- 손절가")
        prompt_parts.append("- 실행 조건 (예: 향후 12시간 내 2회 분할 매수)")
        prompt_parts.append("")
        prompt_parts.append("전략:")
        
        prompt = "\n".join(prompt_parts)
        return prompt

