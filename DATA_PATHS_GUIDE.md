# 실제 데이터 경로 가이드

## 현재 상황

현재 시스템은 **모의 데이터(mock data)**를 사용하고 있습니다. 실제 데이터로 백테스팅을 하려면 다음 경로에 실제 데이터 파일을 준비해야 합니다.

## 데이터 디렉토리 구조

```
quantum_trader/
└── data/
    └── raw/
        ├── market/          # 시세 데이터 (차트 데이터)
        │   └── *.csv
        ├── news/            # 뉴스 데이터
        │   └── *.csv 또는 *.json
        └── onchain/         # 온체인 데이터
            └── *.csv 또는 *.json
```

## 실제 데이터 경로

### 1. 시세 데이터 (차트 데이터) 경로

**경로**: `D:\AI\Quantum\quantum_trader\data\raw\market\`

**파일 형식**: CSV 파일
- 파일명 예시: `btcusdt_1h.csv`, `btcusdt_4h.csv`, `ethusdt_1h.csv` 등
- 필수 컬럼: `timestamp`, `open`, `high`, `low`, `close`, `volume`
- 인덱스: `timestamp` (datetime 형식)

**CSV 파일 예시**:
```csv
timestamp,open,high,low,close,volume
2023-01-01 00:00:00,16500.0,16550.0,16450.0,16520.0,1234.56
2023-01-01 01:00:00,16520.0,16580.0,16500.0,16560.0,2345.67
...
```

**현재 상태**: 
- 모의 데이터만 존재: `mock_btcusdt_1h.csv`
- 실제 데이터 파일 없음

### 2. 뉴스 데이터 경로

**경로**: `D:\AI\Quantum\quantum_trader\data\raw\news\`

**파일 형식**: CSV 또는 JSON 파일
- 파일명 예시: `news_btc_2023.csv`, `news_crypto_2023.json` 등
- 필수 컬럼/필드: `timestamp`, `title`, `content`, `source`, `sentiment` (선택)

**CSV 파일 예시**:
```csv
timestamp,title,content,source,sentiment
2023-01-01 10:00:00,"Bitcoin Price Surges","Bitcoin price increased by 5%...",Reuters,positive
2023-01-01 11:00:00,"Crypto Market Update","Market analysis shows...",CoinDesk,neutral
...
```

**JSON 파일 예시**:
```json
[
  {
    "timestamp": "2023-01-01T10:00:00",
    "title": "Bitcoin Price Surges",
    "content": "Bitcoin price increased by 5%...",
    "source": "Reuters",
    "sentiment": "positive"
  },
  ...
]
```

**현재 상태**: 
- 디렉토리만 존재, 데이터 파일 없음

### 3. 온체인 데이터 경로

**경로**: `D:\AI\Quantum\quantum_trader\data\raw\onchain\`

**파일 형식**: CSV 또는 JSON 파일
- 파일명 예시: `btc_onchain_2023.csv`, `onchain_metrics_2023.json` 등
- 필수 컬럼/필드: `timestamp`, `active_addresses`, `transaction_count`, `hash_rate`, `mempool_size` 등

**CSV 파일 예시**:
```csv
timestamp,active_addresses,transaction_count,hash_rate,mempool_size
2023-01-01 00:00:00,850000,250000,250.5,50000
2023-01-01 01:00:00,851000,251000,251.2,51000
...
```

**JSON 파일 예시**:
```json
[
  {
    "timestamp": "2023-01-01T00:00:00",
    "active_addresses": 850000,
    "transaction_count": 250000,
    "hash_rate": 250.5,
    "mempool_size": 50000
  },
  ...
]
```

**현재 상태**: 
- 디렉토리만 존재, 데이터 파일 없음

## 실제 데이터 사용 방법

### 방법 1: 파일에서 직접 로드 (권장)

실제 데이터 파일을 위 경로에 저장한 후, `loaders.py`를 수정하여 파일에서 직접 로드하도록 설정:

```python
# src/data_pipeline/loaders.py 수정 예시

def fetch_ohlcv(self, symbol, interval, start_date, end_date, use_mock=False):
    # 실제 데이터 파일 경로
    data_file = Config.MARKET_DATA_DIR / f"{symbol.lower()}_{interval}.csv"
    
    if data_file.exists() and not use_mock:
        # 파일에서 로드
        return self.load_data(data_file)
    else:
        # 모의 데이터 또는 API 사용
        ...
