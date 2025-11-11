"""QUBO 변환기 모듈

전술 실행 문제를 QUBO 형태로 변환합니다.
"""

import sys
from pathlib import Path
from typing import List, Dict, Any
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger

try:
    from qiskit_optimization import QuadraticProgram
    from qiskit_optimization.converters import QuadraticProgramToQubo
    QISKIT_OPTIMIZATION_AVAILABLE = True
except ImportError:
    QuadraticProgram = None
    QuadraticProgramToQubo = None
    QISKIT_OPTIMIZATION_AVAILABLE = False
    logger.warning("qiskit-optimization이 설치되지 않았습니다. 양자 최적화 기능이 제한됩니다.")

from src.quantum_ai.qubo.problem_formulation import TacticalExecutionProblem
from config.quantum_config import QUBOConfig


class QUBOConverter:
    """QUBO 변환기
    
    전술 실행 문제를 Qiskit의 QuadraticProgram으로 변환하고 QUBO 형태로 변환합니다.
    """
    
    def __init__(self, config: QUBOConfig = None):
        """초기화
        
        Args:
            config: QUBO 설정 (None이면 기본값 사용)
        """
        if not QISKIT_OPTIMIZATION_AVAILABLE:
            logger.warning("qiskit-optimization이 없어 QUBOConverter가 제한적으로 작동합니다.")
        
        if config is None:
            config = QUBOConfig()
        
        self.config = config
        self.converter = QuadraticProgramToQubo() if QISKIT_OPTIMIZATION_AVAILABLE else None
        
        logger.info("QUBOConverter 초기화 완료")
    
    def convert_to_qubo(
        self,
        problem: TacticalExecutionProblem
    ):
        """문제를 QUBO 형태로 변환
        
        Args:
            problem: 전술 실행 문제
        
        Returns:
            QuadraticProgram: QUBO 형태의 최적화 문제
        """
        if not QISKIT_OPTIMIZATION_AVAILABLE:
            raise ImportError("qiskit-optimization이 필요합니다. pip install qiskit-optimization")
        
        try:
            logger.info("QUBO 변환 시작")
            
            # QuadraticProgram 생성
            qp = QuadraticProgram(name="TacticalExecution")
            
            # 이진 변수 추가
            for i in range(problem.num_variables):
                qp.binary_var(name=f"x_{i}")
            
            # 목표 함수 공식화
            objective = problem.formulate_objective()
            
            # 선형 항 추가
            linear_dict = {}
            for idx, coeff in objective['linear_terms'].items():
                linear_dict[f"x_{idx}"] = coeff
            
            # 이차 항 추가
            quadratic_dict = {}
            for (i, j), coeff in objective['quadratic_terms'].items():
                quadratic_dict[(f"x_{i}", f"x_{j}")] = coeff
            
            # 목표 함수 설정 (최소화)
            qp.minimize(linear=linear_dict, quadratic=quadratic_dict)
            
            # 제약 조건 추가
            constraints = problem.formulate_constraints()
            qp = self.add_penalty_terms(qp, constraints)
            
            # QUBO로 변환
            qubo = self.converter.convert(qp)
            
            logger.info("QUBO 변환 완료")
            return qubo
            
        except Exception as e:
            logger.error(f"QUBO 변환 중 오류 발생: {e}")
            raise
    
    def add_penalty_terms(
        self,
        qp: QuadraticProgram,
        constraints: List[Dict[str, Any]]
    ) -> QuadraticProgram:
        """제약 조건을 페널티 항으로 변환
        
        Args:
            qp: QuadraticProgram
            constraints: 제약 조건 리스트
        
        Returns:
            QuadraticProgram: 페널티 항이 추가된 QuadraticProgram
        """
        try:
            penalty_coeff = self.config.penalty_coefficient
            
            for constraint in constraints:
                if constraint['type'] == 'inequality':
                    # 제약 조건을 페널티 항으로 변환
                    # sum(coefficients * x) <= rhs
                    # -> sum(coefficients * x) - rhs <= 0
                    # -> 페널티: penalty_coeff * (sum(coefficients * x) - rhs)^2
                    
                    # 제약 조건의 좌변 계산
                    constraint_expr = 0
                    for var_idx, coeff in constraint['coefficients'].items():
                        constraint_expr += coeff * qp.get_variable(f"x_{var_idx}")
                    
                    # 페널티 항 추가
                    penalty = penalty_coeff * (constraint_expr - constraint['rhs']) ** 2
                    qp.objective += penalty
            
            return qp
            
        except Exception as e:
            logger.error(f"페널티 항 추가 중 오류 발생: {e}")
            raise

