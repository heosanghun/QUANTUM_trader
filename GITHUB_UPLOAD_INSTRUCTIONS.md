# GitHub 업로드 완료 가이드

## ✅ 준비 완료

모든 파일이 Git에 추가되고 커밋되었습니다.

## 📋 다음 단계

### 1. GitHub 저장소 생성

1. https://github.com 에 로그인
2. 우측 상단 "+" 버튼 클릭 → "New repository"
3. 저장소 정보 입력:
   - **Repository name**: `quantum-classical-hybrid-trading-agent` (또는 원하는 이름)
   - **Description**: `양자-고전 하이브리드 프레임워크를 이용한 강건한 암호화폐 자동매매 에이전트`
   - **Visibility**: Public 또는 Private 선택
   - **Initialize this repository with**: 체크하지 않음 (이미 로컬에 파일이 있음)
4. "Create repository" 클릭

### 2. 원격 저장소 연결 및 푸시

GitHub 저장소 생성 후 나타나는 페이지에서 다음 명령어를 복사하여 실행:

```bash
# 원격 저장소 추가 (YOUR_USERNAME과 REPO_NAME을 실제 값으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# 또는 SSH 사용 시
git remote add origin git@github.com:YOUR_USERNAME/REPO_NAME.git

# 메인 브랜치로 푸시
git branch -M main
git push -u origin main
```

### 3. 빠른 실행 (PowerShell)

```powershell
# 저장소 URL을 실제 값으로 변경하세요
$REPO_URL = "https://github.com/YOUR_USERNAME/REPO_NAME.git"

# 원격 저장소 추가
git remote add origin $REPO_URL

# 브랜치 이름 변경 (필요시)
git branch -M main

# 푸시
git push -u origin main
```

## ⚠️ 주의사항

### 1. 인증 필요
GitHub에 푸시하려면 인증이 필요합니다:

**방법 1: Personal Access Token (권장)**
1. GitHub > Settings > Developer settings > Personal access tokens > Tokens (classic)
2. "Generate new token" 클릭
3. 권한 선택: `repo` (전체)
4. 토큰 생성 후 복사
5. 푸시 시 비밀번호 대신 토큰 사용

**방법 2: GitHub CLI**
```bash
# GitHub CLI 설치 후
gh auth login
git push -u origin main
```

### 2. 대용량 파일
모델 파일(`.pkl`)이 포함되어 있을 수 있습니다. 필요시 Git LFS 사용:

```bash
# Git LFS 설치
git lfs install

# .gitattributes 파일 생성
echo "*.pkl filter=lfs diff=lfs merge=lfs -text" >> .gitattributes
echo "*.bin filter=lfs diff=lfs merge=lfs -text" >> .gitattributes

# 다시 커밋
git add .gitattributes
git commit -m "Add Git LFS for model files"
git push
```

### 3. 민감한 정보
- `.env` 파일은 `.gitignore`에 포함되어 있어 업로드되지 않습니다 ✅
- API 키나 토큰이 코드에 하드코딩되어 있지 않은지 확인하세요

## 📁 업로드되는 파일

### ✅ 업로드됨
- 모든 소스 코드 (`src/`)
- 설정 파일 (`config/`)
- 스크립트 (`scripts/`)
- 문서 (`*.md`)
- `requirements.txt`
- `.gitignore`
- `.env.example`

### ❌ 업로드되지 않음
- `.env` (환경 변수, 민감한 정보)
- `logs/` (로그 파일)
- `__pycache__/` (Python 캐시)
- `.pkl` 파일 (모델 파일, Git LFS 사용 시에만)

## 🔍 확인 방법

푸시 후 GitHub 저장소 페이지에서:
1. 모든 파일이 업로드되었는지 확인
2. README.md가 제대로 표시되는지 확인
3. 파일 구조가 올바른지 확인

## 📝 추가 정보

자세한 내용은 `.github/PUSH_TO_GITHUB.md` 파일을 참조하세요.