```

### 방법 2: API 키 설정

실제 API를 사용하여 데이터를 수집:

1. **Binance API** (시세 데이터):
   - `.env` 파일에 API 키 추가:
   ```
   BINANCE_API_KEY=your_api_key
   BINANCE_API_SECRET=your_api_secret
   ```

2. **NewsAPI** (뉴스 데이터):
   - `.env` 파일에 API 키 추가:
   ```
   NEWS_API_KEY=your_news_api_key
   ```

3. **Glassnode API** (온체인 데이터):
   - `.env` 파일에 API 키 추가:
   ```
   GLASSNODE_API_KEY=your_glassnode_api_key
   ```

### 방법 3: 데이터 로더 수정

`loaders.py`의 `fetch_ohlcv`, `fetch_news`, `fetch_metrics` 메서드를 수정하여 실제 데이터 파일을 우선적으로 로드하도록 설정:

```python
def fetch_ohlcv(self, symbol, interval, start_date, end_date, use_mock=False):
    # 1. 실제 데이터 파일 확인
    data_file = Config.MARKET_DATA_DIR / f"{symbol.lower()}_{interval}.csv"
    if data_file.exists() and not use_mock:
        logger.info(f"실제 데이터 파일에서 로드: {data_file}")
        return self.load_data(data_file)
    
    # 2. API 사용
    if self.client and not use_mock:
        # API에서 데이터 수집
        ...
    
    # 3. 모의 데이터 사용
    logger.info("모의 데이터 사용")
    ...
```

## 데이터 준비 체크리스트

- [ ] 시세 데이터 파일 준비: `data/raw/market/btcusdt_1h.csv`
- [ ] 뉴스 데이터 파일 준비: `data/raw/news/news_btc_2023.csv` (선택)
- [ ] 온체인 데이터 파일 준비: `data/raw/onchain/btc_onchain_2023.csv` (선택)
- [ ] 데이터 형식 확인 (컬럼명, 데이터 타입)
- [ ] 데이터 기간 확인 (백테스팅 기간과 일치)
- [ ] 데이터 품질 확인 (결측치, 이상치)

## 데이터 수집 방법

### 시세 데이터 수집

1. **Binance API 사용**:
   ```python
   from binance.client import Client
   client = Client(api_key, api_secret)
   klines = client.get_historical_klines('BTCUSDT', '1h', '1 Jan 2023', '1 Jan 2024')
   ```

2. **공개 데이터 소스**:
   - CryptoCompare API
   - CoinGecko API
   - Yahoo Finance (일부 암호화폐 지원)

3. **CSV 파일 다운로드**:
   - Binance 공식 데이터 다운로드
   - Kaggle 암호화폐 데이터셋

### 뉴스 데이터 수집

1. **NewsAPI**:
   - 무료 플랜: 100 요청/일
   - 키워드: "Bitcoin", "cryptocurrency", "BTC" 등

2. **공개 데이터 소스**:
   - Reddit API (r/Bitcoin, r/cryptocurrency)
   - Twitter API (X API)
   - RSS 피드

### 온체인 데이터 수집

1. **Glassnode API**:
   - 무료 플랜: 제한적
   - 유료 플랜: 전체 데이터 접근

2. **공개 데이터 소스**:
   - Blockchain.com API
   - Blockchair API
   - Bitcoin Core RPC

## 현재 데이터 상태 요약

| 데이터 타입 | 경로 | 상태 | 파일명 |
|------------|------|------|--------|
| 시세 데이터 | `data/raw/market/` | 모의 데이터만 존재 | `mock_btcusdt_1h.csv` |
| 뉴스 데이터 | `data/raw/news/` | 없음 | - |
| 온체인 데이터 | `data/raw/onchain/` | 없음 | - |

## 다음 단계

1. 실제 데이터 파일을 위 경로에 준비
2. `loaders.py` 수정하여 파일 로드 우선순위 설정
3. 백테스팅 재실행하여 실제 데이터로 검증

---

**참고**: 실제 데이터가 준비되면 `use_mock=False`로 설정하거나, 데이터 로더를 수정하여 파일에서 직접 로드하도록 변경해야 합니다.

