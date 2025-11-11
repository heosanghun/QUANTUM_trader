# TSE 아키텍처 검증 및 설명

## ✅ 질문에 대한 답변

**질문**: "데이터를 불러오면, 그 데이터로 XGBoost(판단&추론)가 신뢰도 기반으로 상승장, 하락장, 횡보장이 판별되면, 바로 실행(양자컴퓨터)로 진행하고, 그렇지 않은 XGBoost(판단&추론)가 신뢰도 기반으로 애매하면, InternVL2_8B모델이 전략생성을 하는 아키텍처 인가요?"

**답변**: **네, 정확합니다!** 논문의 아키텍처를 정확히 이해하셨습니다.

## 📊 정확한 아키텍처 흐름

### 시나리오 1: 신뢰도가 높을 때 (≥ 0.85)

```
데이터 입력
    ↓
XGBoost (Triage 계층)
    ├─ 판별: 상승/하락/횡보
    └─ 신뢰도: 0.90 (높음)
    ↓
[신뢰도 >= 0.85] → Synthesis 계층 건너뜀
    ↓
양자 컴퓨터 (Execution 계층)
    ├─ Triage 판별 결과를 입력으로 받음
    ├─ QUBO 문제로 변환
    └─ QAOA로 최적 시점/수량 계산
    ↓
최종 거래 결정
```

### 시나리오 2: 신뢰도가 낮을 때 (< 0.85)

```
데이터 입력
    ↓
XGBoost (Triage 계층)
    ├─ 판별: 상승/하락/횡보 (애매함)
    └─ 신뢰도: 0.60 (낮음)
    ↓
[신뢰도 < 0.85] → Synthesis 계층 실행
    ↓
InternVL2-8B (Synthesis 계층)
    ├─ 멀티모달 데이터 분석
    │   ├─ 차트 이미지
    │   ├─ 뉴스 텍스트
    │   └─ 온체인 데이터
    └─ 전략 텍스트 생성
    ↓
양자 컴퓨터 (Execution 계층)
    ├─ Synthesis 전략을 입력으로 받음
    ├─ QUBO 문제로 변환
    └─ QAOA로 최적 시점/수량 계산
    ↓
최종 거래 결정
```

## 🔑 핵심 포인트

### 1. XGBoost (Triage 계층)
- **역할**: 빠른 1차 판별
- **출력**: 시장 국면 (상승/하락/횡보) + 신뢰도 점수
- **목적**: 명확한 상황은 빠르게 처리

### 2. 동적 라우팅
- **임계값**: 0.85 (기본값, 설정 가능)
- **신뢰도 ≥ 0.85**: Synthesis 계층 건너뛰고 바로 Execution
- **신뢰도 < 0.85**: Synthesis 계층 실행 후 Execution

### 3. InternVL2-8B (Synthesis 계층)
- **역할**: 복잡한 상황에서 전략 생성
- **입력**: 멀티모달 데이터 (차트, 뉴스, 온체인)
- **출력**: 설명 가능한 전략 텍스트
- **목적**: 애매한 상황을 상세 분석

### 4. 양자 컴퓨터 (Execution 계층)
- **역할**: 최적화 실행
- **입력**: Triage 결과 또는 Synthesis 전략
- **출력**: 최적 거래 결정 (시점, 수량)
- **목적**: 항상 최적화 실행

## 📝 구현 확인

현재 구현은 논문의 아키텍처에 맞게 수정되었습니다:

```python
# 1. Triage 계층: XGBoost로 판별
predictions, confidence = triage_model.predict(features)

# 2. 동적 라우팅
if confidence >= 0.85:
    # 신뢰도 높음: Synthesis 건너뛰고 바로 Execution
    strategy = triage_result_to_strategy(prediction)
else:
    # 신뢰도 낮음: Synthesis 계층 실행
    strategy = synthesis_model.generate_strategy(multimodal_data)

# 3. Execution 계층: 항상 실행
result = quantum_optimizer.optimize(strategy)
```

## ✅ 검증 완료

- ✓ 신뢰도 높을 때: Triage → Execution (Synthesis 건너뜀)
- ✓ 신뢰도 낮을 때: Triage → Synthesis → Execution
- ✓ Execution 계층은 항상 실행

논문의 아키텍처를 정확히 구현했습니다!

