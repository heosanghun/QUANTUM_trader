"""헬퍼 함수 모듈

유틸리티 함수들을 제공합니다.
"""

import sys
from pathlib import Path
from typing import Any, Dict, Optional
import numpy as np
import pandas as pd

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.utils.logger import logger


def ensure_directory(path: Path) -> None:
    """디렉토리 생성 (없으면)
    
    Args:
        path: 디렉토리 경로
    """
    path.mkdir(parents=True, exist_ok=True)


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """안전한 나눗셈
    
    Args:
        numerator: 분자
        denominator: 분모
        default: 분모가 0일 때 반환할 기본값
    
    Returns:
        float: 나눗셈 결과
    """
    if denominator == 0:
        return default
    return numerator / denominator


def normalize_array(arr: np.ndarray) -> np.ndarray:
    """배열 정규화 (0~1)
    
    Args:
        arr: 정규화할 배열
    
    Returns:
        np.ndarray: 정규화된 배열
    """
    if arr.max() == arr.min():
        return np.zeros_like(arr)
    return (arr - arr.min()) / (arr.max() - arr.min())


def create_chart_image(ohlcv: pd.DataFrame, save_path: Optional[Path] = None) -> np.ndarray:
    """차트 이미지 생성
    
    Args:
        ohlcv: OHLCV 데이터프레임
        save_path: 저장 경로 (선택)
    
    Returns:
        np.ndarray: 차트 이미지 배열
    """
    try:
        import matplotlib
        matplotlib.use('Agg')  # GUI 없이 사용
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 캔들스틱 차트 그리기
        for idx, row in ohlcv.iterrows():
            color = 'green' if row['close'] >= row['open'] else 'red'
            
            # 몸통
            body_height = abs(row['close'] - row['open'])
            body_bottom = min(row['open'], row['close'])
            rect = Rectangle(
                (idx, body_bottom), 1, body_height,
                facecolor=color, edgecolor='black', linewidth=0.5
            )
            ax.add_patch(rect)
            
            # 꼬리
            ax.plot([idx, idx], [row['low'], row['high']], color='black', linewidth=0.5)
        
        ax.set_xlabel('Time')
        ax.set_ylabel('Price')
        ax.set_title('Price Chart')
        ax.grid(True, alpha=0.3)
        
        # 이미지로 변환
        fig.canvas.draw()
        buf = fig.canvas.buffer_rgba()
        image = np.asarray(buf)
        image = image[:, :, :3]  # RGBA -> RGB
        
        if save_path:
            fig.savefig(save_path, dpi=100, bbox_inches='tight')
        
        plt.close(fig)
        
        return image
        
    except Exception as e:
        logger.warning(f"차트 이미지 생성 실패: {e}")
        # 빈 이미지 반환
        return np.zeros((100, 100, 3), dtype=np.uint8)

