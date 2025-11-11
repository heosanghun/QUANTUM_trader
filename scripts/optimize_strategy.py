"""전략 최적화 스크립트

승률 향상 및 변동성 감소를 위한 전략 최적화
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from config.model_config import TriageModelConfig
from src.classical_ai.triage.router import DynamicRouter
from src.utils.logger import logger

def optimize_confidence_threshold():
    """신뢰도 임계값 최적화"""
    print("=" * 80)
    print("신뢰도 임계값 최적화")
    print("=" * 80)
    
    config = Config()
    current_threshold = config.TRIAGE_CONFIDENCE_THRESHOLD
    
    print(f"\n현재 설정:")
    print(f"  - 신뢰도 임계값: {current_threshold}")
    print(f"  - 높은 신뢰도: >= {current_threshold} → 직접 실행")
    print(f"  - 낮은 신뢰도: < {current_threshold} → Synthesis 계층 사용")
    
    # 최적화 제안
    print(f"\n최적화 제안:")
    print(f"  1. 임계값을 높이면 (예: 0.90):")
    print(f"     - 더 확실한 경우만 직접 실행")
    print(f"     - Synthesis 계층 사용 빈도 증가")
    print(f"     - 거래 빈도 감소, 품질 향상 가능")
    
    print(f"  2. 임계값을 낮추면 (예: 0.70):")
    print(f"     - 더 많은 경우 직접 실행")
    print(f"     - 거래 빈도 증가, 속도 향상")
    print(f"     - 품질 저하 가능")
    
    # 권장 설정
    recommended_threshold = 0.85
    if current_threshold != recommended_threshold:
        print(f"\n권장 설정: {recommended_threshold}")
        print(f"  이 값은 논문에서 사용한 값과 유사하며, 균형잡힌 성과를 제공합니다.")
    
    return recommended_threshold

def optimize_position_sizing():
    """포지션 크기 최적화"""
    print("\n" + "=" * 80)
    print("포지션 크기 최적화")
    print("=" * 80)
    
    print(f"\n현재 설정:")
    print(f"  - 기본 거래 수량: 0.1 BTC (고정)")
    
    print(f"\n최적화 제안:")
    print(f"  1. 신뢰도 기반 포지션 크기:")
    print(f"     - 높은 신뢰도: 더 큰 포지션")
    print(f"     - 낮은 신뢰도: 더 작은 포지션")
    
    print(f"  2. 켈리 기준 (Kelly Criterion):")
    print(f"     - 승률과 수익률 기반 최적 포지션 크기 계산")
    
    print(f"  3. 고정 비율:")
    print(f"     - 자본의 일정 비율 (예: 10%)")
    
    return {
        'base_quantity': 0.1,
        'confidence_multiplier': True,
        'max_position_pct': 0.1  # 최대 자본의 10%
    }

def optimize_risk_management():
    """리스크 관리 최적화"""
    print("\n" + "=" * 80)
    print("리스크 관리 최적화")
    print("=" * 80)
    
    print(f"\n현재 설정:")
    print(f"  - 손절/익절: 없음")
    print(f"  - 최대 낙폭 제한: 없음")
    
    print(f"\n최적화 제안:")
    print(f"  1. 손절 (Stop Loss):")
    print(f"     - -5% 손실 시 자동 매도")
    print(f"     - 변동성 감소 효과")
    
    print(f"  2. 익절 (Take Profit):")
    print(f"     - +10% 수익 시 자동 매도")
    print(f"     - 수익 실현 보장")
    
    print(f"  3. 최대 낙폭 제한:")
    print(f"     - MDD 20% 초과 시 거래 중단")
    print(f"     - 리스크 관리 강화")
    
    return {
        'stop_loss_pct': 0.05,  # 5% 손절
        'take_profit_pct': 0.10,  # 10% 익절
        'max_drawdown_limit': 0.20  # 20% 최대 낙폭 제한
    }

def generate_optimization_config():
    """최적화 설정 파일 생성"""
    print("\n" + "=" * 80)
    print("최적화 설정 생성")
    print("=" * 80)
    
    # 최적화된 설정
    confidence_threshold = optimize_confidence_threshold()
    position_config = optimize_position_sizing()
    risk_config = optimize_risk_management()
    
    # 설정 파일 내용
    config_content = f"""# 전략 최적화 설정

# 신뢰도 임계값
CONFIDENCE_THRESHOLD = {confidence_threshold}

# 포지션 크기 설정
POSITION_SIZING = {{
    'base_quantity': {position_config['base_quantity']},
    'confidence_multiplier': {position_config['confidence_multiplier']},
    'max_position_pct': {position_config['max_position_pct']}
}}

# 리스크 관리 설정
RISK_MANAGEMENT = {{
    'stop_loss_pct': {risk_config['stop_loss_pct']},
    'take_profit_pct': {risk_config['take_profit_pct']},
    'max_drawdown_limit': {risk_config['max_drawdown_limit']}
}}
"""
    
    # 파일 저장
    config_file = Path(__file__).parent.parent / "config" / "strategy_optimization.py"
    config_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_file, 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print(f"\n[OK] 최적화 설정 파일 생성: {config_file}")
    
    return {
        'confidence_threshold': confidence_threshold,
        'position_sizing': position_config,
        'risk_management': risk_config
    }

def main():
    """메인 함수"""
    print("=" * 80)
    print("전략 최적화")
    print("=" * 80)
    
    # 최적화 실행
    optimization_config = generate_optimization_config()
    
    print("\n" + "=" * 80)
    print("최적화 완료!")
    print("=" * 80)
    print("\n다음 단계:")
    print("  1. config/strategy_optimization.py 파일 확인")
    print("  2. agent.py에서 최적화 설정 적용")
    print("  3. 백테스팅 재실행하여 성과 비교")
    
    print("\n주요 개선 사항:")
    print(f"  - 신뢰도 임계값: {optimization_config['confidence_threshold']}")
    print(f"  - 손절: {optimization_config['risk_management']['stop_loss_pct']*100}%")
    print(f"  - 익절: {optimization_config['risk_management']['take_profit_pct']*100}%")
    print(f"  - 최대 낙폭 제한: {optimization_config['risk_management']['max_drawdown_limit']*100}%")

if __name__ == "__main__":
    main()

