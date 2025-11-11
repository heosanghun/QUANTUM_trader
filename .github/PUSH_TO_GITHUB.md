# GitHub 업로드 가이드

## 1. GitHub 저장소 생성

1. GitHub에 로그인: https://github.com
2. "New repository" 클릭
3. 저장소 이름 입력 (예: `quantum-classical-hybrid-trading-agent`)
4. 설명 추가 (선택)
5. Public 또는 Private 선택
6. "Create repository" 클릭

## 2. 로컬 Git 저장소 설정

```bash
# Git 사용자 정보 설정 (처음 한 번만)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 현재 디렉토리에서
cd D:\AI\Quantum\quantum_trader

# 원격 저장소 추가 (YOUR_USERNAME과 REPO_NAME을 실제 값으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# 또는 SSH 사용 시
git remote add origin git@github.com:YOUR_USERNAME/REPO_NAME.git
```

## 3. 파일 커밋 및 푸시

```bash
# 모든 파일 추가
git add .

# 커밋
git commit -m "Initial commit: Quantum-Classical Hybrid Trading Agent

- TSE (Triage-Synthesis-Execution) 아키텍처 구현
- Triage 계층: XGBoost 기반 시장 국면 분류
- Synthesis 계층: InternVL2-8B 기반 전략 생성
- Execution 계층: QAOA 기반 양자 최적화
- 백테스팅 프레임워크 및 성과 지표 계산
- 실제 데이터 기반 백테스팅 완료"

# 메인 브랜치로 푸시
git branch -M main
git push -u origin main
```

## 4. 대용량 파일 처리

만약 모델 파일이나 대용량 데이터 파일이 있다면:

```bash
# Git LFS 설치 (대용량 파일용)
git lfs install

# .gitattributes 파일에 추가
echo "*.pkl filter=lfs diff=lfs merge=lfs -text" >> .gitattributes
echo "*.bin filter=lfs diff=lfs merge=lfs -text" >> .gitattributes
echo "*.safetensors filter=lfs diff=lfs merge=lfs -text" >> .gitattributes

# 다시 추가 및 커밋
git add .gitattributes
git add .
git commit -m "Add Git LFS for large model files"
git push
```

## 5. 환경 변수 파일 주의

`.env` 파일은 `.gitignore`에 포함되어 있어 업로드되지 않습니다.
대신 `.env.example` 파일을 업로드하여 사용자가 참고할 수 있도록 합니다.

## 6. 업로드 후 확인

GitHub 저장소 페이지에서 다음을 확인:
- ✅ 모든 소스 코드 파일
- ✅ README.md
- ✅ requirements.txt
- ✅ 설정 파일들
- ❌ .env 파일 (업로드되지 않아야 함)
- ❌ 로그 파일 (업로드되지 않아야 함)
- ❌ 대용량 모델 파일 (Git LFS 사용 시)

## 7. 추가 커밋

이후 변경사항이 있으면:

```bash
git add .
git commit -m "Update: 변경 사항 설명"
git push
```

## 문제 해결

### 인증 오류
```bash
# Personal Access Token 사용
# GitHub > Settings > Developer settings > Personal access tokens > Generate new token
# 권한: repo (전체)
git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/REPO_NAME.git
```

### 대용량 파일 오류
```bash
# Git LFS 사용 또는 .gitignore에 추가
echo "large_file.bin" >> .gitignore
```

