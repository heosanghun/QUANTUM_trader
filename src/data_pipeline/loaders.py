"""데이터 로더 모듈

시세, 뉴스, 온체인 데이터를 수집하는 모듈입니다.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.utils.logger import logger

try:
    from binance.client import Client
    from binance.exceptions import BinanceAPIException
except ImportError:
    logger.warning("python-binance가 설치되지 않았습니다. pip install python-binance")
    Client = None


class MarketDataLoader:
    """시세 데이터 로더
    
    Binance API를 사용하여 암호화폐 시세 데이터를 수집합니다.
    """
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """초기화
        
        Args:
            api_key: Binance API 키 (None이면 Config에서 가져옴)
            api_secret: Binance API 시크릿 (None이면 Config에서 가져옴)
        """
        if api_key is None:
            api_key = Config.BINANCE_API_KEY
        if api_secret is None:
            api_secret = Config.BINANCE_API_SECRET
        
        if Client is None:
            raise ImportError("python-binance 라이브러리가 필요합니다.")
        
        try:
            if api_key and api_secret:
                self.client = Client(api_key, api_secret)
                logger.info("Binance API 클라이언트 초기화 완료")
            else:
                self.client = None
                logger.warning("Binance API 키가 없습니다. 모의 데이터를 사용합니다.")
        except Exception as e:
            logger.warning(f"Binance API 클라이언트 초기화 실패: {e}. 모의 데이터를 사용합니다.")
            self.client = None
    
    def fetch_ohlcv(
        self,
        symbol: str,
        interval: str,
        start_date: datetime,
        end_date: datetime,
        use_mock: bool = False
    ) -> pd.DataFrame:
        """OHLCV 데이터 수집
        
        Args:
            symbol: 거래 쌍 (예: 'BTCUSDT')
            interval: 시간 간격 ('1h', '4h', '1d' 등)
            start_date: 시작 날짜
            end_date: 종료 날짜
            use_mock: 모의 데이터 사용 여부
        
        Returns:
            pd.DataFrame: OHLCV 데이터프레임
                컬럼: ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        """
        try:
            # 1. 실제 데이터 파일 확인 (우선순위 1)
            if not use_mock:
                # 여러 가능한 파일명 패턴 시도
                possible_files = [
                    Config.MARKET_DATA_DIR / f"{symbol.lower()}_{interval}.csv",
                    Config.MARKET_DATA_DIR / f"{symbol}_{interval}.csv",
                    Config.MARKET_DATA_DIR / f"{symbol.lower()}_{interval.lower()}.csv",
                ]
                
                for data_file in possible_files:
                    if data_file.exists():
                        logger.info(f"실제 데이터 파일에서 로드: {data_file}")
                        data = self.load_data(data_file)
                        # 날짜 필터링
                        if not data.empty:
                            data = data[(data.index >= start_date) & (data.index <= end_date)]
                            if not data.empty:
                                return data
                        logger.warning(f"데이터 파일이 비어있거나 기간이 맞지 않음: {data_file}")
            
            # 2. API 사용 (우선순위 2)
            if self.client and not use_mock:
                logger.info(f"{symbol} {interval} 데이터 수집 시작: {start_date} ~ {end_date}")
                
                # Binance API 호출
                klines = self.client.get_historical_klines(
                    symbol=symbol,
                    interval=interval,
                    start_str=start_date.strftime("%d %b %Y %H:%M:%S"),
                    end_str=end_date.strftime("%d %b %Y %H:%M:%S")
                )
                
                if klines:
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
                    
                    logger.info(f"API에서 데이터 수집 완료: {len(df)}개 행")
                    return df
            
            # 3. 모의 데이터 사용 (우선순위 3)
            logger.info("모의 데이터 사용")
            from scripts.generate_mock_data import generate_mock_market_data
            data = generate_mock_market_data(start_date, end_date, interval)
            return data
            
        except Exception as e:
            logger.error(f"데이터 수집 중 오류 발생: {e}")
            # 오류 발생 시 모의 데이터 사용
            logger.warning("오류로 인해 모의 데이터 사용")
            from scripts.generate_mock_data import generate_mock_market_data
            return generate_mock_market_data(start_date, end_date, interval)
    
    def save_data(self, data: pd.DataFrame, filepath: Path) -> None:
        """데이터 저장
        
        Args:
            data: 저장할 데이터프레임
            filepath: 저장 경로
        """
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            data.to_csv(filepath, encoding='utf-8')
            logger.info(f"데이터 저장 완료: {filepath}")
        except Exception as e:
            logger.error(f"데이터 저장 실패: {e}")
            raise
    
    def load_data(self, filepath: Path) -> pd.DataFrame:
        """저장된 데이터 로드
        
        Args:
            filepath: 로드할 파일 경로
        
        Returns:
            pd.DataFrame: 로드된 데이터프레임
        """
        try:
            df = pd.read_csv(filepath, index_col='timestamp', parse_dates=True)
            logger.info(f"데이터 로드 완료: {filepath} ({len(df)}개 행)")
            return df
        except Exception as e:
            logger.error(f"데이터 로드 실패: {e}")
            raise


class NewsDataLoader:
    """뉴스 데이터 로더
    
    NewsAPI 또는 유사 서비스를 사용하여 뉴스 데이터를 수집합니다.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """초기화
        
        Args:
            api_key: NewsAPI 키 (None이면 Config에서 가져옴)
        """
        import requests
        
        if api_key is None:
            api_key = Config.NEWS_API_KEY
        
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"
        self.requests = requests
        
        if not api_key:
            logger.warning("NewsAPI 키가 설정되지 않았습니다. 뉴스 데이터 수집이 제한될 수 있습니다.")
    
    def fetch_news(
        self,
        keywords: List[str],
        start_date: datetime,
        end_date: datetime,
        language: str = "en"
    ) -> pd.DataFrame:
        """뉴스 데이터 수집
        
        Args:
            keywords: 검색 키워드 리스트
            start_date: 시작 날짜
            end_date: 종료 날짜
            language: 언어 코드 (기본값: 'en')
        
        Returns:
            pd.DataFrame: 뉴스 데이터프레임
                컬럼: ['timestamp', 'title', 'description', 'content', 'url', 'source']
        """
        if not self.api_key:
            logger.warning("NewsAPI 키가 없어 뉴스 데이터를 수집할 수 없습니다.")
            return pd.DataFrame(columns=['timestamp', 'title', 'description', 'content', 'url', 'source'])
        
        try:
            logger.info(f"뉴스 데이터 수집 시작: {start_date} ~ {end_date}")
            
            all_articles = []
            query = " OR ".join(keywords)
            
            # 날짜 범위가 크면 여러 요청으로 나눔
            current_date = start_date
            page = 1
            
            while current_date < end_date:
                params = {
                    'q': query,
                    'from': current_date.strftime('%Y-%m-%d'),
                    'to': min(current_date + pd.Timedelta(days=30), end_date).strftime('%Y-%m-%d'),
                    'language': language,
                    'sortBy': 'publishedAt',
                    'page': page,
                    'apiKey': self.api_key
                }
                
                response = self.requests.get(self.base_url, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                
                if data.get('status') == 'ok':
                    articles = data.get('articles', [])
                    all_articles.extend(articles)
                    
                    if len(articles) < 100:  # 마지막 페이지
                        current_date += pd.Timedelta(days=30)
                        page = 1
                    else:
                        page += 1
                else:
                    logger.warning(f"NewsAPI 응답 오류: {data.get('message', 'Unknown error')}")
                    break
            
            # 데이터프레임으로 변환
            if not all_articles:
                logger.warning("수집된 뉴스가 없습니다.")
                return pd.DataFrame(columns=['timestamp', 'title', 'description', 'content', 'url', 'source'])
            
            df = pd.DataFrame([
                {
                    'timestamp': pd.to_datetime(article.get('publishedAt', '')),
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'content': article.get('content', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', '')
                }
                for article in all_articles
            ])
            
            # 타임스탬프 기준 정렬
            df = df[df['timestamp'].notna()].copy()
            df.set_index('timestamp', inplace=True)
            df.sort_index(inplace=True)
            
            # 중복 제거
            df = df[~df.index.duplicated(keep='first')]
            
            logger.info(f"뉴스 데이터 수집 완료: {len(df)}개 기사")
            return df
            
        except Exception as e:
            logger.error(f"뉴스 데이터 수집 중 오류 발생: {e}")
            # 오류 발생 시 빈 데이터프레임 반환
            return pd.DataFrame(columns=['timestamp', 'title', 'description', 'content', 'url', 'source'])


class OnChainDataLoader:
    """온체인 데이터 로더
    
    Glassnode API 또는 유사 서비스를 사용하여 온체인 데이터를 수집합니다.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """초기화
        
        Args:
            api_key: Glassnode API 키 (None이면 Config에서 가져옴)
        """
        import requests
        
        if api_key is None:
            api_key = Config.GLASSNODE_API_KEY
        
        self.api_key = api_key
        self.base_url = "https://api.glassnode.com/v1/metrics"
        self.requests = requests
        
        if not api_key:
            logger.warning("Glassnode API 키가 설정되지 않았습니다. 온체인 데이터 수집이 제한될 수 있습니다.")
    
    def fetch_metrics(
        self,
        metrics: List[str],
        start_date: datetime,
        end_date: datetime,
        asset: str = "BTC"
    ) -> pd.DataFrame:
        """온체인 지표 수집
        
        Args:
            metrics: 수집할 지표 리스트
            start_date: 시작 날짜
            end_date: 종료 날짜
            asset: 자산 코드 (기본값: 'BTC')
        
        Returns:
            pd.DataFrame: 온체인 지표 데이터프레임
                컬럼: ['timestamp'] + 각 지표명
        """
        if not self.api_key:
            logger.warning("Glassnode API 키가 없어 온체인 데이터를 수집할 수 없습니다.")
            return pd.DataFrame()
        
        try:
            logger.info(f"온체인 데이터 수집 시작: {start_date} ~ {end_date}")
            
            all_data = {}
            
            for metric in metrics:
                try:
                    params = {
                        'a': asset,
                        'i': '1h',  # 1시간 간격
                        'api_key': self.api_key
                    }
                    
                    url = f"{self.base_url}/{metric}"
                    response = self.requests.get(url, params=params, timeout=30)
                    response.raise_for_status()
                    
                    data = response.json()
                    
                    if isinstance(data, list) and len(data) > 0:
                        df_metric = pd.DataFrame(data)
                        df_metric['t'] = pd.to_datetime(df_metric['t'], unit='s')
                        df_metric.set_index('t', inplace=True)
                        df_metric.rename(columns={'v': metric}, inplace=True)
                        all_data[metric] = df_metric[metric]
                    
                    logger.info(f"지표 {metric} 수집 완료")
                    
                except Exception as e:
                    logger.warning(f"지표 {metric} 수집 실패: {e}")
                    continue
            
            if not all_data:
                logger.warning("수집된 온체인 데이터가 없습니다.")
                return pd.DataFrame()
            
            # 모든 지표를 하나의 데이터프레임으로 병합
            df = pd.DataFrame(all_data)
            df.index.name = 'timestamp'
            
            # 날짜 범위 필터링
            df = df[(df.index >= start_date) & (df.index <= end_date)]
            df.sort_index(inplace=True)
            
            logger.info(f"온체인 데이터 수집 완료: {len(df)}개 행, {len(df.columns)}개 지표")
            return df
            
        except Exception as e:
            logger.error(f"온체인 데이터 수집 중 오류 발생: {e}")
            return pd.DataFrame()

