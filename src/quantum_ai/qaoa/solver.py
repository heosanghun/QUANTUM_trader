"""QAOA 솔버 모듈

QAOA 알고리즘을 사용하여 QUBO 문제를 해결합니다.
"""

import sys
from pathlib import Path
from typing import Dict, Union, Optional
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger

try:
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import QAOAAnsatz
    from qiskit.quantum_info import SparsePauliOp
    from qiskit_optimization import QuadraticProgram
    from qiskit_optimization.converters import QuadraticProgramToQubo
    QISKIT_AVAILABLE = True
except ImportError:
    QuantumCircuit = None
    QAOAAnsatz = None
    SparsePauliOp = None
    QuadraticProgram = None
    QuadraticProgramToQubo = None
    QISKIT_AVAILABLE = False
    logger.warning("qiskit이 설치되지 않았습니다. 양자 최적화 기능이 제한됩니다.")

from config.quantum_config import QAOAConfig

# 선택적 import
try:
    from src.quantum_ai.provider.ibm_provider import IBMQuantumProvider
except ImportError:
    IBMQuantumProvider = None


class QAOASolver:
    """QAOA 솔버
    
    논문 부록 C를 참조하여 QAOA 알고리즘을 구현합니다.
    """
    
    def __init__(
        self,
        backend: Optional[Union[str, object]] = None,
        use_simulator: bool = True,
        config: Optional[QAOAConfig] = None
    ):
        """초기화
        
        Args:
            backend: 양자 백엔드 (None이면 Provider에서 가져옴)
            use_simulator: 시뮬레이터 사용 여부
            config: QAOA 설정 (None이면 기본값 사용)
        """
        if not QISKIT_AVAILABLE:
            logger.warning("qiskit이 없어 QAOASolver가 제한적으로 작동합니다.")
        
        if config is None:
            config = QAOAConfig()
        
        self.config = config
        self.provider = None
        if QISKIT_AVAILABLE and IBMQuantumProvider is not None:
            try:
                self.provider = IBMQuantumProvider()
            except Exception as e:
                logger.warning(f"IBM Quantum Provider 초기화 실패: {e}")
        self.backend = backend or (self.provider.get_backend(use_simulator=use_simulator) if self.provider else None)
        self.use_simulator = use_simulator
        
        logger.info(f"QAOASolver 초기화 완료 (시뮬레이터: {use_simulator}, Qiskit: {QISKIT_AVAILABLE})")
    
    def solve(
        self,
        qubo,
        reps: Optional[int] = None,
        shots: Optional[int] = None
    ) -> Dict:
        """QAOA로 QUBO 문제 해결
        
        Args:
            qubo: QUBO 형태의 최적화 문제
            reps: QAOA 계층 수 (None이면 config에서 가져옴)
            shots: 샷 수 (None이면 config에서 가져옴)
        
        Returns:
            dict: 해결 결과
                - optimal_solution: 최적 해 (이진 배열)
                - optimal_value: 최적 값
                - job_id: 작업 ID
        """
        if not QISKIT_AVAILABLE:
            raise ImportError("qiskit이 필요합니다. pip install qiskit")
        
        try:
            logger.info("QAOA 솔버 실행 시작")
            
            reps = reps or self.config.reps
            shots = shots or self.config.shots
            
            # QUBO를 해밀턴으로 변환
            hamiltonian = self._qubo_to_hamiltonian(qubo)
            
            # QAOA Ansatz 생성
            ansatz = QAOAAnsatz(hamiltonian, reps=reps)
            
            # 최적화 루프 실행
            from src.quantum_ai.qaoa.optimizer import QAOAOptimizer
            optimizer = QAOAOptimizer(self.backend, self.config)
            
            result = optimizer.optimize(
                ansatz=ansatz,
                hamiltonian=hamiltonian,
                initial_params=self._get_initial_params(reps)
            )
            
            # 최적 해 추출
            optimal_solution = result['optimal_solution']
            optimal_value = result['optimal_value']
            job_id = result.get('job_id', '')
            
            logger.info(f"QAOA 솔버 실행 완료: 최적값={optimal_value:.4f}")
            
            return {
                'optimal_solution': optimal_solution,
                'optimal_value': optimal_value,
                'job_id': job_id
            }
            
        except Exception as e:
            logger.error(f"QAOA 솔버 실행 중 오류 발생: {e}")
            raise
    
    def _qubo_to_hamiltonian(self, qubo: QuadraticProgram) -> SparsePauliOp:
        """QUBO를 해밀턴으로 변환
        
        Args:
            qubo: QUBO 문제
        
        Returns:
            SparsePauliOp: 해밀턴 연산자
        """
        try:
            # QUBO의 목표 함수를 해밀턴으로 변환
            # QUBO: min x^T Q x
            # 해밀턴: H = sum_{i,j} Q_{i,j} * Z_i * Z_j
            
            qp_dict = qubo.objective.quadratic.to_dict()
            linear_dict = qubo.objective.linear.to_dict()
            
            # Pauli 항 생성
            pauli_terms = []
            
            # 선형 항: Z_i
            for var_name, coeff in linear_dict.items():
                var_idx = int(var_name.split('_')[1])
                pauli_str = 'I' * var_idx + 'Z' + 'I' * (qubo.get_num_vars() - var_idx - 1)
                pauli_terms.append((pauli_str, coeff))
            
            # 이차 항: Z_i * Z_j
            for (var1, var2), coeff in qp_dict.items():
                idx1 = int(var1.split('_')[1])
                idx2 = int(var2.split('_')[1])
                
                pauli_str = ['I'] * qubo.get_num_vars()
                pauli_str[idx1] = 'Z'
                pauli_str[idx2] = 'Z'
                pauli_str = ''.join(pauli_str)
                
                pauli_terms.append((pauli_str, coeff))
            
            # SparsePauliOp 생성
            if pauli_terms:
                hamiltonian = SparsePauliOp.from_list(pauli_terms)
            else:
                # 항이 없으면 단위 연산자
                hamiltonian = SparsePauliOp(['I' * qubo.get_num_vars()], [0.0])
            
            return hamiltonian
            
        except Exception as e:
            logger.error(f"해밀턴 변환 중 오류 발생: {e}")
            raise
    
    def _get_initial_params(self, reps: int) -> np.ndarray:
        """초기 파라미터 생성
        
        Args:
            reps: QAOA 계층 수
        
        Returns:
            np.ndarray: 초기 파라미터 [gamma_1, beta_1, gamma_2, beta_2, ...]
        """
        params = []
        for _ in range(reps):
            params.append(self.config.initial_gamma)
            params.append(self.config.initial_beta)
        
        return np.array(params)

