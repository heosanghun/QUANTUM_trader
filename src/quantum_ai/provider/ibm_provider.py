"""IBM Quantum Provider 모듈

IBM Quantum Platform에 연결하고 백엔드를 관리합니다.
"""

import sys
from pathlib import Path
from typing import Optional, Union

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger

try:
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime.fake_provider import FakeProvider
    QISKIT_RUNTIME_AVAILABLE = True
except ImportError:
    QiskitRuntimeService = None
    FakeProvider = None
    QISKIT_RUNTIME_AVAILABLE = False
    logger.warning("qiskit-ibm-runtime이 설치되지 않았습니다. IBM Quantum 기능이 제한됩니다.")

from config.config import Config
from config.quantum_config import IBMQuantumConfig


class IBMQuantumProvider:
    """IBM Quantum Provider
    
    IBM Quantum Platform에 연결하고 백엔드를 관리합니다.
    """
    
    def __init__(self, config: Optional[IBMQuantumConfig] = None):
        """초기화
        
        Args:
            config: IBM Quantum 설정 (None이면 기본값 사용)
        """
        if QiskitRuntimeService is None:
            raise ImportError("qiskit-ibm-runtime이 설치되지 않았습니다.")
        
        if config is None:
            config = IBMQuantumConfig()
        
        self.config = config
        self.service = None
        
        # 서비스 초기화
        if self.config.api_token:
            try:
                self.service = QiskitRuntimeService(token=self.config.api_token)
                logger.info("IBM Quantum Runtime Service 초기화 완료")
            except Exception as e:
                logger.warning(f"IBM Quantum Runtime Service 초기화 실패: {e}")
                logger.warning("시뮬레이터를 사용합니다.")
        else:
            logger.warning("IBM Quantum API 토큰이 없습니다. 시뮬레이터를 사용합니다.")
    
    def get_backend(
        self,
        backend_name: Optional[str] = None,
        use_simulator: Optional[bool] = None
    ):
        """백엔드 가져오기
        
        Args:
            backend_name: 백엔드 이름 (None이면 config에서 가져옴)
            use_simulator: 시뮬레이터 사용 여부 (None이면 config에서 가져옴)
        
        Returns:
            Backend: 양자 백엔드
        """
        try:
            use_simulator = use_simulator if use_simulator is not None else self.config.use_simulator
            
            if use_simulator:
                # 시뮬레이터 사용
                from qiskit_aer import AerSimulator
                backend = AerSimulator()
                logger.info("AerSimulator 사용")
                return backend
            
            # 실제 하드웨어 사용
            if self.service is None:
                logger.warning("서비스가 초기화되지 않았습니다. 시뮬레이터를 사용합니다.")
                from qiskit_aer import AerSimulator
                return AerSimulator()
            
            backend_name = backend_name or self.config.backend_name
            
            try:
                backend = self.service.backend(backend_name)
                logger.info(f"백엔드 로드 완료: {backend_name}")
                return backend
            except Exception as e:
                logger.warning(f"백엔드 {backend_name} 로드 실패: {e}")
                logger.info("가장 덜 바쁜 백엔드를 사용합니다.")
                
                # 가장 덜 바쁜 백엔드 선택
                backend = self.service.least_busy(operational=True, simulator=False)
                logger.info(f"백엔드 선택: {backend.name}")
                return backend
                
        except Exception as e:
            logger.error(f"백엔드 가져오기 실패: {e}")
            # 오류 발생 시 시뮬레이터 사용
            from qiskit_aer import AerSimulator
            logger.info("오류로 인해 AerSimulator를 사용합니다.")
            return AerSimulator()

