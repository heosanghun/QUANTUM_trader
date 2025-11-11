"""Synthesis 계층 모델

LVLM을 사용하여 거래 전략을 생성합니다.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any
import torch

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from config.model_config import SynthesisModelConfig
from src.utils.logger import logger


class SynthesisModel:
    """Strategic Synthesis 계층 모델
    
    LVLM을 사용하여 거래 전략을 생성합니다.
    InternVL2-Llama3-8B 모델을 사용하며, QLoRA로 파인튜닝할 수 있습니다.
    """
    
    def __init__(self, config: Optional[SynthesisModelConfig] = None):
        """초기화 및 모델 로드
        
        Args:
            config: Synthesis 모델 설정 (None이면 기본값 사용)
        """
        if config is None:
            config = SynthesisModelConfig()
        
        self.config = config
        self.model = None
        self.tokenizer = None
        self.processor = None
        self.is_loaded = False
        
        logger.info("SynthesisModel 초기화 완료")
    
    def load_base_model(self) -> None:
        """베이스 모델 로드
        
        InternVL2-Llama3-8B 모델을 로드합니다.
        로컬 경로가 있으면 우선 사용하고, 없으면 HuggingFace에서 다운로드합니다.
        """
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer, AutoProcessor
            from pathlib import Path
            
            # 모델 경로 결정: 로컬 경로 우선, 없으면 HuggingFace
            model_path = None
            if self.config.model_path:
                # 환경 변수에서도 확인
                import os
                env_model_path = os.getenv("SYNTHESIS_MODEL_PATH")
                model_path = env_model_path or self.config.model_path
                
                # 경로 확인
                model_path_obj = Path(model_path)
                if model_path_obj.exists() and model_path_obj.is_dir():
                    logger.info(f"로컬 모델 경로 사용: {model_path}")
                    model_path = str(model_path_obj.absolute())
                else:
                    logger.warning(f"로컬 모델 경로가 존재하지 않습니다: {model_path}. HuggingFace에서 다운로드합니다.")
                    model_path = None
            
            # 최종 모델 경로 결정
            if model_path:
                load_path = model_path
                logger.info(f"베이스 모델 로드 시작 (로컬): {load_path}")
            else:
                load_path = self.config.model_name
                logger.info(f"베이스 모델 로드 시작 (HuggingFace): {load_path}")
            
            # 토크나이저 로드
            self.tokenizer = AutoTokenizer.from_pretrained(
                load_path,
                trust_remote_code=True,
                local_files_only=(model_path is not None)
            )
            
            # 프로세서 로드 (비전-언어 모델용)
            try:
                self.processor = AutoProcessor.from_pretrained(
                    load_path,
                    trust_remote_code=True,
                    local_files_only=(model_path is not None)
                )
            except Exception as e:
                logger.warning(f"프로세서를 로드할 수 없습니다: {e}. 텍스트만 사용합니다.")
                self.processor = None
            
            # 모델 로드
            torch_dtype = getattr(torch, self.config.torch_dtype, torch.float16)
            self.model = AutoModelForCausalLM.from_pretrained(
                load_path,
                torch_dtype=torch_dtype,
                device_map=self.config.device_map,
                trust_remote_code=True,
                local_files_only=(model_path is not None)
            )
            
            self.is_loaded = True
            logger.info("베이스 모델 로드 완료")
            
        except Exception as e:
            logger.error(f"베이스 모델 로드 실패: {e}")
            raise
    
    def load_adapter(self, adapter_path: Path) -> None:
        """QLoRA 어댑터 로드
        
        Args:
            adapter_path: 어댑터 경로
        """
        try:
            if not self.is_loaded:
                self.load_base_model()
            
            logger.info(f"QLoRA 어댑터 로드 시작: {adapter_path}")
            
            from peft import PeftModel
            
            self.model = PeftModel.from_pretrained(
                self.model,
                str(adapter_path),
                torch_dtype=torch.float16
            )
            
            logger.info("QLoRA 어댑터 로드 완료")
            
        except Exception as e:
            logger.error(f"QLoRA 어댑터 로드 실패: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None
    ) -> str:
        """텍스트 생성
        
        Args:
            prompt: 입력 프롬프트
            max_new_tokens: 최대 생성 토큰 수
            temperature: 온도 파라미터
            top_p: Top-p 샘플링 파라미터
        
        Returns:
            str: 생성된 텍스트
        """
        if not self.is_loaded:
            self.load_base_model()
        
        try:
            max_new_tokens = max_new_tokens or self.config.max_new_tokens
            temperature = temperature or self.config.temperature
            top_p = top_p or self.config.top_p
            
            # 토큰화
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            # 생성
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    do_sample=self.config.do_sample,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # 디코딩
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 프롬프트 제거
            generated_text = generated_text[len(prompt):].strip()
            
            return generated_text
            
        except Exception as e:
            logger.error(f"텍스트 생성 중 오류 발생: {e}")
            raise

