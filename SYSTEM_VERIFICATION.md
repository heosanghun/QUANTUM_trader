# 시스템 검증 및 사용 가이드

## ✅ 검증 완료 사항

### 1. 설정 시스템
- ✓ Config 클래스 정상 작동
- ✓ SynthesisModelConfig에서 환경 변수 자동 읽기
- ✓ 로컬 모델 경로: `D:/AI/Quantum/model/InternVL2_8B` 정상 인식

### 2. 데이터 파이프라인
- ✓ MarketDataLoader: 모의 데이터 생성 정상 작동
- ✓ TechnicalIndicators: 57개 기술적 지표 계산 성공
- ✓ 데이터 동기화 및 전처리 정상

### 3. 모델 시스템
- ✓ Triage 모델: XGBoost 모델 로드 성공 (3개 레이블: 상승, 하락, 횡보)
- ✓ Synthesis 모델: 로컬 경로 자동 감지 및 설정 완료
- ✓ 모델 경로 우선순위: 환경 변수 → 설정 파일 → HuggingFace

### 4. 에이전트 시스템
- ✓ TSEAgent 초기화 성공
- ✓ 모든 계층 (Triage, Synthesis, Execution) 정상 초기화
- ✓ 양자 최적화 모듈 선택적 로드 (없어도 동작)

## 🚀 사용 방법

### 방법 1: 환경 변수 설정 후 실행 (권장)

```powershell
# 1. 환경 변수 설정
$env:SYNTHESIS_MODEL_PATH="D:/AI/Quantum/model/InternVL2_8B"
$env:TEST_MODE="true"  # 테스트 모드 (선택)

# 2. 시스템 테스트
python scripts/test_system.py

# 3. 전체 시스템 실행
python main.py
```

### 방법 2: 설정 스크립트 사용

```powershell
# 모델 경로 설정
python scripts/setup_local_model.py "D:/AI/Quantum/model/InternVL2_8B"

# 시스템 실행
python main.py
```

### 방법 3: .env 파일 사용

`.env` 파일 생성:
```
SYNTHESIS_MODEL_PATH=D:/AI/Quantum/model/InternVL2_8B
TEST_MODE=true
```

## 📊 시스템 동작 흐름

### 1단계: 데이터 로드
```
MarketDataLoader → 모의 데이터 생성 (API 키 없을 때)
                → 데이터 동기화
                → 전처리
```

### 2단계: 에이전트 초기화
```
TSEAgent 초기화
├── Triage 계층
│   ├── TechnicalIndicators (57개 지표)
│   ├── TriageModel (XGBoost)
│   └── DynamicRouter
├── Synthesis 계층
│   ├── SynthesisModel (로컬 경로 자동 감지)
│   ├── StrategyGenerator
│   └── StrategyVectorizer
└── Execution 계층
    ├── QUBOConverter (선택적)
    └── QAOASolver (선택적)
```

### 3단계: 모델 로드
```
Triage 모델: data/models/triage_xgboost.pkl
Synthesis 모델: D:/AI/Quantum/model/InternVL2_8B (로컬)
```

### 4단계: 백테스팅 실행
```
Walk-Forward 검증
├── 데이터 분할 (학습/테스트)
├── 에이전트 의사결정
├── 포트폴리오 관리
└── 성능 지표 계산
```

## 🔍 검증 결과

### 테스트 결과 요약
```
✓ 통과: 설정 확인
✓ 통과: 로컬 모델 경로
✓ 통과: 데이터 로더
✓ 통과: 기술적 지표
✓ 통과: Triage 모델
✓ 통과: Synthesis 모델
✓ 통과: TSE 에이전트

총 7개 테스트 중 7개 통과 (100.0%)
```

### 주요 확인 사항

1. **로컬 모델 경로 자동 감지**
   - 환경 변수 `SYNTHESIS_MODEL_PATH` 정상 읽기
   - 경로 존재 여부 자동 확인
   - HuggingFace 폴백 메커니즘 작동

2. **모듈 선택적 로드**
   - 양자 최적화 모듈 없이도 시스템 정상 동작
   - 경고 메시지 출력 후 계속 진행

3. **데이터 파이프라인**
   - API 키 없이 모의 데이터로 테스트 가능
   - 기술적 지표 57개 정상 계산

## 📝 실행 로그 예시

```
INFO - 로컬 Synthesis 모델 경로 발견: D:/AI/Quantum/model/InternVL2_8B
INFO - 로컬 모델 경로 사용: D:/AI/Quantum/model/InternVL2_8B
INFO - 베이스 모델 로드 시작 (로컬): D:\AI\Quantum\model\InternVL2_8B
INFO - Synthesis 모델 로드 완료 (로컬)
```

## ⚠️ 주의사항

1. **모델 로딩 시간**: InternVL2-8B 모델은 크기가 크므로 로딩에 시간이 걸릴 수 있습니다.
2. **메모리 요구사항**: 모델을 로드하려면 충분한 RAM이 필요합니다 (권장: 16GB 이상).
3. **양자 최적화**: qiskit이 설치되지 않아도 기본 기능은 정상 작동합니다.

## 🎯 다음 단계

1. **실제 데이터 사용**: Binance API 키 설정 후 실제 시세 데이터 사용
2. **모델 파인튜닝**: Synthesis 모델 QLoRA 어댑터 학습
3. **양자 최적화**: qiskit 설치 후 QAOA 알고리즘 사용
4. **성능 최적화**: 하이퍼파라미터 튜닝 및 백테스팅 결과 분석

## 📚 관련 문서

- `README.md`: 프로젝트 개요
- `README_LOCAL_MODEL.md`: 로컬 모델 사용 상세 가이드
- `QUICKSTART.md`: 빠른 시작 가이드
- `QUICKSTART_LOCAL_MODEL.md`: 로컬 모델 빠른 시작

