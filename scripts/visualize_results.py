"""백테스팅 결과 시각화 스크립트"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'Malgun Gothic'  # Windows 한글 폰트
matplotlib.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지

from config.config import Config
from src.backtesting.metrics import PerformanceMetrics

def load_results():
    """결과 데이터 로드"""
    config = Config()
    results_dir = config.RESULTS_DIR
    
    # 포트폴리오 가치
    portfolio_file = results_dir / "portfolio_values.csv"
    if not portfolio_file.exists():
        print(f"포트폴리오 가치 파일이 없습니다: {portfolio_file}")
        return None, None, None
    
    portfolio_df = pd.read_csv(portfolio_file, index_col='timestamp', parse_dates=True)
    
    # 거래 내역
    trades_file = results_dir / "trades.csv"
    trades_df = None
    if trades_file.exists():
        trades_df = pd.read_csv(trades_file, parse_dates=['timestamp'])
    
    # 성능 지표
    metrics_file = results_dir / "performance_metrics.txt"
    metrics = {}
    if metrics_file.exists():
        with open(metrics_file, 'r', encoding='utf-8') as f:
            for line in f:
                if ':' in line:
                    key, value = line.strip().split(':', 1)
                    try:
                        metrics[key.strip()] = float(value.strip())
                    except:
                        pass
    
    return portfolio_df, trades_df, metrics

def plot_portfolio_value(portfolio_df, save_path=None):
    """포트폴리오 가치 변화 그래프"""
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    # 1. 총 자산 가치
    axes[0].plot(portfolio_df.index, portfolio_df['total_value'], 
                 label='총 자산 가치', linewidth=2, color='blue')
    axes[0].axhline(y=portfolio_df['total_value'].iloc[0], 
                    color='gray', linestyle='--', alpha=0.5, label='초기 자본')
    axes[0].set_title('포트폴리오 총 자산 가치 변화', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('날짜')
    axes[0].set_ylabel('자산 가치 (USDT)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # 2. 수익률
    initial_value = portfolio_df['total_value'].iloc[0]
    returns = ((portfolio_df['total_value'] - initial_value) / initial_value) * 100
    axes[1].plot(portfolio_df.index, returns, 
                 label='누적 수익률', linewidth=2, color='green')
    axes[1].axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    axes[1].set_title('누적 수익률 (%)', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('날짜')
    axes[1].set_ylabel('수익률 (%)')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"그래프 저장: {save_path}")
    else:
        plt.show()
    
    plt.close()

def plot_trades(trades_df, portfolio_df, save_path=None):
    """거래 내역 시각화"""
    if trades_df is None or len(trades_df) == 0:
        print("거래 내역이 없습니다.")
        return
    
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    # 가격 차트에 거래 포인트 표시
    if 'close' in portfolio_df.columns:
        axes[0].plot(portfolio_df.index, portfolio_df['close'], 
                     label='가격', alpha=0.5, color='gray')
    
    # 매수 포인트
    buy_trades = trades_df[trades_df['action'] == 'buy']
    if len(buy_trades) > 0:
        axes[0].scatter(buy_trades['timestamp'], buy_trades['price'], 
                       marker='^', color='green', s=50, label='매수', zorder=5)
    
    # 매도 포인트
    sell_trades = trades_df[trades_df['action'] == 'sell']
    if len(sell_trades) > 0:
        axes[0].scatter(sell_trades['timestamp'], sell_trades['price'], 
                       marker='v', color='red', s=50, label='매도', zorder=5)
    
    axes[0].set_title('거래 포인트', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('날짜')
    axes[0].set_ylabel('가격 (USDT)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # 손익 분포
    if 'pnl' in trades_df.columns:
        pnl_data = trades_df[trades_df['pnl'] != 0]['pnl']
        if len(pnl_data) > 0:
            axes[1].hist(pnl_data, bins=50, alpha=0.7, color='blue', edgecolor='black')
            axes[1].axvline(x=0, color='red', linestyle='--', linewidth=2, label='손익 분기점')
            axes[1].set_title('거래 손익 분포', fontsize=14, fontweight='bold')
            axes[1].set_xlabel('손익 (USDT)')
            axes[1].set_ylabel('빈도')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"그래프 저장: {save_path}")
    else:
        plt.show()
    
    plt.close()

def plot_metrics_comparison(metrics, save_path=None):
    """성과 지표 비교 차트"""
    if not metrics:
        print("성과 지표가 없습니다.")
        return
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # 주요 지표
    key_metrics = {
        'sharpe_ratio': '샤프 비율',
        'total_return': '누적 수익률 (%)',
        'max_drawdown': '최대 낙폭 (%)',
        'win_rate': '승률 (%)'
    }
    
    values = []
    labels = []
    for key, label in key_metrics.items():
        if key in metrics:
            values.append(metrics[key])
            labels.append(label)
    
    if values:
        colors = ['green' if v > 0 else 'red' for v in values]
        axes[0].barh(labels, values, color=colors, alpha=0.7)
        axes[0].axvline(x=0, color='black', linestyle='-', linewidth=1)
        axes[0].set_title('주요 성과 지표', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('값')
        axes[0].grid(True, alpha=0.3, axis='x')
    
    # 거래 통계
    trade_metrics = {
        'num_trades': '총 거래 횟수',
        'avg_pnl': '평균 손익 (USDT)',
        'total_pnl': '총 손익 (USDT)'
    }
    
    trade_values = []
    trade_labels = []
    for key, label in trade_metrics.items():
        if key in metrics:
            trade_values.append(metrics[key])
            trade_labels.append(label)
    
    if trade_values:
        axes[1].bar(trade_labels, trade_values, alpha=0.7, color='blue')
        axes[1].set_title('거래 통계', fontsize=14, fontweight='bold')
        axes[1].set_ylabel('값')
        axes[1].tick_params(axis='x', rotation=45)
        axes[1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"그래프 저장: {save_path}")
    else:
        plt.show()
    
    plt.close()

def generate_report(portfolio_df, trades_df, metrics, save_path=None):
    """종합 리포트 생성"""
    report = []
    report.append("=" * 80)
    report.append("백테스팅 성과 리포트")
    report.append("=" * 80)
    report.append("")
    
    # 기본 정보
    report.append("## 기본 정보")
    report.append(f"- 백테스팅 기간: {portfolio_df.index[0]} ~ {portfolio_df.index[-1]}")
    report.append(f"- 총 거래일: {len(portfolio_df)}일")
    report.append(f"- 초기 자본: {portfolio_df['total_value'].iloc[0]:,.2f} USDT")
    report.append(f"- 최종 자산: {portfolio_df['total_value'].iloc[-1]:,.2f} USDT")
    report.append("")
    
    # 성과 지표
    report.append("## 성과 지표")
    if metrics:
        report.append(f"- 누적 수익률: {metrics.get('total_return', 0):.2f}%")
        report.append(f"- 연평균 복리 수익률 (CAGR): {metrics.get('cagr', 0):.2f}%")
        report.append(f"- 샤프 비율: {metrics.get('sharpe_ratio', 0):.4f}")
        report.append(f"- 최대 낙폭 (MDD): {metrics.get('max_drawdown', 0):.2f}%")
        report.append(f"- 변동성: {metrics.get('volatility', 0):.2f}%")
        report.append(f"- 소르티노 비율: {metrics.get('sortino_ratio', 0):.4f}")
    report.append("")
    
    # 거래 통계
    report.append("## 거래 통계")
    if trades_df is not None and len(trades_df) > 0:
        report.append(f"- 총 거래 횟수: {len(trades_df)}회")
        buy_count = len(trades_df[trades_df['action'] == 'buy'])
        sell_count = len(trades_df[trades_df['action'] == 'sell'])
        report.append(f"  - 매수: {buy_count}회")
        report.append(f"  - 매도: {sell_count}회")
        
        if 'pnl' in trades_df.columns:
            profitable = len(trades_df[trades_df['pnl'] > 0])
            report.append(f"- 승률: {metrics.get('win_rate', 0):.2f}% ({profitable}/{len(trades_df)})")
            report.append(f"- 평균 손익: {metrics.get('avg_pnl', 0):.2f} USDT")
            report.append(f"- 총 손익: {metrics.get('total_pnl', 0):.2f} USDT")
    else:
        report.append("- 거래 내역 없음")
    report.append("")
    
    # 분석
    report.append("## 분석")
    if metrics:
        sharpe = metrics.get('sharpe_ratio', 0)
        if sharpe > 2:
            report.append("- ✅ 샤프 비율이 우수합니다 (2 이상)")
        elif sharpe > 1:
            report.append("- ⚠️ 샤프 비율이 양수이지만 개선 여지가 있습니다")
        else:
            report.append("- ❌ 샤프 비율이 낮습니다. 전략 개선이 필요합니다")
        
        mdd = metrics.get('max_drawdown', 0)
        if mdd < 20:
            report.append("- ✅ 최대 낙폭이 낮습니다 (20% 미만)")
        elif mdd < 40:
            report.append("- ⚠️ 최대 낙폭이 보통 수준입니다")
        else:
            report.append("- ❌ 최대 낙폭이 높습니다. 리스크 관리가 필요합니다")
        
        win_rate = metrics.get('win_rate', 0)
        if win_rate > 50:
            report.append("- ✅ 승률이 높습니다 (50% 이상)")
        elif win_rate > 30:
            report.append("- ⚠️ 승률이 보통 수준입니다")
        else:
            report.append("- ❌ 승률이 낮습니다. 전략 개선이 필요합니다")
    
    report.append("")
    report.append("=" * 80)
    
    report_text = "\n".join(report)
    
    if save_path:
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        print(f"리포트 저장: {save_path}")
    else:
        print(report_text)
    
    return report_text

def main():
    """메인 함수"""
    print("=" * 80)
    print("백테스팅 결과 시각화")
    print("=" * 80)
    
    # 결과 로드
    print("\n[1단계] 결과 데이터 로드 중...")
    portfolio_df, trades_df, metrics = load_results()
    
    if portfolio_df is None:
        print("결과 데이터를 로드할 수 없습니다.")
        return
    
    print(f"[OK] 데이터 로드 완료")
    print(f"  - 포트폴리오 데이터: {len(portfolio_df)}개 행")
    print(f"  - 거래 내역: {len(trades_df) if trades_df is not None else 0}개")
    
    # 저장 경로
    config = Config()
    results_dir = config.RESULTS_DIR
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # 그래프 생성
    print("\n[2단계] 그래프 생성 중...")
    
    # 1. 포트폴리오 가치 그래프
    portfolio_plot = results_dir / "portfolio_value_chart.png"
    plot_portfolio_value(portfolio_df, save_path=portfolio_plot)
    
    # 2. 거래 내역 그래프
    if trades_df is not None and len(trades_df) > 0:
        trades_plot = results_dir / "trades_chart.png"
        plot_trades(trades_df, portfolio_df, save_path=trades_plot)
    
    # 3. 성과 지표 비교
    if metrics:
        metrics_plot = results_dir / "metrics_comparison.png"
        plot_metrics_comparison(metrics, save_path=metrics_plot)
    
    print("[OK] 그래프 생성 완료")
    
    # 리포트 생성
    print("\n[3단계] 리포트 생성 중...")
    report_file = results_dir / "performance_report.txt"
    generate_report(portfolio_df, trades_df, metrics, save_path=report_file)
    print("[OK] 리포트 생성 완료")
    
    print("\n" + "=" * 80)
    print("시각화 완료!")
    print("=" * 80)
    print(f"\n생성된 파일:")
    print(f"  - 포트폴리오 가치 그래프: {portfolio_plot}")
    if trades_df is not None and len(trades_df) > 0:
        print(f"  - 거래 내역 그래프: {trades_plot}")
    if metrics:
        print(f"  - 성과 지표 비교: {metrics_plot}")
    print(f"  - 성과 리포트: {report_file}")

if __name__ == "__main__":
    main()

