"""로깅 유틸리티 모듈

중앙 로깅 시스템을 제공합니다.
파일 및 콘솔에 로그를 출력합니다.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from config.config import Config
except ImportError:
    # config가 없는 경우 기본값 사용
    class Config:
        LOG_LEVEL = "INFO"
        LOG_FILE = project_root / "logs" / "quantum_trader.log"


def setup_logger(
    name: str = "quantum_trader",
    log_level: Optional[str] = None,
    log_file: Optional[Path] = None
) -> logging.Logger:
    """로깅 시스템 설정
    
    Args:
        name: 로거 이름
        log_level: 로그 레벨 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 로그 파일 경로 (None이면 Config에서 가져옴)
    
    Returns:
        logging.Logger: 설정된 로거 인스턴스
    """
    # 로그 레벨 설정
    if log_level is None:
        log_level = Config.LOG_LEVEL
    
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # 로거 생성
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 기존 핸들러 제거 (중복 방지)
    if logger.handlers:
        logger.handlers.clear()
    
    # 로그 포맷 정의
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # 콘솔 핸들러
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 파일 핸들러
    if log_file is None:
        log_file = Config.LOG_FILE
    
    # 로그 디렉토리 생성
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


# 전역 로거 인스턴스
logger = setup_logger()

