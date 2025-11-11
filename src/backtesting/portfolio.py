"""포트폴리오 관리 모듈

포트폴리오 상태를 추적하고 관리합니다.
"""

import sys
from pathlib import Path
from typing import Dict, Optional
import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from datetime import datetime

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


@dataclass
class Position:
    """포지션 정보"""
    symbol: str
    quantity: float
    entry_price: float
    entry_time: datetime
    current_price: float = 0.0
    
    @property
    def value(self) -> float:
        """포지션 가치"""
        return self.quantity * self.current_price
    
    @property
    def pnl(self) -> float:
        """손익"""
        return (self.current_price - self.entry_price) * self.quantity
    
    @property
    def pnl_pct(self) -> float:
        """손익률 (%)"""
        if self.entry_price == 0:
            return 0.0
        return ((self.current_price - self.entry_price) / self.entry_price) * 100


@dataclass
class Portfolio:
    """포트폴리오 클래스"""
    initial_capital: float
    commission_rate: float = 0.001
    cash: Optional[float] = None
    positions: Dict[str, Position] = field(default_factory=dict)
    history: list = field(default_factory=list)
    
    def __post_init__(self):
        """초기화 후 처리"""
        if self.cash is None:
            self.cash = self.initial_capital
    
    def update_price(self, symbol: str, price: float) -> None:
        """가격 업데이트
        
        Args:
            symbol: 심볼
            price: 현재 가격
        """
        if symbol in self.positions:
            self.positions[symbol].current_price = price
    
    def get_avg_cost(self, symbol: str) -> float:
        """평균 매수가 조회
        
        Args:
            symbol: 심볼
        
        Returns:
            float: 평균 매수가 (포지션이 없으면 0)
        """
        if symbol in self.positions:
            return self.positions[symbol].entry_price
        return 0.0
    
    def buy(
        self,
        symbol: str,
        quantity: float,
        price: float,
        timestamp: datetime
    ) -> bool:
        """매수
        
        Args:
            symbol: 심볼
            quantity: 수량
            price: 가격
            timestamp: 시간
        
        Returns:
            bool: 성공 여부
        """
        try:
            cost = quantity * price
            commission = cost * self.commission_rate
            total_cost = cost + commission
            
            if total_cost > self.cash:
                logger.warning(f"잔고 부족: 필요={total_cost:.2f}, 보유={self.cash:.2f}")
                return False
            
            # 포지션 추가 또는 업데이트
            if symbol in self.positions:
                # 기존 포지션에 추가
                pos = self.positions[symbol]
                total_quantity = pos.quantity + quantity
                total_cost_old = pos.quantity * pos.entry_price
                avg_price = (total_cost_old + cost) / total_quantity
                
                pos.quantity = total_quantity
                pos.entry_price = avg_price
                pos.current_price = price
            else:
                # 새 포지션
                self.positions[symbol] = Position(
                    symbol=symbol,
                    quantity=quantity,
                    entry_price=price,
                    entry_time=timestamp,
                    current_price=price
                )
            
            self.cash -= total_cost
            
            # 기록
            self.history.append({
                'timestamp': timestamp,
                'action': 'buy',
                'symbol': symbol,
                'quantity': quantity,
                'price': price,
                'cost': total_cost
            })
            
            logger.debug(f"매수 완료: {symbol} {quantity} @ {price}")
            return True
            
        except Exception as e:
            logger.error(f"매수 중 오류 발생: {e}")
            return False
    
    def sell(
        self,
        symbol: str,
        quantity: float,
        price: float,
        timestamp: datetime
    ) -> bool:
        """매도
        
        Args:
            symbol: 심볼
            quantity: 수량
            price: 가격
            timestamp: 시간
        
        Returns:
            bool: 성공 여부
        """
        try:
            if symbol not in self.positions:
                logger.warning(f"포지션이 없습니다: {symbol}")
                return False
            
            pos = self.positions[symbol]
            
            if quantity > pos.quantity:
                logger.warning(f"보유 수량 부족: 필요={quantity}, 보유={pos.quantity}")
                quantity = pos.quantity
            
            # 매도
            revenue = quantity * price
            commission = revenue * self.commission_rate
            net_revenue = revenue - commission
            
            self.cash += net_revenue
            
            # 포지션 업데이트
            pos.quantity -= quantity
            pos.current_price = price
            
            if pos.quantity <= 0:
                del self.positions[symbol]
            
            # 기록
            pnl = (price - pos.entry_price) * quantity
            self.history.append({
                'timestamp': timestamp,
                'action': 'sell',
                'symbol': symbol,
                'quantity': quantity,
                'price': price,
                'revenue': net_revenue,
                'pnl': pnl
            })
            
            logger.debug(f"매도 완료: {symbol} {quantity} @ {price}, PnL={pnl:.2f}")
            return True
            
        except Exception as e:
            logger.error(f"매도 중 오류 발생: {e}")
            return False
    
    @property
    def total_value(self) -> float:
        """총 자산 가치"""
        positions_value = sum(pos.value for pos in self.positions.values())
        return self.cash + positions_value
    
    @property
    def total_pnl(self) -> float:
        """총 손익"""
        return self.total_value - self.initial_capital
    
    @property
    def total_pnl_pct(self) -> float:
        """총 손익률 (%)"""
        if self.initial_capital == 0:
            return 0.0
        return (self.total_pnl / self.initial_capital) * 100
    
    def get_snapshot(self, timestamp: datetime) -> dict:
        """포트폴리오 스냅샷
        
        Args:
            timestamp: 시간
        
        Returns:
            dict: 스냅샷 정보
        """
        return {
            'timestamp': timestamp,
            'cash': self.cash,
            'positions_value': sum(pos.value for pos in self.positions.values()),
            'total_value': self.total_value,
            'total_pnl': self.total_pnl,
            'total_pnl_pct': self.total_pnl_pct,
            'num_positions': len(self.positions)
        }

