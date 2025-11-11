"""양자 최적화 모듈 설치 및 설정 스크립트"""

import subprocess
import sys
from pathlib import Path

def install_package(package_name: str) -> bool:
    """패키지 설치"""
    try:
        print(f"  - {package_name} 설치 중...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name, "--quiet"])
        print(f"    [OK] {package_name} 설치 완료")
        return True
    except subprocess.CalledProcessError as e:
        print(f"    [ERROR] {package_name} 설치 실패: {e}")
        return False

def check_package(package_name: str) -> bool:
    """패키지 설치 여부 확인"""
    try:
        __import__(package_name.replace("-", "_"))
        return True
    except ImportError:
        return False

def main():
    """메인 함수"""
    print("=" * 80)
    print("양자 최적화 모듈 설치 및 설정")
    print("=" * 80)
    
    # 필수 패키지 목록
    quantum_packages = [
        "qiskit>=1.0.0",
        "qiskit-optimization>=0.6.0",
        "qiskit-ibm-runtime>=0.22.0",
        "qiskit-aer>=0.13.0",
        "rustworkx>=0.13.0",
    ]
    
    print("\n[1단계] 패키지 설치 상태 확인...")
    installed = []
    missing = []
    
    for package in quantum_packages:
        package_name = package.split(">=")[0].split("==")[0]
        if check_package(package_name):
            print(f"  [OK] {package_name} 이미 설치됨")
            installed.append(package_name)
        else:
            print(f"  [ ] {package_name} 설치 필요")
            missing.append(package)
    
    if not missing:
        print("\n[OK] 모든 패키지가 설치되어 있습니다!")
        return
    
    print(f"\n[2단계] 누락된 패키지 설치 중... ({len(missing)}개)")
    success_count = 0
    
    for package in missing:
        if install_package(package):
            success_count += 1
    
    print(f"\n[3단계] 설치 결과:")
    print(f"  - 성공: {success_count}/{len(missing)}")
    print(f"  - 실패: {len(missing) - success_count}/{len(missing)}")
    
    if success_count == len(missing):
        print("\n[OK] 모든 패키지 설치 완료!")
    else:
        print("\n[WARNING] 일부 패키지 설치에 실패했습니다.")
        print("수동으로 설치하세요:")
        for package in missing:
            print(f"  pip install {package}")
    
    # IBM Quantum API 설정 안내
    print("\n" + "=" * 80)
    print("IBM Quantum API 설정 안내")
    print("=" * 80)
    print("\n양자 최적화를 사용하려면 IBM Quantum API 토큰이 필요합니다.")
    print("\n1. IBM Quantum Platform 가입:")
    print("   https://quantum.ibm.com/")
    print("\n2. API 토큰 생성:")
    print("   - 대시보드 > Account > API Token")
    print("   - 'Create token' 클릭")
    print("\n3. .env 파일에 토큰 추가:")
    print("   IBM_QUANTUM_API_TOKEN=your_token_here")
    print("\n4. 인증 설정:")
    print("   python -c \"from qiskit_ibm_runtime import QiskitRuntimeService; QiskitRuntimeService.save_account(token='your_token')\"")
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()

