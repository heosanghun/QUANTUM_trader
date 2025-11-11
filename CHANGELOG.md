# 변경 이력

## [0.1.0] - 2025-11-10

### 추가
- Phase 0: 프로젝트 환경 설정 및 구조 설계
  - requirements.txt 생성
  - 프로젝트 폴더 구조 생성
  - config.py 초기화
  - 로깅 시스템 구축

- Phase 1: 데이터 파이프라인 구축
  - MarketDataLoader (Binance API)
  - NewsDataLoader (NewsAPI)
  - OnChainDataLoader (Glassnode API)
  - DataSynchronizer (데이터 동기화)
  - DataPreprocessor, DataValidator

- Phase 2: 고전 AI 두뇌 개발
  - Triage 계층: TechnicalIndicators, TriageModel, DynamicRouter
  - Synthesis 계층: SynthesisModel, StrategyGenerator, StrategyVectorizer

- Phase 3: 양자 실행 엔진 개발
  - QUBO 모델링: TacticalExecutionProblem, QUBOConverter
  - QAOA 솔버: QAOASolver, QAOAOptimizer
  - IBM Quantum Provider: IBMQuantumProvider

- Phase 4: 백테스팅 프레임워크 및 메인 루프 통합
  - Portfolio (포트폴리오 관리)
  - PerformanceMetrics (성능 지표 계산)
  - WalkForwardValidator (Walk-Forward 교차 검증)
  - Backtester (백테스팅 엔진)
  - TSEAgent (3단계 계층 통합)
  - main.py (메인 실행 스크립트)

### 개선
- 코드 구조화 및 모듈화
- 에러 처리 강화
- 로깅 시스템 통합

### 문서
- README.md 작성
- QUICKSTART.md 작성
- 개발 계획서 참조

