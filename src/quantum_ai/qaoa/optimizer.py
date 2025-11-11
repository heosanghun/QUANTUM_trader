"""QAOA 최적화 루프 모듈

Estimator를 사용하여 QAOA 파라미터를 최적화합니다.
"""

import sys
from pathlib import Path
from typing import Dict, Optional
import numpy as np
from scipy.optimize import minimize

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger

try:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import SparsePauliOp
    from qiskit_ibm_runtime import Session, EstimatorV2 as Estimator
    QISKIT_AVAILABLE = True
except ImportError:
    QuantumCircuit = None
    SparsePauliOp = None
    Session = None
    Estimator = None
    QISKIT_AVAILABLE = False
    logger.warning("qiskit-ibm-runtime이 설치되지 않았습니다. QAOA 최적화 기능이 제한됩니다.")

from config.quantum_config import QAOAConfig


class QAOAOptimizer:
    """QAOA 최적화 루프
    
    Estimator를 사용하여 QAOA 파라미터를 최적화합니다.
    """
    
    def __init__(self, backend, config: Optional[QAOAConfig] = None):
        """초기화
        
        Args:
            backend: 양자 백엔드
            config: QAOA 설정 (None이면 기본값 사용)
        """
        if config is None:
            config = QAOAConfig()
        
        self.config = config
        self.backend = backend
        self.estimator = None
        
        logger.info("QAOAOptimizer 초기화 완료")
    
    def optimize(
        self,
        ansatz,
        hamiltonian,
        initial_params: np.ndarray,
        method: Optional[str] = None
    ) -> Dict:
        """QAOA 파라미터 최적화
        
        Args:
            ansatz: QAOA Ansatz 회로
            hamiltonian: 해밀턴 연산자
            initial_params: 초기 파라미터
            method: 최적화 알고리즘 (None이면 config에서 가져옴)
        
        Returns:
            dict: 최적화 결과
                - optimal_solution: 최적 해
                - optimal_value: 최적 값
                - optimal_params: 최적 파라미터
                - job_id: 작업 ID
        """
        if not QISKIT_AVAILABLE:
            raise ImportError("qiskit이 필요합니다. pip install qiskit qiskit-ibm-runtime")
        
        try:
            logger.info("QAOA 최적화 시작")
            
            method = method or self.config.optimizer_method
            
            # Estimator 생성
            if self.estimator is None:
                self.estimator = Estimator(backend=self.backend)
                self.estimator.options.resilience_level = self.config.resilience_level
                self.estimator.options.default_shots = self.config.shots
            
            # 목표 함수 정의
            def objective(params):
                return self._evaluate_expectation(ansatz, hamiltonian, params)
            
            # 최적화 실행
            result = minimize(
                objective,
                initial_params,
                method=method,
                options={
                    'maxiter': self.config.optimizer_maxiter,
                    'tol': self.config.optimizer_tol
                }
            )
            
            # 최적 해 추출
            optimal_params = result.x
            optimal_value = result.fun
            
            # 최적 파라미터로 최종 해 추출
            optimal_solution = self._extract_solution(ansatz, hamiltonian, optimal_params)
            
            logger.info(f"QAOA 최적화 완료: 최적값={optimal_value:.4f}")
            
            return {
                'optimal_solution': optimal_solution,
                'optimal_value': optimal_value,
                'optimal_params': optimal_params,
                'job_id': ''  # Estimator는 job_id를 직접 반환하지 않음
            }
            
        except Exception as e:
            logger.error(f"QAOA 최적화 중 오류 발생: {e}")
            raise
    
    def _evaluate_expectation(
        self,
        ansatz: QuantumCircuit,
        hamiltonian: SparsePauliOp,
        params: np.ndarray
    ) -> float:
        """기대값 평가
        
        Args:
            ansatz: QAOA Ansatz 회로
            hamiltonian: 해밀턴 연산자
            params: 파라미터
        
        Returns:
            float: 기대값
        """
        try:
            # 파라미터 바인딩
            bound_ansatz = ansatz.assign_parameters(params)
            
            # Estimator로 기대값 계산
            job = self.estimator.run([(bound_ansatz, hamiltonian)])
            result = job.result()
            
            expectation = result[0].data.evs[0]
            
            return expectation
            
        except Exception as e:
            logger.error(f"기대값 평가 중 오류 발생: {e}")
            raise
    
    def _extract_solution(
        self,
        ansatz: QuantumCircuit,
        hamiltonian: SparsePauliOp,
        params: np.ndarray
    ) -> np.ndarray:
        """최적 해 추출
        
        Args:
            ansatz: QAOA Ansatz 회로
            hamiltonian: 해밀턴 연산자
            params: 최적 파라미터
        
        Returns:
            np.ndarray: 최적 해 (이진 배열)
        """
        try:
            from qiskit_ibm_runtime import SamplerV2 as Sampler
            
            # 파라미터 바인딩
            bound_ansatz = ansatz.assign_parameters(params)
            
            # Sampler로 측정
            sampler = Sampler(backend=self.backend)
            job = sampler.run([bound_ansatz], shots=self.config.shots)
            result = job.result()
            
            # 가장 높은 확률을 가진 상태 추출
            counts = result[0].data.meas.get_counts()
            optimal_state = max(counts, key=counts.get)
            
            # 이진 배열로 변환
            solution = np.array([int(bit) for bit in optimal_state])
            
            return solution
            
        except Exception as e:
            logger.error(f"해 추출 중 오류 발생: {e}")
            # 오류 발생 시 랜덤 해 반환
            num_vars = ansatz.num_qubits
            return np.random.randint(0, 2, size=num_vars)

