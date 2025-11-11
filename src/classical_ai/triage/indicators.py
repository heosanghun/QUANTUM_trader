"""기술적 지표 계산 모듈

약 50개의 기술적 지표를 계산합니다.
"""

import sys
from pathlib import Path
from typing import List, Optional
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    import ta
except ImportError:
    ta = None

from src.utils.logger import logger


class TechnicalIndicators:
    """기술적 지표 계산 클래스
    
    약 50개의 기술적 지표를 계산합니다.
    """
    
    def __init__(self, use_ta_lib: bool = True):
        """초기화
        
        Args:
            use_ta_lib: ta 라이브러리 사용 여부
        """
        self.use_ta_lib = use_ta_lib and ta is not None
        if not self.use_ta_lib:
            logger.warning("ta 라이브러리를 사용할 수 없습니다. 기본 구현을 사용합니다.")
    
    def calculate_all_indicators(self, ohlcv: pd.DataFrame) -> pd.DataFrame:
        """모든 기술적 지표 계산
        
        Args:
            ohlcv: OHLCV 데이터프레임
        
        Returns:
            pd.DataFrame: 지표가 추가된 데이터프레임
        """
        try:
            if ohlcv.empty or len(ohlcv) < 10:
                logger.warning("데이터가 너무 적어 기술적 지표를 계산할 수 없습니다.")
                return ohlcv.copy()
            
            logger.info("기술적 지표 계산 시작")
            
            df = ohlcv.copy()
            
            # 이동평균
            df = self._add_moving_averages(df)
            
            # RSI
            df = self._add_rsi(df)
            
            # MACD
            df = self._add_macd(df)
            
            # 볼린저 밴드
            df = self._add_bollinger_bands(df)
            
            # 스토캐스틱
            df = self._add_stochastic(df)
            
            # ADX
            df = self._add_adx(df)
            
            # OBV
            df = self._add_obv(df)
            
            # ATR
            df = self._add_atr(df)
            
            # CCI
            df = self._add_cci(df)
            
            # 기타 지표들
            df = self._add_momentum_indicators(df)
            df = self._add_volume_indicators(df)
            df = self._add_volatility_indicators(df)
            
            logger.info(f"기술적 지표 계산 완료: {len(df.columns)}개 컬럼")
            return df
            
        except Exception as e:
            logger.error(f"기술적 지표 계산 중 오류 발생: {e}")
            raise
    
    def _add_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """이동평균 추가"""
        periods = [5, 10, 20, 50, 100, 200]
        
        for period in periods:
            df[f'ma_{period}'] = self.calculate_ma(df['close'], period)
            df[f'ema_{period}'] = self.calculate_ema(df['close'], period)
        
        # MA 교차 신호
        df['ma_cross_5_20'] = (df['ma_5'] > df['ma_20']).astype(int)
        df['ma_cross_20_50'] = (df['ma_20'] > df['ma_50']).astype(int)
        
        return df
    
    def calculate_ma(self, prices: pd.Series, window: int) -> pd.Series:
        """이동평균 계산"""
        return prices.rolling(window=window).mean()
    
    def calculate_ema(self, prices: pd.Series, window: int) -> pd.Series:
        """지수 이동평균 계산"""
        return prices.ewm(span=window, adjust=False).mean()
    
    def _add_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """RSI 추가"""
        df['rsi'] = self.calculate_rsi(df['close'], period)
        df['rsi_signal'] = (df['rsi'] > 70).astype(int) - (df['rsi'] < 30).astype(int)
        return df
    
    def calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """RSI 계산"""
        if self.use_ta_lib:
            return ta.momentum.RSIIndicator(prices, window=window).rsi()
        
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _add_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """MACD 추가"""
        if self.use_ta_lib:
            macd = ta.trend.MACD(df['close'])
            df['macd'] = macd.macd()
            df['macd_signal'] = macd.macd_signal()
            df['macd_hist'] = macd.macd_diff()
        else:
            ema_12 = df['close'].ewm(span=12, adjust=False).mean()
            ema_26 = df['close'].ewm(span=26, adjust=False).mean()
            df['macd'] = ema_12 - ema_26
            df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
            df['macd_hist'] = df['macd'] - df['macd_signal']
        
        df['macd_cross'] = (df['macd'] > df['macd_signal']).astype(int)
        return df
    
    def _add_bollinger_bands(self, df: pd.DataFrame, period: int = 20, std: float = 2.0) -> pd.DataFrame:
        """볼린저 밴드 추가"""
        if self.use_ta_lib:
            bb = ta.volatility.BollingerBands(df['close'], window=period, window_dev=std)
            df['bb_upper'] = bb.bollinger_hband()
            df['bb_middle'] = bb.bollinger_mavg()
            df['bb_lower'] = bb.bollinger_lband()
        else:
            ma = df['close'].rolling(window=period).mean()
            std_dev = df['close'].rolling(window=period).std()
            df['bb_upper'] = ma + (std_dev * std)
            df['bb_middle'] = ma
            df['bb_lower'] = ma - (std_dev * std)
        
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
        return df
    
    def _add_stochastic(self, df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
        """스토캐스틱 추가"""
        if self.use_ta_lib:
            stoch = ta.momentum.StochasticOscillator(
                df['high'], df['low'], df['close'],
                window=k_period, smooth_window=d_period
            )
            df['stoch_k'] = stoch.stoch()
            df['stoch_d'] = stoch.stoch_signal()
        else:
            low_min = df['low'].rolling(window=k_period).min()
            high_max = df['high'].rolling(window=k_period).max()
            df['stoch_k'] = 100 * ((df['close'] - low_min) / (high_max - low_min))
            df['stoch_d'] = df['stoch_k'].rolling(window=d_period).mean()
        
        return df
    
    def _add_adx(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """ADX 추가"""
        if self.use_ta_lib:
            adx = ta.trend.ADXIndicator(df['high'], df['low'], df['close'], window=period)
            df['adx'] = adx.adx()
            df['adx_pos'] = adx.adx_pos()
            df['adx_neg'] = adx.adx_neg()
        else:
            # 간단한 ADX 구현
            plus_dm = df['high'].diff()
            minus_dm = -df['low'].diff()
            plus_dm[plus_dm < 0] = 0
            minus_dm[minus_dm < 0] = 0
            
            tr = self._calculate_tr(df)
            atr = tr.rolling(window=period).mean()
            
            plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
            minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
            
            dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
            df['adx'] = dx.rolling(window=period).mean()
            df['adx_pos'] = plus_di
            df['adx_neg'] = minus_di
        
        return df
    
    def _add_obv(self, df: pd.DataFrame) -> pd.DataFrame:
        """OBV 추가"""
        if self.use_ta_lib:
            df['obv'] = ta.volume.OnBalanceVolumeIndicator(df['close'], df['volume']).on_balance_volume()
        else:
            obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
            df['obv'] = obv
        
        return df
    
    def _add_atr(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """ATR 추가"""
        if self.use_ta_lib:
            df['atr'] = ta.volatility.AverageTrueRange(
                df['high'], df['low'], df['close'], window=period
            ).average_true_range()
        else:
            tr = self._calculate_tr(df)
            df['atr'] = tr.rolling(window=period).mean()
        
        return df
    
    def _add_cci(self, df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
        """CCI 추가"""
        if self.use_ta_lib:
            df['cci'] = ta.trend.CCIIndicator(
                df['high'], df['low'], df['close'], window=period
            ).cci()
        else:
            tp = (df['high'] + df['low'] + df['close']) / 3
            sma = tp.rolling(window=period).mean()
            mad = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
            df['cci'] = (tp - sma) / (0.015 * mad)
        
        return df
    
    def _add_momentum_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """모멘텀 지표 추가"""
        # 가격 변화율
        for period in [1, 5, 10, 20]:
            df[f'price_change_{period}'] = df['close'].pct_change(period)
        
        # 모멘텀
        for period in [5, 10, 20]:
            df[f'momentum_{period}'] = df['close'] - df['close'].shift(period)
        
        # ROC (Rate of Change)
        for period in [5, 10, 20]:
            df[f'roc_{period}'] = ((df['close'] - df['close'].shift(period)) / df['close'].shift(period)) * 100
        
        return df
    
    def _add_volume_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """거래량 지표 추가"""
        # 거래량 이동평균
        for period in [5, 10, 20]:
            df[f'volume_ma_{period}'] = df['volume'].rolling(window=period).mean()
        
        # 거래량 비율
        df['volume_ratio'] = df['volume'] / df['volume'].rolling(window=20).mean()
        
        # VWAP (Volume Weighted Average Price)
        df['vwap'] = (df['close'] * df['volume']).cumsum() / df['volume'].cumsum()
        
        return df
    
    def _add_volatility_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """변동성 지표 추가"""
        # 표준편차
        for period in [5, 10, 20]:
            df[f'std_{period}'] = df['close'].rolling(window=period).std()
        
        # 변동률
        df['volatility'] = df['close'].pct_change().rolling(window=20).std() * np.sqrt(24)  # 연율화
        
        return df
    
    def _calculate_tr(self, df: pd.DataFrame) -> pd.Series:
        """True Range 계산"""
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        return tr

