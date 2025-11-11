"""실제 시세 데이터 다운로드 스크립트

Binance API를 사용하여 실제 시세 데이터를 다운로드하고 저장합니다.
API 키가 없으면 공개 데이터 소스에서 다운로드를 시도합니다.
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from datetime import datetime, timedelta
import pandas as pd
import requests
from config.config import Config
from src.utils.logger import logger

def download_from_binance_api(symbol: str, interval: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """Binance API를 사용하여 데이터 다운로드"""
    try:
        from binance.client import Client
        from config.config import Config
        
        api_key = Config.BINANCE_API_KEY
        api_secret = Config.BINANCE_API_SECRET
        
        if not api_key or not api_secret:
            logger.warning("Binance API 키가 없습니다. 공개 데이터 소스 사용")
            return None
        
        client = Client(api_key, api_secret)
        
        logger.info(f"Binance API에서 데이터 다운로드 중: {symbol} {interval}")
        
        # Binance API 호출
        klines = client.get_historical_klines(
            symbol=symbol,
            interval=interval,
            start_str=start_date.strftime("%d %b %Y %H:%M:%S"),
            end_str=end_date.strftime("%d %b %Y %H:%M:%S")
        )
        
        if not klines:
            logger.warning("데이터가 없습니다.")
            return None
        
        # 데이터프레임 생성
        df = pd.DataFrame(klines, columns=[
            'timestamp', 'open', 'high', 'low', 'close', 'volume',
            'close_time', 'quote_volume', 'trades', 'taker_buy_base',
            'taker_buy_quote', 'ignore'
        ])
        
        # 데이터 타입 변환
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        
        # 필요한 컬럼만 선택
        df = df[['open', 'high', 'low', 'close', 'volume']].astype(float)
        df.sort_index(inplace=True)
        
        logger.info(f"데이터 다운로드 완료: {len(df)}개 행")
        return df
        
    except Exception as e:
        logger.error(f"Binance API 다운로드 실패: {e}")
        return None

def download_from_public_source(symbol: str, interval: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """공개 데이터 소스에서 데이터 다운로드 (예: CryptoCompare)"""
    try:
        logger.info(f"공개 데이터 소스에서 다운로드 시도: {symbol} {interval}")
        
        # CryptoCompare API (무료, 제한적)
        # 참고: 실제로는 API 키가 필요할 수 있습니다
        base_url = "https://min-api.cryptocompare.com/data/v2/histohour"
        
        # 심볼 변환 (BTCUSDT -> BTC)
        base_symbol = symbol.replace('USDT', '').replace('USD', '')
        
        params = {
            'fsym': base_symbol,
            'tsym': 'USD',
            'limit': 2000,  # 최대 2000개
            'toTs': int(end_date.timestamp())
        }
        
        response = requests.get(base_url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('Response') == 'Success' and 'Data' in data:
                records = data['Data']['Data']
                
                df = pd.DataFrame(records)
                df['timestamp'] = pd.to_datetime(df['time'], unit='s')
                df.set_index('timestamp', inplace=True)
                
                # 컬럼명 변환
                df = df.rename(columns={
                    'open': 'open',
                    'high': 'high',
                    'low': 'low',
                    'close': 'close',
                    'volumefrom': 'volume'
                })
                
                df = df[['open', 'high', 'low', 'close', 'volume']]
                
                # 날짜 필터링
                df = df[(df.index >= start_date) & (df.index <= end_date)]
                
                if not df.empty:
                    logger.info(f"공개 데이터 소스에서 다운로드 완료: {len(df)}개 행")
                    return df
        
        logger.warning("공개 데이터 소스에서 데이터를 가져올 수 없습니다.")
        return None
        
    except Exception as e:
        logger.error(f"공개 데이터 소스 다운로드 실패: {e}")
        return None

def generate_sample_real_data(symbol: str, interval: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """실제 데이터 형식의 샘플 데이터 생성 (테스트용)
    
    실제 데이터가 없을 때 사용할 수 있는 더 현실적인 샘플 데이터를 생성합니다.
    """
    logger.info(f"샘플 데이터 생성 중: {symbol} {interval}")
    
    # 시간 간격 설정
    if interval == '1h':
        freq = '1H'
    elif interval == '4h':
        freq = '4H'
    elif interval == '1d':
        freq = '1D'
    else:
        freq = '1H'
    
    # 날짜 범위 생성
    date_range = pd.date_range(start=start_date, end=end_date, freq=freq)
    
    # 초기 가격 (BTC 기준)
    if 'BTC' in symbol:
        initial_price = 30000.0
    elif 'ETH' in symbol:
        initial_price = 2000.0
    else:
        initial_price = 100.0
    
    # 더 현실적인 가격 움직임 생성
    np.random.seed(42)
    n = len(date_range)
    
    # 랜덤 워크 + 트렌드
    returns = np.random.normal(0.0001, 0.02, n)  # 평균 0.01% 수익률, 2% 변동성
    prices = [initial_price]
    
    for i in range(1, n):
        # 트렌드 추가 (장기 상승)
        trend = 0.00005 if i % 100 < 50 else -0.00005
        new_price = prices[-1] * (1 + returns[i] + trend)
        prices.append(max(new_price, initial_price * 0.5))  # 최소 가격 제한
    
    # OHLCV 생성
    data = []
    for i, (date, close) in enumerate(zip(date_range, prices)):
        # 변동성 기반으로 high/low 생성
        volatility = abs(returns[i]) * close
        high = close + volatility * np.random.uniform(0.3, 1.0)
        low = close - volatility * np.random.uniform(0.3, 1.0)
        open_price = prices[i-1] if i > 0 else close
        
        # volume 생성 (가격 변동과 연관)
        volume = np.random.uniform(100, 10000) * (1 + abs(returns[i]) * 10)
        
        data.append({
            'open': open_price,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume
        })
    
    df = pd.DataFrame(data, index=date_range)
    
    logger.info(f"샘플 데이터 생성 완료: {len(df)}개 행")
    return df

def main():
    """메인 함수"""
    print("=" * 80)
    print("실제 시세 데이터 다운로드")
    print("=" * 80)
    
    config = Config()
    config.ensure_directories()
    
    # 설정
    symbol = config.MARKET_SYMBOL  # 예: 'BTCUSDT'
    interval = config.MARKET_INTERVAL  # 예: '1h'
    
    # 날짜 범위 (최근 1년)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    print(f"\n다운로드 설정:")
    print(f"  - 심볼: {symbol}")
    print(f"  - 간격: {interval}")
    print(f"  - 기간: {start_date.date()} ~ {end_date.date()}")
    
    # 저장 경로
    filename = f"{symbol.lower()}_{interval}.csv"
    save_path = config.MARKET_DATA_DIR / filename
    
    print(f"  - 저장 경로: {save_path}")
    
    # 1. Binance API 시도
    print("\n[1단계] Binance API에서 다운로드 시도...")
    df = download_from_binance_api(symbol, interval, start_date, end_date)
    
    # 2. 공개 데이터 소스 시도
    if df is None or df.empty:
        print("\n[2단계] 공개 데이터 소스에서 다운로드 시도...")
        df = download_from_public_source(symbol, interval, start_date, end_date)
    
    # 3. 샘플 데이터 생성 (최후 수단)
    if df is None or df.empty:
        print("\n[3단계] 샘플 데이터 생성 (테스트용)...")
        print("  ⚠️ 실제 데이터가 아닙니다. API 키를 설정하거나 실제 데이터 파일을 준비하세요.")
        df = generate_sample_real_data(symbol, interval, start_date, end_date)
    
    # 데이터 저장
    if df is not None and not df.empty:
        print(f"\n[4단계] 데이터 저장 중...")
        save_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(save_path, encoding='utf-8')
        print(f"[OK] 데이터 저장 완료: {save_path}")
        print(f"  - 행 수: {len(df)}")
        print(f"  - 기간: {df.index[0]} ~ {df.index[-1]}")
        print(f"  - 컬럼: {list(df.columns)}")
    else:
        print("\n[ERROR] 데이터를 다운로드할 수 없습니다.")
        return
    
    print("\n" + "=" * 80)
    print("다운로드 완료!")
    print("=" * 80)
    print(f"\n다음 단계:")
    print(f"  1. 데이터 확인: {save_path}")
    print(f"  2. 백테스팅 실행: python scripts/run_performance_test.py")

if __name__ == "__main__":
    import numpy as np
    main()

