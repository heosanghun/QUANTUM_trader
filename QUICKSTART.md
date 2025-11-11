# 빠른 시작 가이드

## 1. 환경 설정

### 1.1. 가상 환경 생성 및 활성화

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 1.2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 1.3. 환경 변수 설정

```bash
# env.example을 .env로 복사
cp env.example .env

# .env 파일을 열어 API 키 입력
# - BINANCE_API_KEY: Binance API 키
# - BINANCE_API_SECRET: Binance API 시크릿
# - NEWS_API_KEY: NewsAPI 키 (선택)
# - GLASSNODE_API_KEY: Glassnode API 키 (선택)
# - IBM_QUANTUM_API_TOKEN: IBM Quantum API 토큰 (선택, 시뮬레이터 사용 시 불필요)
```

## 2. 모델 학습

### 2.1. Triage 모델 학습

```bash
python scripts/train_triage.py
```

이 스크립트는:
- Binance에서 시세 데이터를 다운로드
- 기술적 지표를 계산
- 시장 국면 레이블 생성 (상승/하락/횡보)
- XGBoost 모델 학습
- 모델을 `data/models/triage_xgboost.pkl`에 저장

## 3. 백테스팅 실행

### 3.1. 전체 시스템 실행

```bash
python main.py
```

이 스크립트는:
- 데이터 로드 (시세, 뉴스, 온체인)
- TSE 에이전트 초기화
- Walk-Forward 백테스팅 실행
- 결과 저장 및 성능 지표 출력

### 3.2. 결과 확인

결과는 `data/results/` 디렉토리에 저장됩니다:
- `portfolio_values.csv`: 포트폴리오 가치 변화
- `trades.csv`: 거래 내역

## 4. 문제 해결

### 4.1. API 키 오류

API 키가 없어도 시뮬레이터 모드로 실행할 수 있습니다:
- `.env` 파일에서 `USE_SIMULATOR=true` 설정
- 양자 컴퓨팅은 시뮬레이터로 실행됨

### 4.2. 모델 파일 없음

모델 파일이 없으면 기본 동작으로 실행됩니다:
- Triage 모델: 랜덤 예측
- Synthesis 모델: 기본 모델 사용

### 4.3. 메모리 부족

큰 데이터셋을 사용할 때:
- `config/config.py`에서 데이터 기간 조정
- 배치 크기 줄이기

## 5. 다음 단계

1. **모델 최적화**: 하이퍼파라미터 튜닝
2. **데이터 확장**: 더 많은 데이터 소스 추가
3. **성능 개선**: 양자 최적화 파라미터 조정
4. **시각화**: 결과 그래프 생성

## 6. 참고 자료

- 개발 계획서: `doc/개발계획서_단계별_구현가이드.md`
- 핵심 요약: `doc/PDF_핵심요약.txt`
- QAOA 가이드: `doc/QAOA_실습가이드.txt`

