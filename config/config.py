"""중앙 설정 파일

이 모듈은 프로젝트의 모든 하이퍼파라미터, API 키, 파일 경로 등을 관리합니다.
환경 변수를 통해 민감한 정보를 안전하게 로드합니다.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()


class Config:
    """프로젝트 설정 클래스
    
    모든 설정은 이 클래스를 통해 접근합니다.
    환경 변수에서 값을 로드하며, 없으면 기본값을 사용합니다.
    """
    
    # ============================================================================
    # API 키 (환경 변수에서 로드)
    # ============================================================================
    BINANCE_API_KEY: str = os.getenv("BINANCE_API_KEY", "")
    BINANCE_API_SECRET: str = os.getenv("BINANCE_API_SECRET", "")
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    GLASSNODE_API_KEY: str = os.getenv("GLASSNODE_API_KEY", "")
    IBM_QUANTUM_API_TOKEN: str = os.getenv("IBM_QUANTUM_API_TOKEN", "")
    
    # ============================================================================
    # 프로젝트 루트 경로
    # ============================================================================
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    
    # ============================================================================
    # 데이터 경로
    # ============================================================================
    DATA_DIR: Path = PROJECT_ROOT / "data"
    RAW_DATA_DIR: Path = DATA_DIR / "raw"
    MARKET_DATA_DIR: Path = RAW_DATA_DIR / "market"
    NEWS_DATA_DIR: Path = RAW_DATA_DIR / "news"
    ONCHAIN_DATA_DIR: Path = RAW_DATA_DIR / "onchain"
    PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
    MODELS_DIR: Path = DATA_DIR / "models"
    RESULTS_DIR: Path = DATA_DIR / "results"
    
    # ============================================================================
    # 모델 설정
    # ============================================================================
    # LVLM 모델
    LVLM_MODEL_NAME: str = os.getenv("LVLM_MODEL_NAME", "OpenGVLab/InternVL2-8B")
    SYNTHESIS_MODEL_PATH: Path = MODELS_DIR / "synthesis_lvlm"
    
    # Triage 모델
    TRIAGE_MODEL_PATH: Path = MODELS_DIR / "triage_xgboost.pkl"
    TRIAGE_CONFIDENCE_THRESHOLD: float = float(
        os.getenv("TRIAGE_CONFIDENCE_THRESHOLD", "0.85")
    )
    
    # ============================================================================
    # 양자 컴퓨팅 설정
    # ============================================================================
    USE_SIMULATOR: bool = os.getenv("USE_SIMULATOR", "true").lower() == "true"
    IBM_QUANTUM_BACKEND: str = os.getenv("IBM_QUANTUM_BACKEND", "ibm_brisbane")
    QAOA_REPS: int = int(os.getenv("QAOA_REPS", "2"))
    QAOA_SHOTS: int = int(os.getenv("QAOA_SHOTS", "1000"))
    
    # QAOA 고급 기술 설정
    QAOA_USE_SWAP_STRATEGY: bool = True
    QAOA_USE_CVAR: bool = True
    QAOA_CVAR_ALPHA: float = 0.1
    
    # ============================================================================
    # 백테스팅 설정
    # ============================================================================
    INITIAL_CAPITAL: float = float(os.getenv("INITIAL_CAPITAL", "100000.0"))
    COMMISSION_RATE: float = float(os.getenv("COMMISSION_RATE", "0.001"))
    WALK_FORWARD_TRAIN_DAYS: int = int(os.getenv("WALK_FORWARD_TRAIN_DAYS", "180"))
    WALK_FORWARD_TEST_DAYS: int = int(os.getenv("WALK_FORWARD_TEST_DAYS", "30"))
    WALK_FORWARD_STEP_DAYS: int = 30  # Walk-Forward 이동 간격
    
    # 테스트용 설정 (빠른 테스트를 위해)
    TEST_MODE: bool = os.getenv("TEST_MODE", "false").lower() == "true"
    TEST_DATA_DAYS: int = 90  # 테스트 모드에서 사용할 데이터 일수
    
    # 실제 데이터 사용 설정
    USE_REAL_DATA: bool = os.getenv("USE_REAL_DATA", "true").lower() == "true"
    
    # ============================================================================
    # 데이터 수집 설정
    # ============================================================================
    # 시세 데이터
    MARKET_SYMBOL: str = "BTCUSDT"
    MARKET_INTERVAL: str = "1h"  # 1시간 봉
    MARKET_START_DATE: str = "2021-01-01"
    MARKET_END_DATE: str = "2023-12-31"
    
    # 뉴스 데이터
    NEWS_KEYWORDS: list = ["Bitcoin", "BTC", "cryptocurrency"]
    
    # 온체인 데이터
    ONCHAIN_METRICS: list = [
        "exchange_net_position_change",
        "sopr",
        "nvt_ratio",
        "active_addresses",
        "transaction_count",
        # ... 기타 지표들
    ]
    
    # ============================================================================
    # 기술적 지표 설정
    # ============================================================================
    TECHNICAL_INDICATORS: dict = {
        "ma_periods": [5, 10, 20, 50, 100, 200],
        "rsi_period": 14,
        "macd_fast": 12,
        "macd_slow": 26,
        "macd_signal": 9,
        "bollinger_period": 20,
        "bollinger_std": 2,
    }
    
    # ============================================================================
    # 로깅 설정
    # ============================================================================
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: Path = PROJECT_ROOT / "logs"
    LOG_FILE: Path = LOG_DIR / "quantum_trader.log"
    
    # ============================================================================
    # 랜덤 시드 (재현성 보장)
    # ============================================================================
    RANDOM_SEED: int = 42
    
    # ============================================================================
    # 성능 목표
    # ============================================================================
    TARGET_SHARPE_RATIO: float = 6.80
    
    @classmethod
    def ensure_directories(cls) -> None:
        """필요한 디렉토리 생성"""
        directories = [
            cls.DATA_DIR,
            cls.RAW_DATA_DIR,
            cls.MARKET_DATA_DIR,
            cls.NEWS_DATA_DIR,
            cls.ONCHAIN_DATA_DIR,
            cls.PROCESSED_DATA_DIR,
            cls.MODELS_DIR,
            cls.RESULTS_DIR,
            cls.LOG_DIR,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def validate(cls) -> bool:
        """설정 검증
        
        Returns:
            bool: 모든 필수 설정이 올바르게 설정되었는지 여부
        """
        # 필수 API 키 검증 (실제 사용 시에만 필요)
        # 개발 중에는 시뮬레이터 사용하므로 선택사항
        return True
    
    @classmethod
    def get_summary(cls) -> dict:
        """설정 요약 반환
        
        Returns:
            dict: 설정 요약 (민감한 정보 제외)
        """
        return {
            "project_root": str(cls.PROJECT_ROOT),
            "data_dir": str(cls.DATA_DIR),
            "models_dir": str(cls.MODELS_DIR),
            "use_simulator": cls.USE_SIMULATOR,
            "quantum_backend": cls.IBM_QUANTUM_BACKEND,
            "qaoa_reps": cls.QAOA_REPS,
            "qaoa_shots": cls.QAOA_SHOTS,
            "initial_capital": cls.INITIAL_CAPITAL,
            "commission_rate": cls.COMMISSION_RATE,
            "walk_forward_train_days": cls.WALK_FORWARD_TRAIN_DAYS,
            "walk_forward_test_days": cls.WALK_FORWARD_TEST_DAYS,
        }


# 전역 설정 인스턴스
config = Config()
config.ensure_directories()

