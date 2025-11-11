# 로컬 모델을 사용한 빠른 시작

로컬에 있는 InternVL2 모델(`D:/AI/Quantum/model/InternVL2_8B`)을 사용하여 시스템을 실행하는 방법입니다.

## 1. 환경 변수 설정

PowerShell에서:
```powershell
$env:SYNTHESIS_MODEL_PATH="D:/AI/Quantum/model/InternVL2_8B"
```

또는 스크립트 사용:
```powershell
python scripts/setup_local_model.py "D:/AI/Quantum/model/InternVL2_8B"
```

## 2. 시스템 실행

```powershell
python main.py
```

## 3. 확인 사항

시스템이 시작되면 로그에서 다음 메시지를 확인할 수 있습니다:

```
INFO - 로컬 Synthesis 모델 경로 발견: D:/AI/Quantum/model/InternVL2_8B
INFO - 베이스 모델 로드 시작 (로컬): D:/AI/Quantum/model/InternVL2_8B
INFO - Synthesis 모델 로드 완료 (로컬)
```

## 장점

1. **인터넷 연결 불필요**: HuggingFace에서 모델을 다운로드할 필요가 없습니다.
2. **빠른 로딩**: 로컬 디스크에서 직접 로드하므로 더 빠릅니다.
3. **오프라인 사용**: 인터넷 연결 없이도 시스템을 실행할 수 있습니다.

## 문제 해결

### 모델을 찾을 수 없음

환경 변수가 제대로 설정되었는지 확인:
```powershell
echo $env:SYNTHESIS_MODEL_PATH
```

### 모델 로드 실패

모델 디렉토리에 필요한 파일들이 있는지 확인:
- `config.json`
- 모델 가중치 파일들
- `tokenizer.json` 또는 `tokenizer_config.json`

자세한 내용은 `README_LOCAL_MODEL.md`를 참조하세요.

