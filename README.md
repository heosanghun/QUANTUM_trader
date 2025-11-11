# 양자-고전 하이브리드 프레임워크를 이용한 강건한 암호화폐 자동매매 에이전트

## 프로젝트 개요

이 프로젝트는 논문 **"양자-고전 하이브리드 프레임워크를 이용한 강건한 암호화폐 자동매매 에이전트 연구"**에 기술된 TSE (Triage-Synthesis-Execution) 모델을 완전히 작동하는 Python 코드로 구현한 것입니다.

### 핵심 아키텍처

- **Triage 계층**: XGBoost 기반 시장 국면 분류기
- **Synthesis 계층**: LVLM 기반 전략 생성기 (InternVL2-Llama3-8B + QLoRA)
- **Execution 계층**: QAOA 기반 양자 최적화 실행기

## 주요 기능

1. **멀티모달 데이터 처리**: 시세, 뉴스, 온체인 데이터 통합 분석
2. **계층적 의사결정**: Triage → Synthesis → Execution 3단계 프로세스
3. **양자 최적화**: QAOA를 이용한 전술 실행 최적화
4. **백테스팅**: Walk-Forward 교차 검증을 통한 성능 평가

## 빠른 시작

자세한 내용은 [QUICKSTART.md](QUICKSTART.md)를 참조하세요.

### 1. 환경 설정

```bash
# 가상 환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp env.example .env
# .env 파일을 열어 API 키 입력
```

### 2. 모델 학습

```bash
# Triage 모델 학습
python scripts/train_triage.py
```

### 3. 백테스팅 실행

```bash
# 전체 시스템 실행
python main.py
```

## 프로젝트 구조

```
quantum_trader/
├── config/              # 설정 파일
│   ├── config.py       # 중앙 설정
│   ├── model_config.py # 모델 설정
│   └── quantum_config.py # 양자 컴퓨팅 설정
├── data/                # 데이터 저장소
│   ├── raw/            # 원시 데이터
│   ├── processed/      # 전처리된 데이터
│   ├── models/         # 학습된 모델
│   └── results/        # 실험 결과
├── notebooks/           # Jupyter Notebook
├── src/                 # 핵심 소스 코드
│   ├── data_pipeline/  # 데이터 파이프라인
│   ├── classical_ai/   # 고전 AI 계층
│   ├── quantum_ai/     # 양자 AI 계층
│   ├── backtesting/    # 백테스팅 엔진
│   └── utils/          # 유틸리티
├── tests/               # 테스트 코드
├── scripts/             # 실행 스크립트
├── main.py             # 메인 실행 스크립트
└── requirements.txt    # 의존성 패키지
```

## 주요 모듈

### 데이터 파이프라인
- `MarketDataLoader`: Binance API를 통한 시세 데이터 수집
- `NewsDataLoader`: NewsAPI를 통한 뉴스 데이터 수집
- `OnChainDataLoader`: Glassnode API를 통한 온체인 데이터 수집
- `DataSynchronizer`: 멀티모달 데이터 동기화

### 고전 AI 계층
- `TechnicalIndicators`: 약 50개의 기술적 지표 계산
- `TriageModel`: XGBoost 기반 시장 국면 분류
- `SynthesisModel`: LVLM 기반 전략 생성
- `StrategyVectorizer`: 전략 텍스트 벡터화

### 양자 AI 계층
- `TacticalExecutionProblem`: 전술 실행 문제 공식화
- `QUBOConverter`: QUBO 형태로 변환
- `QAOASolver`: QAOA 알고리즘으로 최적화
- `IBMQuantumProvider`: IBM Quantum Platform 연결

### 백테스팅
- `Backtester`: Walk-Forward 교차 검증
- `Portfolio`: 포트폴리오 관리
- `PerformanceMetrics`: 성능 지표 계산

## 설정

모든 설정은 `config/config.py`에서 관리됩니다. 주요 설정:

- **API 키**: 환경 변수로 관리 (`.env` 파일)
- **양자 컴퓨팅**: `USE_SIMULATOR=true`로 시뮬레이터 사용 가능
- **백테스팅**: Walk-Forward 기간 설정

## 성능 목표

- **Sharpe Ratio**: ≥ 6.80
- **MDD**: 최소화
- **Baseline 대비**: 우수한 성능

## 참고 자료

- 논문 PDF: `doc/양자-고전 하이브리드 프레임워크를 이용한 강건한 암호화폐 자동매매 에이전트 연구.pdf`
- 핵심 요약: `doc/PDF_핵심요약.txt`
- 개발 계획서: `doc/개발계획서_단계별_구현가이드.md`
- 실습 가이드:
  - `doc/QAOA_실습가이드.txt`
  - `doc/QAOA_고급기술_실습가이드.txt`
  - `doc/Qiskit_Runtime_실습가이드.txt`
  - `doc/IBM_Quantum_Platform_사용가이드.txt`

## 라이선스

이 프로젝트는 연구 목적으로 개발되었습니다.

## 문의

프로젝트 관련 문의사항은 이슈를 등록해주세요.

## 변경 이력

자세한 변경 이력은 [CHANGELOG.md](CHANGELOG.md)를 참조하세요.
