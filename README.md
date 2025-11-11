# 양자-고전 하이브리드 프레임워크를 이용한 강건한 암호화폐 자동매매 에이전트

## 📋 프로젝트 개요

이 프로젝트는 논문 "양자-고전 하이브리드 프레임워크를 이용한 강건한 암호화폐 자동매매 에이전트 연구"를 기반으로 구현된 TSE (Triage-Synthesis-Execution) 아키텍처의 암호화폐 자동매매 시스템입니다.

### 핵심 아키텍처

```
Triage 계층 (XGBoost)
    ↓ 신뢰도 기반 라우팅
Synthesis 계층 (InternVL2-8B) [신뢰도 낮을 때만]
    ↓
Execution 계층 (QAOA - 양자 최적화)
    ↓
최종 거래 결정
```

## 🚀 빠른 시작

### 1. 환경 설정

```bash
# 저장소 클론
git clone https://github.com/YOUR_USERNAME/REPO_NAME.git
cd quantum_trader

# 가상 환경 생성 (선택)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env.example` 파일을 참고하여 `.env` 파일 생성:

```env
# Binance API (선택)
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret

# NewsAPI (선택)
NEWS_API_KEY=your_news_api_key

# Glassnode API (선택)
GLASSNODE_API_KEY=your_glassnode_api_key

# IBM Quantum API (선택)
IBM_QUANTUM_API_TOKEN=your_token

# 로컬 모델 경로 (선택)
SYNTHESIS_MODEL_PATH=D:/AI/Quantum/model/InternVL2_8B
```

### 3. 모델 학습

```bash
# Triage 모델 학습
python scripts/train_triage.py
```

### 4. 백테스팅 실행

```bash
# 성과 테스트
python scripts/run_performance_test.py

# 결과 시각화
python scripts/visualize_results.py
```

## 📊 최근 백테스팅 결과

### 실제 데이터 기반 (3개월, 2025-08-19 ~ 2025-11-11)

| 지표 | 값 |
|------|-----|
| 누적 수익률 | **1,371.75%** |
| 샤프 비율 | 0.6869 |
| 총 거래 횟수 | 15,580회 |
| 승률 | 7.01% |
| 최대 낙폭 | 63.13% |
| 총 손익 | 367,277.35 USDT |

**상세 결과**: `FINAL_COMPREHENSIVE_RESULTS.md` 참조

## 📁 프로젝트 구조

```
quantum_trader/
├── config/                 # 설정 파일
│   ├── config.py          # 중앙 설정
│   ├── model_config.py    # 모델 설정
│   └── quantum_config.py  # 양자 컴퓨팅 설정
├── src/                   # 소스 코드
│   ├── data_pipeline/     # 데이터 파이프라인
│   ├── classical_ai/      # 고전 AI (Triage, Synthesis)
│   ├── quantum_ai/        # 양자 AI (QAOA)
│   ├── backtesting/       # 백테스팅 프레임워크
│   └── agent.py           # TSE 에이전트
├── scripts/               # 실행 스크립트
│   ├── train_triage.py    # Triage 모델 학습
│   ├── run_performance_test.py  # 성과 테스트
│   ├── visualize_results.py     # 결과 시각화
│   └── download_real_data.py    # 실제 데이터 다운로드
├── data/                  # 데이터
│   ├── raw/              # 원시 데이터
│   ├── processed/        # 처리된 데이터
│   ├── models/           # 학습된 모델
│   └── results/          # 백테스팅 결과
└── tests/                # 테스트
```

## 🔧 주요 기능

### 1. Triage 계층
- XGBoost 기반 시장 국면 분류 (상승/하락/횡보)
- 57개 기술적 지표 계산
- 신뢰도 기반 동적 라우팅

### 2. Synthesis 계층
- InternVL2-8B 기반 전략 생성
- 멀티모달 데이터 처리 (차트, 뉴스, 온체인)
- QLoRA 파인튜닝 지원

### 3. Execution 계층
- QAOA 기반 양자 최적화
- QUBO 문제 변환
- IBM Quantum Platform 통합

### 4. 백테스팅
- Walk-Forward 검증
- 성과 지표 계산 (Sharpe Ratio, MDD, 등)
- 결과 시각화

## 📚 문서

- `README.md` - 프로젝트 개요 (이 파일)
- `QUICKSTART.md` - 빠른 시작 가이드
- `FINAL_COMPREHENSIVE_RESULTS.md` - 최종 백테스팅 결과
- `DATA_PATHS_GUIDE.md` - 데이터 경로 가이드
- `NEXT_STEPS.md` - 다음 단계 가이드

## 🛠️ 요구사항

- Python 3.8+
- 주요 패키지:
  - xgboost
  - torch, transformers
  - qiskit, qiskit-optimization
  - pandas, numpy
  - matplotlib

전체 목록: `requirements.txt`

## 📝 라이선스

이 프로젝트는 연구 목적으로 개발되었습니다.

## 🤝 기여

이슈 및 풀 리퀘스트를 환영합니다.

## 📧 문의

프로젝트 관련 문의사항이 있으시면 이슈를 등록해주세요.

---

**참고**: 이 프로젝트는 논문 연구를 기반으로 구현되었으며, 실제 거래에 사용하기 전에 충분한 테스트와 검증이 필요합니다.
