"""백테스팅 엔진 모듈

백테스팅을 실행하고 결과를 관리합니다.
"""

import sys
from pathlib import Path
from typing import Dict, Optional, List
import pandas as pd
import numpy as np
from datetime import datetime

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.backtesting.portfolio import Portfolio
from src.backtesting.metrics import PerformanceMetrics
from src.backtesting.walk_forward import WalkForwardValidator
from config.config import Config
from src.utils.logger import logger


class Backtester:
    """백테스팅 엔진 클래스
    
    논문 4.3절과 [그림 4.1]을 참조하여 Walk-Forward 교차 검증을 구현합니다.
    """
    
    def __init__(
        self,
        initial_capital: Optional[float] = None,
        commission_rate: Optional[float] = None
    ):
        """초기화
        
        Args:
            initial_capital: 초기 자본
            commission_rate: 거래 수수료율
        """
        self.initial_capital = initial_capital or Config.INITIAL_CAPITAL
        self.commission_rate = commission_rate or Config.COMMISSION_RATE
        
        logger.info(f"Backtester 초기화: 초기자본={self.initial_capital}, 수수료율={self.commission_rate}")
    
    def run(
        self,
        agent,
        data: pd.DataFrame
    ) -> Dict:
        """백테스팅 실행
        
        Args:
            agent: TSE 에이전트
            data: 백테스팅 데이터
        
        Returns:
            dict: 백테스팅 결과
        """
        try:
            logger.info("백테스팅 시작")
            
            # Walk-Forward 검증
            validator = WalkForwardValidator()
            
            all_results = []
            all_portfolio_values = []
            all_trades = []
            
            split_count = 0
            for train_data, test_data in validator.split_data(data):
                split_count += 1
                logger.info(f"Walk-Forward 분할 {split_count}: 학습={len(train_data)}행, 테스트={len(test_data)}행")
                
                # 학습 데이터로 모델 재학습 (필요시)
                # agent.retrain(train_data)  # 에이전트에 재학습 메소드가 있다고 가정
                
                # 테스트 데이터로 백테스팅
                portfolio = Portfolio(
                    initial_capital=self.initial_capital,
                    commission_rate=self.commission_rate
                )
                
                test_results = self._run_single_period(agent, test_data, portfolio)
                
                all_results.append(test_results)
                all_portfolio_values.extend(test_results['portfolio_values'])
                all_trades.extend(test_results['trades'])
            
            if split_count == 0:
                logger.warning("Walk-Forward 분할이 생성되지 않았습니다. 전체 데이터로 백테스팅합니다.")
                # 전체 데이터로 백테스팅
                portfolio = Portfolio(
                    initial_capital=self.initial_capital,
                    commission_rate=self.commission_rate
                )
                test_results = self._run_single_period(agent, data, portfolio)
                all_results.append(test_results)
                all_portfolio_values.extend(test_results['portfolio_values'])
                all_trades.extend(test_results['trades'])
            
            # 전체 결과 집계
            portfolio_values_df = pd.DataFrame(all_portfolio_values)
            trades_df = pd.DataFrame(all_trades) if all_trades else pd.DataFrame()
            
            # 수익률 계산
            if len(portfolio_values_df) > 0:
                portfolio_values_df['returns'] = portfolio_values_df['total_value'].pct_change()
                returns = portfolio_values_df['returns'].dropna()
            else:
                returns = pd.Series()
            
            # 성능 지표 계산
            if len(portfolio_values_df) > 0:
                metrics = PerformanceMetrics.calculate_all_metrics(
                    portfolio_values_df['total_value'],
                    returns,
                    trades_df
                )
            else:
                metrics = {}
            
            results = {
                'portfolio_values': portfolio_values_df,
                'trades': trades_df,
                'metrics': metrics,
                'period_results': all_results
            }
            
            logger.info("백테스팅 완료")
            logger.info(f"성능 지표: {metrics}")
            
            return results
            
        except Exception as e:
            logger.error(f"백테스팅 중 오류 발생: {e}")
            raise
    
    def _run_single_period(
        self,
        agent,
        test_data: pd.DataFrame,
        portfolio: Portfolio
    ) -> Dict:
        """단일 기간 백테스팅
        
        Args:
            agent: TSE 에이전트
            test_data: 테스트 데이터
            portfolio: 포트폴리오
        
        Returns:
            dict: 단일 기간 결과
        """
        portfolio_values = []
        trades = []
        
        # 이전 데이터를 누적하여 기술적 지표 계산에 사용
        historical_data = pd.DataFrame()
        
        for timestamp, row in test_data.iterrows():
            try:
                # 이전 데이터에 현재 행 추가
                historical_data = pd.concat([historical_data, row.to_frame().T])
                
                # 최소 데이터 요구사항 확인 (기술적 지표 계산을 위해)
                if len(historical_data) < 200:  # 최소 200개 행 필요
                    # 포트폴리오 가격만 업데이트
                    current_price = row['close']
                    portfolio.update_price('BTCUSDT', current_price)
                    snapshot = portfolio.get_snapshot(timestamp)
                    portfolio_values.append(snapshot)
                    continue
                
                # 최근 데이터만 사용 (메모리 절약)
                if len(historical_data) > 500:
                    historical_data = historical_data.tail(500)
                
                # 에이전트 의사결정
                decision = agent.decide(
                    market_data=historical_data.tail(100),  # 최근 100개 행 사용
                    news_data=None,  # 간단화를 위해 None
                    onchain_data=None
                )
                
                # 포트폴리오 가격 업데이트
                current_price = row['close']
                portfolio.update_price('BTCUSDT', current_price)
                
                # 거래 실행
                if decision.get('action') == 'buy':
                    quantity = decision.get('quantity', 0)
                    if quantity > 0:
                        portfolio.buy('BTCUSDT', quantity, current_price, timestamp)
                        # 손익 계산 (매수 시점에는 0)
                        trades.append({
                            'timestamp': timestamp,
                            'action': 'buy',
                            'quantity': quantity,
                            'price': current_price,
                            'pnl': 0.0  # 매수 시점에는 손익 없음
                        })
                
                elif decision.get('action') == 'sell':
                    quantity = decision.get('quantity', 0)
                    if quantity > 0:
                        # 매도 전 평균 매수가 계산
                        avg_cost = portfolio.get_avg_cost('BTCUSDT')
                        pnl = (current_price - avg_cost) * quantity if avg_cost > 0 else 0.0
                        
                        portfolio.sell('BTCUSDT', quantity, current_price, timestamp)
                        trades.append({
                            'timestamp': timestamp,
                            'action': 'sell',
                            'quantity': quantity,
                            'price': current_price,
                            'pnl': pnl
                        })
                
                # 포트폴리오 스냅샷
                snapshot = portfolio.get_snapshot(timestamp)
                portfolio_values.append(snapshot)
                
            except Exception as e:
                logger.warning(f"백테스팅 중 오류 (무시하고 계속): {e}")
                continue
        
        return {
            'portfolio_values': portfolio_values,
            'trades': trades
        }
    
    def execute_trade(
        self,
        action: Dict,
        current_price: float,
        portfolio: Portfolio,
        timestamp: datetime
    ) -> Dict:
        """거래 실행
        
        Args:
            action: 거래 액션
            current_price: 현재 가격
            portfolio: 포트폴리오
            timestamp: 시간
        
        Returns:
            dict: 거래 결과
        """
        try:
            symbol = action.get('symbol', 'BTCUSDT')
            action_type = action.get('action')
            quantity = action.get('quantity', 0)
            
            if action_type == 'buy':
                success = portfolio.buy(symbol, quantity, current_price, timestamp)
            elif action_type == 'sell':
                success = portfolio.sell(symbol, quantity, current_price, timestamp)
            else:
                success = False
            
            return {
                'success': success,
                'action': action_type,
                'quantity': quantity,
                'price': current_price
            }
            
        except Exception as e:
            logger.error(f"거래 실행 중 오류 발생: {e}")
            return {'success': False, 'error': str(e)}

