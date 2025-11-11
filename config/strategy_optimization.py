# 전략 최적화 설정

# 신뢰도 임계값
CONFIDENCE_THRESHOLD = 0.85

# 포지션 크기 설정
POSITION_SIZING = {
    'base_quantity': 0.1,
    'confidence_multiplier': True,
    'max_position_pct': 0.1
}

# 리스크 관리 설정
RISK_MANAGEMENT = {
    'stop_loss_pct': 0.05,
    'take_profit_pct': 0.1,
    'max_drawdown_limit': 0.2
}
