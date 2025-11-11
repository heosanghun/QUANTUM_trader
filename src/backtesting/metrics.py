"""성능 지표 계산 모듈

백테스팅 결과를 분석하기 위한 성능 지표를 계산합니다.
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


class PerformanceMetrics:
    """성능 지표 계산 클래스"""
    
    @staticmethod
    def calculate_sharpe_ratio(
        returns: pd.Series,
        risk_free_rate: float = 0.0,
        periods_per_year: int = 365 * 24  # 시간 단위
    ) -> float:
        """샤프 비율 계산
        
        Args:
            returns: 수익률 시리즈
            risk_free_rate: 무위험 이자율
            periods_per_year: 연간 기간 수
        
        Returns:
            float: 샤프 비율
        """
        if len(returns) == 0 or returns.std() == 0:
            return 0.0
        
        excess_returns = returns - risk_free_rate / periods_per_year
        sharpe = np.sqrt(periods_per_year) * excess_returns.mean() / returns.std()
        
        return sharpe
    
    @staticmethod
    def calculate_mdd(portfolio_values: pd.Series) -> float:
        """최대 낙폭 (Maximum Drawdown) 계산
        
        Args:
            portfolio_values: 포트폴리오 가치 시리즈
        
        Returns:
            float: 최대 낙폭 (%)
        """
        if len(portfolio_values) == 0:
            return 0.0
        
        # 누적 최대값
        cumulative_max = portfolio_values.expanding().max()
        
        # Drawdown
        drawdown = (portfolio_values - cumulative_max) / cumulative_max * 100
        
        # 최대 낙폭
        mdd = drawdown.min()
        
        return abs(mdd)
    
    @staticmethod
    def calculate_total_return(portfolio_values: pd.Series) -> float:
        """총 수익률 계산
        
        Args:
            portfolio_values: 포트폴리오 가치 시리즈
        
        Returns:
            float: 총 수익률 (%)
        """
        if len(portfolio_values) == 0:
            return 0.0
        
        initial_value = portfolio_values.iloc[0]
        final_value = portfolio_values.iloc[-1]
        
        if initial_value == 0:
            return 0.0
        
        total_return = ((final_value - initial_value) / initial_value) * 100
        return total_return
    
    @staticmethod
    def calculate_volatility(returns: pd.Series, periods_per_year: int = 365 * 24) -> float:
        """변동성 계산 (연율화)
        
        Args:
            returns: 수익률 시리즈
            periods_per_year: 연간 기간 수
        
        Returns:
            float: 변동성 (%)
        """
        if len(returns) == 0:
            return 0.0
        
        volatility = returns.std() * np.sqrt(periods_per_year) * 100
        return volatility
    
    @staticmethod
    def calculate_win_rate(trades: pd.DataFrame) -> float:
        """승률 계산
        
        Args:
            trades: 거래 내역 데이터프레임
        
        Returns:
            float: 승률 (%)
        """
        if len(trades) == 0:
            return 0.0
        
        profitable_trades = (trades['pnl'] > 0).sum()
        win_rate = (profitable_trades / len(trades)) * 100
        
        return win_rate
    
    @staticmethod
    def calculate_all_metrics(
        portfolio_values: pd.Series,
        returns: pd.Series,
        trades: Optional[pd.DataFrame] = None
    ) -> Dict[str, float]:
        """모든 성능 지표 계산
        
        Args:
            portfolio_values: 포트폴리오 가치 시리즈
            returns: 수익률 시리즈
            trades: 거래 내역 데이터프레임 (선택)
        
        Returns:
            dict: 성능 지표 딕셔너리
        """
        metrics = {}
        
        # 기본 지표
        metrics['total_return'] = PerformanceMetrics.calculate_total_return(portfolio_values)
        metrics['sharpe_ratio'] = PerformanceMetrics.calculate_sharpe_ratio(returns)
        metrics['max_drawdown'] = PerformanceMetrics.calculate_mdd(portfolio_values)
        metrics['volatility'] = PerformanceMetrics.calculate_volatility(returns)
        
        # 거래 관련 지표
        if trades is not None and len(trades) > 0:
            metrics['num_trades'] = len(trades)
            metrics['win_rate'] = PerformanceMetrics.calculate_win_rate(trades)
            metrics['avg_pnl'] = trades['pnl'].mean() if 'pnl' in trades.columns else 0.0
            metrics['total_pnl'] = trades['pnl'].sum() if 'pnl' in trades.columns else 0.0
        else:
            metrics['num_trades'] = 0
            metrics['win_rate'] = 0.0
            metrics['avg_pnl'] = 0.0
            metrics['total_pnl'] = 0.0
        
        return metrics

