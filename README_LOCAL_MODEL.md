# 로컬 모델 사용 가이드

로컬에 있는 InternVL2 모델을 사용하여 Synthesis 계층을 실행할 수 있습니다.

## 모델 경로 설정 방법

### 방법 1: 환경 변수 설정 (권장)

PowerShell:
```powershell
$env:SYNTHESIS_MODEL_PATH="D:/AI/Quantum/model/InternVL2_8B"
python main.py
```

Linux/Mac:
```bash
export SYNTHESIS_MODEL_PATH="/path/to/InternVL2_8B"
python main.py
```

### 방법 2: .env 파일 사용

`.env` 파일에 다음을 추가:
```
SYNTHESIS_MODEL_PATH=D:/AI/Quantum/model/InternVL2_8B
```

### 방법 3: 설정 스크립트 사용

```bash
python scripts/setup_local_model.py "D:/AI/Quantum/model/InternVL2_8B"
```

이 스크립트는 환경 변수를 설정하고 `.env` 파일에 추가하는 방법을 안내합니다.

## 모델 경로 확인

모델 경로가 올바르게 설정되었는지 확인:

```python
import os
from pathlib import Path

model_path = os.getenv("SYNTHESIS_MODEL_PATH")
if model_path and Path(model_path).exists():
    print(f"✓ 모델 경로 확인: {model_path}")
else:
    print("✗ 모델 경로가 설정되지 않았거나 존재하지 않습니다.")
```

## 동작 방식

1. **로컬 경로 우선**: 환경 변수 `SYNTHESIS_MODEL_PATH` 또는 설정 파일의 `model_path`가 있으면 로컬 모델을 사용합니다.
2. **HuggingFace 폴백**: 로컬 경로가 없으면 HuggingFace에서 모델을 다운로드합니다.
3. **자동 감지**: 모델 경로가 존재하는지 자동으로 확인하고, 없으면 경고 메시지를 출력합니다.

## 주의사항

- 모델 경로는 **디렉토리**여야 합니다 (파일이 아님).
- 모델 디렉토리에는 다음 파일들이 있어야 합니다:
  - `config.json` 또는 `config.yaml`
  - 모델 가중치 파일들 (`.bin`, `.safetensors` 등)
  - `tokenizer.json` 또는 `tokenizer_config.json`

## 문제 해결

### 모델을 찾을 수 없음

```
경고: 로컬 모델 경로가 존재하지 않습니다: D:/AI/Quantum/model/InternVL2_8B
```

**해결 방법**:
1. 모델 경로가 올바른지 확인
2. 경로에 공백이나 특수문자가 있는지 확인
3. Windows에서는 슬래시(`/`) 또는 백슬래시(`\\`) 모두 사용 가능

### 메모리 부족

큰 모델을 로드할 때 메모리 부족 오류가 발생할 수 있습니다.

**해결 방법**:
- `config/model_config.py`에서 `torch_dtype`을 `"float16"` 또는 `"bfloat16"`으로 설정
- `device_map="cpu"`로 설정하여 CPU에 로드
- 모델 양자화 사용

## 예제

```python
from config.model_config import SynthesisModelConfig
from src.classical_ai.synthesis import SynthesisModel

# 로컬 모델 경로 설정
config = SynthesisModelConfig()
config.model_path = "D:/AI/Quantum/model/InternVL2_8B"

# 모델 로드
model = SynthesisModel(config)
model.load_base_model()
```

