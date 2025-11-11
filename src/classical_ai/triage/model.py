"""Triage 계층 모델

XGBoost를 사용하여 시장 국면을 분류합니다.
"""

import sys
from pathlib import Path
from typing import Tuple, Dict, Optional
import pandas as pd
import numpy as np
import pickle

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    import xgboost as xgb
except ImportError:
    xgb = None
    raise ImportError("xgboost가 설치되지 않았습니다. pip install xgboost")

from config.config import Config
from config.model_config import TriageModelConfig
from src.utils.logger import logger


class TriageModel:
    """Triage 계층 모델
    
    XGBoost를 사용하여 시장 국면을 분류합니다.
    시장 국면: {상승, 하락, 횡보}
    """
    
    def __init__(self, config: Optional[TriageModelConfig] = None):
        """초기화
        
        Args:
            config: Triage 모델 설정 (None이면 기본값 사용)
        """
        if xgb is None:
            raise ImportError("xgboost가 설치되지 않았습니다.")
        
        if config is None:
            config = TriageModelConfig()
        
        self.config = config
        self.model: Optional[xgb.XGBClassifier] = None
        self.label_encoder: Optional[Dict[str, int]] = None
        self.reverse_label_encoder: Optional[Dict[int, str]] = None
        self.is_trained = False
        
        logger.info("TriageModel 초기화 완료")
    
    def train(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        validation_split: float = 0.2
    ) -> Dict[str, float]:
        """모델 훈련
        
        Args:
            X: 특징 데이터프레임
            y: 레이블 시리즈 (문자열: '상승', '하락', '횡보')
            validation_split: 검증 세트 비율
        
        Returns:
            dict: 훈련 결과 메트릭
        """
        try:
            logger.info("Triage 모델 훈련 시작")
            
            # 레이블 인코딩
            unique_labels = y.unique()
            self.label_encoder = {label: idx for idx, label in enumerate(sorted(unique_labels))}
            self.reverse_label_encoder = {idx: label for label, idx in self.label_encoder.items()}
            
            y_encoded = y.map(self.label_encoder)
            
            # 데이터 분할
            split_idx = int(len(X) * (1 - validation_split))
            X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
            y_train, y_val = y_encoded.iloc[:split_idx], y_encoded.iloc[split_idx:]
            
            # XGBoost 모델 생성
            self.model = xgb.XGBClassifier(
                n_estimators=self.config.n_estimators,
                max_depth=self.config.max_depth,
                learning_rate=self.config.learning_rate,
                subsample=self.config.subsample,
                colsample_bytree=self.config.colsample_bytree,
                min_child_weight=self.config.min_child_weight,
                gamma=self.config.gamma,
                reg_alpha=self.config.reg_alpha,
                reg_lambda=self.config.reg_lambda,
                random_state=self.config.random_state,
                eval_metric='mlogloss',
                use_label_encoder=False
            )
            
            # 훈련
            # XGBoost 버전에 따라 다르게 처리
            try:
                # 최신 XGBoost 방식 시도
                self.model.fit(
                    X_train, y_train,
                    eval_set=[(X_val, y_val)],
                    verbose=False
                )
            except Exception as e:
                # 오류 발생 시 기본 훈련
                logger.warning(f"평가 세트 없이 훈련: {e}")
                self.model.fit(X_train, y_train, verbose=False)
            
            self.is_trained = True
            
            # 특징 이름 저장 (예측 시 순서 맞추기 위해)
            self.feature_names = list(X_train.columns)
            
            # 평가
            train_score = self.model.score(X_train, y_train)
            val_score = self.model.score(X_val, y_val)
            
            results = {
                'train_accuracy': train_score,
                'val_accuracy': val_score
            }
            
            logger.info(f"Triage 모델 훈련 완료: Train Acc={train_score:.4f}, Val Acc={val_score:.4f}")
            return results
            
        except Exception as e:
            logger.error(f"Triage 모델 훈련 중 오류 발생: {e}")
            raise
    
    def predict(
        self,
        X: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """예측 및 신뢰도 점수 반환
        
        Args:
            X: 특징 데이터프레임
        
        Returns:
            tuple: (predictions, confidence_scores)
                - predictions: 예측된 레이블 인덱스 배열
                - confidence_scores: 최대 확률 점수 배열 (신뢰도)
        """
        if not self.is_trained or self.model is None:
            raise ValueError("모델이 훈련되지 않았습니다. train()을 먼저 호출하세요.")
        
        try:
            # 특징 순서 맞추기
            if hasattr(self, 'feature_names'):
                # 학습 시 사용한 특징 순서로 정렬
                missing_cols = set(self.feature_names) - set(X.columns)
                if missing_cols:
                    # 누락된 컬럼은 0으로 채움
                    for col in missing_cols:
                        X[col] = 0
                X = X[self.feature_names]
            
            # 예측 확률
            proba = self.model.predict_proba(X)
            
            # 예측 레이블
            predictions = self.model.predict(X)
            
            # 결과 검증
            if proba is None or predictions is None:
                raise ValueError("모델 예측 결과가 None입니다.")
            
            # 배열로 변환
            predictions = np.asarray(predictions)
            proba = np.asarray(proba)
            
            # 신뢰도 점수 (최대 확률)
            confidence_scores = np.max(proba, axis=1)
            
            return predictions, confidence_scores
            
        except Exception as e:
            logger.error(f"예측 중 오류 발생: {e}")
            raise
    
    def predict_with_labels(
        self,
        X: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """예측 및 레이블 반환
        
        Args:
            X: 특징 데이터프레임
        
        Returns:
            tuple: (predictions, predictions_labels, confidence_scores)
        """
        try:
            predictions, confidence_scores = self.predict(X)
            
            # 예측 결과가 비어있는지 확인
            if predictions is None or len(predictions) == 0:
                raise ValueError("예측 결과가 비어있습니다.")
            
            # 레이블로 변환
            if self.reverse_label_encoder is None:
                # 기본 레이블 인코더 사용
                default_labels = {0: '상승', 1: '하락', 2: '횡보'}
                predictions_labels = np.array([
                    default_labels.get(int(pred), '횡보') for pred in predictions
                ])
            else:
                predictions_labels = np.array([
                    self.reverse_label_encoder.get(int(pred), '횡보') for pred in predictions
                ])
            
            return predictions, predictions_labels, confidence_scores
            
        except Exception as e:
            logger.error(f"predict_with_labels 오류: {e}")
            # 기본값 반환
            default_predictions = np.array([2])  # '횡보'
            default_labels = np.array(['횡보'])
            default_confidence = np.array([0.5])
            return default_predictions, default_labels, default_confidence
    
    def save(self, filepath: Path) -> None:
        """모델 저장
        
        Args:
            filepath: 저장 경로
        """
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            model_data = {
                'model': self.model,
                'label_encoder': self.label_encoder,
                'reverse_label_encoder': self.reverse_label_encoder,
                'config': self.config,
                'is_trained': self.is_trained,
                'feature_names': getattr(self, 'feature_names', None)
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"모델 저장 완료: {filepath}")
            
        except Exception as e:
            logger.error(f"모델 저장 실패: {e}")
            raise
    
    def load(self, filepath: Path) -> None:
        """모델 로드
        
        Args:
            filepath: 로드할 파일 경로
        """
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.label_encoder = model_data['label_encoder']
            self.reverse_label_encoder = model_data['reverse_label_encoder']
            self.config = model_data.get('config', TriageModelConfig())
            self.is_trained = model_data.get('is_trained', False)
            self.feature_names = model_data.get('feature_names', None)
            
            logger.info(f"모델 로드 완료: {filepath}")
            
        except Exception as e:
            logger.error(f"모델 로드 실패: {e}")
            raise

