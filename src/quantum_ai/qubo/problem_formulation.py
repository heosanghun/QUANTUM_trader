"""전술 실행 문제 공식화 모듈

전술 실행 문제를 조합 최적화 문제로 공식화합니다.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


class TacticalExecutionProblem:
    """전술 실행 문제 공식화
    
    논문 3.4.1절을 참조하여 전술 실행 문제를 조합 최적화 문제로 공식화합니다.
    목표: 위험 조정 수익 최대화
    제약 조건: 거래 횟수, 예산, 시간 제약
    """
    
    def __init__(
        self,
        strategy_vector: np.ndarray,
        market_data: pd.DataFrame,
        budget: float,
        max_trades: int,
        time_horizon: int,
        risk_aversion: float = 0.5
    ):
        """초기화
        
        Args:
            strategy_vector: 전략 벡터 (Synthesis 계층에서 생성)
            market_data: 시장 데이터 (OHLCV)
            budget: 예산
            max_trades: 최대 거래 횟수
            time_horizon: 시간 범위 (시간 단위)
            risk_aversion: 리스크 회피 계수 (0~1)
        """
        self.strategy_vector = strategy_vector
        self.market_data = market_data
        self.budget = budget
        self.max_trades = max_trades
        self.time_horizon = time_horizon
        self.risk_aversion = risk_aversion
        
        # 변수 수: time_horizon (각 시간대에 거래 여부를 나타내는 이진 변수)
        self.num_variables = time_horizon
        
        logger.info(f"TacticalExecutionProblem 초기화: {self.num_variables}개 변수")
    
    def formulate_objective(self) -> Dict[str, Any]:
        """목표 함수 공식화
        
        목표: 위험 조정 수익 최대화
        수익 = 예상 수익 - 리스크 회피 항
        
        Returns:
            dict: 목표 함수 계수
                - linear_terms: 선형 항 계수
                - quadratic_terms: 이차 항 계수
        """
        try:
            logger.info("목표 함수 공식화 시작")
            
            # 선형 항: 각 시간대의 예상 수익
            linear_terms = {}
            
            # 이차 항: 리스크 회피 항 (공분산)
            quadratic_terms = {}
            
            # 예상 수익 계산 (전략 벡터와 시장 데이터의 유사도 기반)
            expected_returns = self._calculate_expected_returns()
            
            # 리스크 계산 (변동성 기반)
            risk_terms = self._calculate_risk_terms()
            
            # 선형 항: 예상 수익
            for i in range(self.num_variables):
                linear_terms[i] = expected_returns[i] * (1 - self.risk_aversion)
            
            # 이차 항: 리스크 회피
            for i in range(self.num_variables):
                for j in range(i + 1, self.num_variables):
                    quadratic_terms[(i, j)] = risk_terms[i, j] * self.risk_aversion
            
            logger.info("목표 함수 공식화 완료")
            
            return {
                'linear_terms': linear_terms,
                'quadratic_terms': quadratic_terms
            }
            
        except Exception as e:
            logger.error(f"목표 함수 공식화 중 오류 발생: {e}")
            raise
    
    def formulate_constraints(self) -> List[Dict[str, Any]]:
        """제약 조건 공식화
        
        제약 조건:
        1. 거래 횟수 제약: sum(x_i) <= max_trades
        2. 예산 제약: sum(x_i * price_i) <= budget
        3. 시간 제약: 연속 거래 제한 등
        
        Returns:
            list: 제약 조건 리스트
        """
        try:
            logger.info("제약 조건 공식화 시작")
            
            constraints = []
            
            # 제약 1: 거래 횟수 제약
            constraints.append({
                'type': 'inequality',
                'coefficients': {i: 1.0 for i in range(self.num_variables)},
                'rhs': self.max_trades,
                'sense': '<='
            })
            
            # 제약 2: 예산 제약
            prices = self.market_data['close'].values[:self.num_variables]
            constraints.append({
                'type': 'inequality',
                'coefficients': {i: prices[i] for i in range(self.num_variables)},
                'rhs': self.budget,
                'sense': '<='
            })
            
            # 제약 3: 최소 거래 간격 (선택사항)
            # 연속된 시간대에 거래하지 않도록 제약
            min_interval = 2  # 최소 2시간 간격
            for i in range(self.num_variables - min_interval):
                constraints.append({
                    'type': 'inequality',
                    'coefficients': {i: 1.0, i + 1: 1.0},
                    'rhs': 1.0,
                    'sense': '<='
                })
            
            logger.info(f"제약 조건 공식화 완료: {len(constraints)}개 제약")
            
            return constraints
            
        except Exception as e:
            logger.error(f"제약 조건 공식화 중 오류 발생: {e}")
            raise
    
    def _calculate_expected_returns(self) -> np.ndarray:
        """예상 수익 계산
        
        전략 벡터와 시장 데이터의 유사도를 기반으로 예상 수익을 계산합니다.
        
        Returns:
            np.ndarray: 각 시간대의 예상 수익
        """
        # 간단한 구현: 가격 변화율 기반
        returns = self.market_data['close'].pct_change().fillna(0).values[:self.num_variables]
        
        # 전략 벡터와의 유사도 가중치 적용 (간단한 예시)
        # 실제로는 더 복잡한 계산이 필요할 수 있음
        expected_returns = returns * np.mean(self.strategy_vector) if len(self.strategy_vector) > 0 else returns
        
        return expected_returns
    
    def _calculate_risk_terms(self) -> np.ndarray:
        """리스크 항 계산
        
        변동성 기반 리스크 항을 계산합니다.
        
        Returns:
            np.ndarray: 리스크 항 행렬 (num_variables x num_variables)
        """
        # 변동성 계산
        volatility = self.market_data['close'].pct_change().std()
        
        # 공분산 행렬 (간단한 구현: 상관계수 기반)
        risk_matrix = np.eye(self.num_variables) * volatility
        
        # 시간적 상관관계 추가
        for i in range(self.num_variables):
            for j in range(i + 1, self.num_variables):
                correlation = np.exp(-abs(i - j) / 5.0)  # 거리 기반 상관관계
                risk_matrix[i, j] = risk_matrix[j, i] = volatility * correlation
        
        return risk_matrix

