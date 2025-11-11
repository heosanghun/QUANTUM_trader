# 다음 단계 가이드

## ✅ 완료된 작업

1. ✅ 백테스팅 실행 완료
2. ✅ 성과 지표 계산 완료
3. ✅ 결과 시각화 완료
4. ✅ 성과 리포트 생성 완료

## 📊 현재 성과 요약

- **누적 수익률**: 3,301.72%
- **샤프 비율**: 1.8363
- **총 거래 횟수**: 1,953회
- **총 손익**: 50,635.30 USDT

## 🎯 다음 단계 옵션

### 1. 실제 데이터로 백테스팅 (우선순위: 높음)

현재 모의 데이터를 사용하고 있습니다. 실제 데이터로 검증이 필요합니다.

**작업**:
1. 실제 시세 데이터 파일 준비
   - 경로: `data/raw/market/btcusdt_1h.csv`
   - 형식: CSV (timestamp, open, high, low, close, volume)
2. 뉴스 데이터 파일 준비 (선택)
   - 경로: `data/raw/news/news_btc_2023.csv`
3. 온체인 데이터 파일 준비 (선택)
   - 경로: `data/raw/onchain/btc_onchain_2023.csv`
4. 백테스팅 재실행

**참고**: `DATA_PATHS_GUIDE.md` 파일 참조

---

### 2. 양자 최적화 모듈 통합 (우선순위: 높음)

현재 Execution 계층이 기본 전략을 사용하고 있습니다. 양자 최적화를 활성화하면 성과가 개선될 수 있습니다.

**작업**:
1. Qiskit 패키지 설치
   ```bash
   pip install qiskit qiskit-optimization qiskit-ibm-runtime qiskit-aer
   ```
2. IBM Quantum API 토큰 설정
   - `.env` 파일에 추가: `IBM_QUANTUM_API_TOKEN=your_token`
3. 백테스팅 재실행하여 양자 최적화 활성화

**참고**: `doc/QAOA_실습가이드.txt` 파일 참조

---

### 3. 성과 개선 (우선순위: 중간)

현재 승률이 낮고 변동성이 높습니다.

**작업**:
1. **승률 개선**
   - Triage 모델 하이퍼파라미터 튜닝
   - 신뢰도 임계값 조정
   - 기술적 지표 추가/제거

2. **변동성 감소**
   - 리스크 관리 강화
   - 포지션 크기 조정
   - 손절/익절 로직 추가

3. **전략 최적화**
   - 거래 빈도 조정
   - 보유 기간 최적화
   - 시장 국면별 전략 분리

---

### 4. 더 긴 기간 백테스팅 (우선순위: 중간)

현재 90일 테스트 모드로 실행되었습니다. 더 긴 기간으로 검증이 필요합니다.

**작업**:
1. `config/config.py`에서 `TEST_MODE = False` 설정
2. `TEST_DATA_DAYS` 증가 또는 제거
3. 전체 데이터로 백테스팅 재실행

---

### 5. 결과 분석 및 시각화 개선 (우선순위: 낮음)

현재 기본 시각화가 완료되었습니다. 추가 분석이 필요할 수 있습니다.

**작업**:
1. 월별/주별 성과 분석
2. 시장 국면별 성과 분석
3. 거래 패턴 분석
4. 인터랙티브 대시보드 생성

---

### 6. 모델 최적화 (우선순위: 중간)

**작업**:
1. **Triage 모델 개선**
   - 더 많은 기술적 지표 추가
   - 앙상블 모델 사용
   - 하이퍼파라미터 그리드 서치

2. **Synthesis 모델 파인튜닝**
   - 거래 전략 데이터셋 준비
   - QLoRA 파인튜닝 실행
   - 전략 생성 품질 평가

---

## 📝 실행 가이드

### 실제 데이터로 백테스팅
```bash
# 1. 실제 데이터 파일을 data/raw/market/ 경로에 저장
# 2. 백테스팅 실행
python scripts/run_performance_test.py
```

### 양자 최적화 활성화
```bash
# 1. 패키지 설치
pip install qiskit qiskit-optimization qiskit-ibm-runtime

# 2. .env 파일에 IBM Quantum API 토큰 추가
# IBM_QUANTUM_API_TOKEN=your_token

# 3. 백테스팅 재실행
python scripts/run_performance_test.py
```

### 결과 시각화
```bash
python scripts/visualize_results.py
```

### 전체 백테스팅 (테스트 모드 해제)
```python
# config/config.py 수정
TEST_MODE = False
```

---

## 📈 목표 성과 지표

논문에서 제시한 목표:
- **Sharpe Ratio**: ≥ 6.80
- **MDD**: 최소화
- **Baseline 대비**: 우수한 성능

현재 상태:
- **Sharpe Ratio**: 1.8363 (목표 미달)
- **MDD**: 34.93% (개선 필요)

---

## 🔍 문제점 및 개선 방안

### 현재 문제점
1. ⚠️ 승률이 낮음 (13.47%)
2. ⚠️ 변동성이 매우 높음 (8,074.67%)
3. ⚠️ 양자 최적화 미활성화
4. ⚠️ 모의 데이터 사용

### 개선 방안
1. ✅ 실제 데이터 사용
2. ✅ 양자 최적화 활성화
3. ✅ 리스크 관리 강화
4. ✅ 전략 최적화
5. ✅ 모델 개선

---

## 📚 참고 문서

- `DATA_PATHS_GUIDE.md` - 실제 데이터 경로 가이드
- `FINAL_PERFORMANCE_RESULTS.md` - 현재 성과 지표
- `doc/QAOA_실습가이드.txt` - QAOA 구현 가이드
- `doc/개발계획서_단계별_구현가이드.md` - 전체 개발 계획

---

**다음 단계를 선택하여 진행하세요!**

