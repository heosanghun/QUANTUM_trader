"""양자 컴퓨팅 설정 파일

IBM Quantum Platform 및 양자 알고리즘 관련 설정을 관리합니다.
"""

from dataclasses import dataclass
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class IBMQuantumConfig:
    """IBM Quantum Platform 설정"""
    
    # API 토큰
    api_token: str = os.getenv("IBM_QUANTUM_API_TOKEN", "")
    
    # 백엔드 설정
    backend_name: str = os.getenv("IBM_QUANTUM_BACKEND", "ibm_brisbane")
    use_simulator: bool = os.getenv("USE_SIMULATOR", "true").lower() == "true"
    
    # 사용 가능한 백엔드 목록
    available_backends: list = None
    
    def __post_init__(self):
        """초기화 후 처리"""
        if self.available_backends is None:
            self.available_backends = [
                "ibm_brisbane",  # 127-qubit
                "ibm_torino",    # 133-qubit
                "ibm_fez",       # 156-qubit
                "ibm_marrakesh", # 156-qubit
            ]


@dataclass
class QAOAConfig:
    """QAOA 알고리즘 설정"""
    
    # 기본 설정
    reps: int = int(os.getenv("QAOA_REPS", "2"))
    shots: int = int(os.getenv("QAOA_SHOTS", "1000"))
    
    # 초기 파라미터
    initial_gamma: float = 3.14159  # π
    initial_beta: float = 1.5708    # π/2
    
    # 최적화 설정
    optimizer_method: str = "COBYLA"
    optimizer_tol: float = 1e-2
    optimizer_maxiter: int = 100
    
    # 오류 완화
    resilience_level: int = 1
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


@dataclass
class QUBOConfig:
    """QUBO 모델링 설정"""
    
    # 페널티 계수
    penalty_coefficient: float = 1000.0
    
    # 제약 조건 가중치
    trade_count_weight: float = 1.0
    budget_weight: float = 1.0
    time_constraint_weight: float = 1.0
    
    # 리스크 회피 계수
    risk_aversion_lambda: float = 0.5

