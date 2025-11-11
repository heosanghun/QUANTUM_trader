"""모델별 설정 파일

각 모델(Triage, Synthesis)의 하이퍼파라미터를 관리합니다.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import os


@dataclass
class TriageModelConfig:
    """Triage 모델 설정"""
    
    # XGBoost 하이퍼파라미터
    n_estimators: int = 100
    max_depth: int = 6
    learning_rate: float = 0.1
    subsample: float = 0.8
    colsample_bytree: float = 0.8
    min_child_weight: int = 1
    gamma: float = 0.0
    reg_alpha: float = 0.0
    reg_lambda: float = 1.0
    
    # 학습 설정
    validation_split: float = 0.2
    early_stopping_rounds: int = 10
    random_state: int = 42
    
    # 시장 국면 레이블
    market_regimes: List[str] = field(default_factory=lambda: ["상승", "하락", "횡보"])
    
    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리로 변환"""
        return {
            "n_estimators": self.n_estimators,
            "max_depth": self.max_depth,
            "learning_rate": self.learning_rate,
            "subsample": self.subsample,
            "colsample_bytree": self.colsample_bytree,
            "min_child_weight": self.min_child_weight,
            "gamma": self.gamma,
            "reg_alpha": self.reg_alpha,
            "reg_lambda": self.reg_lambda,
        }


@dataclass
class SynthesisModelConfig:
    """Synthesis 모델 설정"""
    
    # LVLM 모델 설정
    # 로컬 경로가 있으면 우선 사용, 없으면 HuggingFace에서 다운로드
    model_path: Optional[str] = field(default_factory=lambda: os.getenv("SYNTHESIS_MODEL_PATH", None))  # 로컬 모델 경로 (환경 변수 또는 설정값)
    model_name: str = "OpenGVLab/InternVL2-8B"  # HuggingFace 모델 이름 (로컬 경로가 없을 때 사용)
    torch_dtype: str = "float16"  # 메모리 절약
    device_map: str = "auto"
    
    # QLoRA 설정
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.1
    target_modules: Optional[List[str]] = None  # None이면 자동 선택
    
    # 파인튜닝 설정
    batch_size: int = 4
    gradient_accumulation_steps: int = 4
    learning_rate: float = 2e-4
    num_epochs: int = 3
    warmup_steps: int = 100
    max_length: int = 2048
    
    # 전략 생성 설정
    max_new_tokens: int = 512
    temperature: float = 0.7
    top_p: float = 0.9
    do_sample: bool = True
    
    # 벡터화 설정
    vectorizer_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_dim: int = 384
    
    def __post_init__(self):
        """초기화 후 처리"""
        if self.target_modules is None:
            # InternVL2 모델의 기본 타겟 모듈
            self.target_modules = [
                "q_proj",
                "k_proj",
                "v_proj",
                "o_proj",
                "gate_proj",
                "up_proj",
                "down_proj",
            ]


@dataclass
class QuantumOptimizerConfig:
    """양자 최적화 설정"""
    
    # QAOA 설정
    reps: int = 2
    shots: int = 1000
    optimization_level: int = 3
    
    # 최적화 알고리즘
    optimizer_method: str = "COBYLA"  # COBYLA, SPSA, L-BFGS-B
    optimizer_tol: float = 1e-2
    optimizer_maxiter: int = 100
    
    # 오류 완화
    use_dynamical_decoupling: bool = True
    dynamical_decoupling_sequence: str = "XY4"
    use_twirling: bool = True
    twirling_randomizations: str = "auto"
    
    # CVaR 설정
    use_cvar: bool = True
    cvar_alpha: float = 0.1
    
    # SWAP 전략
    use_swap_strategy: bool = True
    use_sat_mapping: bool = True
    sat_timeout: int = 60

