"""성과 지표 테스트 및 결과 표시 스크립트

백테스팅을 실행하고 성과 지표를 계산하여 표시합니다.
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.data_pipeline.loaders import MarketDataLoader
from src.agent import TSEAgent
from src.backtesting.engine import Backtester
from src.backtesting.metrics import PerformanceMetrics
from src.utils.logger import logger


def print_performance_table(metrics: dict):
    """성과 지표를 표 형식으로 출력"""
    print("\n" + "="*80)
    print("백테스팅 성과 지표 결과")
    print("="*80)
    print(f"{'지표':<30} {'값':>20} {'단위':>15}")
    print("-"*80)
    
    # 수익성 지표
    print("\n[수익성 지표]")
    if 'total_return' in metrics:
        print(f"{'누적 수익률':<30} {metrics['total_return']*100:>20.2f} {'%':>15}")
    if 'cagr' in metrics:
        print(f"{'연평균 복리 수익률 (CAGR)':<30} {metrics['cagr']*100:>20.2f} {'%':>15}")
    
    # 안정성 지표
    print("\n[안정성 지표]")
    if 'sharpe_ratio' in metrics:
        print(f"{'샤프 비율 (Sharpe Ratio)':<30} {metrics['sharpe_ratio']:>20.4f} {'':>15}")
    if 'max_drawdown' in metrics:
        print(f"{'최대 낙폭 (MDD)':<30} {metrics['max_drawdown']:>20.2f} {'%':>15}")
    if 'volatility' in metrics:
        print(f"{'변동성 (Volatility)':<30} {metrics['volatility']*100:>20.2f} {'%':>15}")
    if 'sortino_ratio' in metrics:
        print(f"{'소르티노 비율 (Sortino Ratio)':<30} {metrics['sortino_ratio']:>20.4f} {'':>15}")
    
    # 효율성 지표
    print("\n[효율성 지표]")
    if 'num_trades' in metrics:
        print(f"{'총 거래 횟수':<30} {metrics['num_trades']:>20} {'회':>15}")
    if 'win_rate' in metrics:
        print(f"{'거래 승률 (Win Rate)':<30} {metrics['win_rate']*100:>20.2f} {'%':>15}")
    if 'avg_pnl' in metrics:
        print(f"{'평균 손익 (Avg PnL)':<30} {metrics['avg_pnl']:>20.2f} {'USDT':>15}")
    if 'total_pnl' in metrics:
        print(f"{'총 손익 (Total PnL)':<30} {metrics['total_pnl']:>20.2f} {'USDT':>15}")
    if 'profit_loss_ratio' in metrics:
        print(f"{'수익/손실 비율':<30} {metrics['profit_loss_ratio']:>20.4f} {'':>15}")
    
    print("="*80)


def calculate_cagr(portfolio_values: pd.Series, start_date: datetime, end_date: datetime) -> float:
    """연평균 복리 수익률 (CAGR) 계산"""
    if len(portfolio_values) == 0:
        return 0.0
    
    total_return = (portfolio_values.iloc[-1] / portfolio_values.iloc[0]) - 1
    years = (end_date - start_date).days / 365.25
    
    if years <= 0:
        return 0.0
    
    cagr = (1 + total_return) ** (1 / years) - 1
    return cagr


def calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 365 * 24) -> float:
    """소르티노 비율 계산 (하방 위험만 고려)"""
    if len(returns) == 0:
        return 0.0
    
    excess_returns = returns - risk_free_rate / periods_per_year
    
    # 하방 변동성 (음수 수익률만 고려)
    downside_returns = excess_returns[excess_returns < 0]
    if len(downside_returns) == 0 or downside_returns.std() == 0:
        return 0.0
    
    downside_std = downside_returns.std()
    sortino = np.sqrt(periods_per_year) * excess_returns.mean() / downside_std
    
    return sortino


def calculate_profit_loss_ratio(trades: pd.DataFrame) -> float:
    """수익/손실 비율 계산"""
    if trades is None or len(trades) == 0 or 'pnl' not in trades.columns:
        return 0.0
    
    winning_trades = trades[trades['pnl'] > 0]
    losing_trades = trades[trades['pnl'] < 0]
    
    if len(winning_trades) == 0 or len(losing_trades) == 0:
        return 0.0
    
    avg_profit = winning_trades['pnl'].mean()
    avg_loss = abs(losing_trades['pnl'].mean())
    
    if avg_loss == 0:
        return 0.0
    
    return avg_profit / avg_loss


def main():
    """메인 실행 함수"""
    try:
        print("\n" + "="*80)
        print("양자-고전 하이브리드 프레임워크 성과 지표 테스트")
        print("="*80)
        
        # 환경 변수 설정
        if not os.getenv("SYNTHESIS_MODEL_PATH"):
            os.environ["SYNTHESIS_MODEL_PATH"] = "D:/AI/Quantum/model/InternVL2_8B"
        
        # 설정 로드
        config = Config()
        config.ensure_directories()
        
        # 데이터 로드
        print("\n[1단계] 데이터 로드 중...")
        market_loader = MarketDataLoader()
        start_date = datetime.strptime(config.MARKET_START_DATE, "%Y-%m-%d")
        end_date = datetime.strptime(config.MARKET_END_DATE, "%Y-%m-%d")
        
        # API 키가 없으면 모의 데이터 사용
        use_mock = not (config.BINANCE_API_KEY and config.BINANCE_API_SECRET)
        market_data = market_loader.fetch_ohlcv(
            symbol=config.MARKET_SYMBOL,
            interval=config.MARKET_INTERVAL,
            start_date=start_date,
            end_date=end_date,
            use_mock=use_mock
        )
        
        if market_data.empty:
            print("[ERROR] 데이터가 비어있습니다.")
            return
        
        # 테스트 모드: 데이터 크기 제한
        if config.TEST_MODE and len(market_data) > config.TEST_DATA_DAYS * 24:
            print(f"테스트 모드: 데이터를 {config.TEST_DATA_DAYS}일로 제한")
            market_data = market_data.tail(config.TEST_DATA_DAYS * 24)
        
        print(f"[OK] 데이터 로드 완료: {len(market_data)}개 행")
        print(f"  기간: {market_data.index[0]} ~ {market_data.index[-1]}")
        
        # 에이전트 초기화
        print("\n[2단계] 에이전트 초기화 중...")
        agent = TSEAgent(config)
        agent.load_models()
        print("[OK] 에이전트 초기화 완료")
        
        # 백테스팅 실행
        print("\n[3단계] 백테스팅 실행 중...")
        backtester = Backtester(
            initial_capital=config.INITIAL_CAPITAL,
            commission_rate=config.COMMISSION_RATE
        )
        
        results = backtester.run(agent, market_data)
        print("[OK] 백테스팅 완료")
        
        # 성능 지표 계산
        print("\n[4단계] 성능 지표 계산 중...")
        metrics = results.get('metrics', {})
        
        # 추가 지표 계산
        portfolio_values = results.get('portfolio_values', pd.DataFrame())
        trades = results.get('trades', pd.DataFrame())
        
        if len(portfolio_values) > 0:
            # CAGR 계산
            if 'timestamp' in portfolio_values.columns:
                start_dt = pd.to_datetime(portfolio_values['timestamp'].iloc[0])
                end_dt = pd.to_datetime(portfolio_values['timestamp'].iloc[-1])
            else:
                start_dt = start_date
                end_dt = end_date
            
            metrics['cagr'] = calculate_cagr(
                portfolio_values['total_value'],
                start_dt,
                end_dt
            )
            
            # 소르티노 비율 계산
            if 'returns' in portfolio_values.columns:
                returns = portfolio_values['returns'].dropna()
                metrics['sortino_ratio'] = calculate_sortino_ratio(returns)
        
        # 수익/손실 비율 계산
        if len(trades) > 0:
            metrics['profit_loss_ratio'] = calculate_profit_loss_ratio(trades)
        
        # 결과 출력
        print_performance_table(metrics)
        
        # 결과 저장
        print("\n[5단계] 결과 저장 중...")
        results_dir = config.RESULTS_DIR
        results_dir.mkdir(parents=True, exist_ok=True)
        
        # 성능 지표 저장
        metrics_file = results_dir / "performance_metrics.txt"
        with open(metrics_file, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("백테스팅 성과 지표 결과\n")
            f.write("="*80 + "\n\n")
            for key, value in metrics.items():
                if isinstance(value, float):
                    f.write(f"{key}: {value:.4f}\n")
                else:
                    f.write(f"{key}: {value}\n")
        
        print(f"[OK] 성능 지표 저장: {metrics_file}")
        
        # 포트폴리오 가치 저장
        if len(portfolio_values) > 0:
            portfolio_file = results_dir / "portfolio_values.csv"
            portfolio_values.to_csv(portfolio_file, encoding='utf-8', index=False)
            print(f"[OK] 포트폴리오 가치 저장: {portfolio_file}")
        
        # 거래 내역 저장
        if len(trades) > 0:
            trades_file = results_dir / "trades.csv"
            trades.to_csv(trades_file, encoding='utf-8', index=False)
            print(f"[OK] 거래 내역 저장: {trades_file}")
        
        print("\n" + "="*80)
        print("성과 지표 테스트 완료!")
        print("="*80)
        
    except Exception as e:
        logger.error(f"성과 지표 테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()

