"""TSE 에이전트 모듈

Triage-Synthesis-Execution 3단계 계층을 통합한 에이전트입니다.
"""

import sys
from pathlib import Path
from typing import Dict, Optional, Tuple
import pandas as pd
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from config.model_config import SynthesisModelConfig
from src.classical_ai.triage import TechnicalIndicators, TriageModel, DynamicRouter
from src.classical_ai.synthesis import SynthesisModel, StrategyGenerator, StrategyVectorizer
from src.quantum_ai.qubo import TacticalExecutionProblem, QUBOConverter
from src.quantum_ai.qaoa import QAOASolver
from src.utils.logger import logger


class TSEAgent:
    """TSE (Triage-Synthesis-Execution) 에이전트
    
    논문에 기술된 3단계 계층적 의사결정 시스템을 구현합니다.
    """
    
    def __init__(self, config: Optional[Config] = None):
        """초기화
        
        Args:
            config: 설정 (None이면 기본값 사용)
        """
        if config is None:
            config = Config()
        
        self.config = config
        
        # Triage 계층
        self.indicators = TechnicalIndicators()
        self.triage_model = None  # 나중에 로드
        self.router = DynamicRouter()
        
        # Synthesis 계층
        synthesis_config = SynthesisModelConfig()
        self.synthesis_model = SynthesisModel(synthesis_config)
        self.strategy_generator = None
        self.vectorizer = StrategyVectorizer()
        
        # Execution 계층 (선택적)
        try:
            self.qubo_converter = QUBOConverter()
            self.qaoa_solver = QAOASolver(use_simulator=config.USE_SIMULATOR)
        except Exception as e:
            logger.warning(f"양자 최적화 모듈 초기화 실패: {e}. 양자 최적화 없이 실행합니다.")
            self.qubo_converter = None
            self.qaoa_solver = None
        
        logger.info("TSEAgent 초기화 완료")
    
    def load_models(self) -> None:
        """모델 로드"""
        try:
            logger.info("모델 로드 시작")
            
            # Triage 모델 로드
            if self.config.TRIAGE_MODEL_PATH.exists():
                self.triage_model = TriageModel()
                self.triage_model.load(self.config.TRIAGE_MODEL_PATH)
                logger.info("Triage 모델 로드 완료")
            else:
                logger.warning("Triage 모델이 없습니다. 학습이 필요합니다.")
            
            # Synthesis 모델 로드 (로컬 경로 우선)
            import os
            model_path = os.getenv("SYNTHESIS_MODEL_PATH") or self.synthesis_model.config.model_path
            
            if model_path and Path(model_path).exists():
                # 로컬 모델 경로가 있으면 사용
                logger.info(f"로컬 Synthesis 모델 경로 발견: {model_path}")
                self.synthesis_model.config.model_path = model_path
                self.synthesis_model.load_base_model()
                # 어댑터가 있으면 로드
                adapter_path = Path(model_path) / "adapter"
                if adapter_path.exists():
                    self.synthesis_model.load_adapter(adapter_path)
                self.strategy_generator = StrategyGenerator(self.synthesis_model)
                logger.info("Synthesis 모델 로드 완료 (로컬)")
            elif self.config.SYNTHESIS_MODEL_PATH.exists():
                # 설정 파일에 경로가 있으면 사용
                self.synthesis_model.load_base_model()
                adapter_path = self.config.SYNTHESIS_MODEL_PATH / "adapter"
                if adapter_path.exists():
                    self.synthesis_model.load_adapter(adapter_path)
                self.strategy_generator = StrategyGenerator(self.synthesis_model)
                logger.info("Synthesis 모델 로드 완료")
            else:
                logger.warning("Synthesis 모델 경로가 없습니다.")
                logger.info("로컬 모델을 사용하려면:")
                logger.info("  1. 환경 변수 설정: $env:SYNTHESIS_MODEL_PATH='D:/AI/Quantum/model/InternVL2_8B'")
                logger.info("  2. 또는 .env 파일에 추가: SYNTHESIS_MODEL_PATH=D:/AI/Quantum/model/InternVL2_8B")
                logger.info("  3. 또는 scripts/setup_local_model.py 실행")
            
            logger.info("모델 로드 완료")
            
        except Exception as e:
            logger.error(f"모델 로드 중 오류 발생: {e}")
            raise
    
    def decide(
        self,
        market_data: pd.DataFrame,
        news_data: Optional[pd.DataFrame] = None,
        onchain_data: Optional[pd.DataFrame] = None
    ) -> Dict:
        """의사결정 프로세스
        
        1. Triage 계층 실행
        2. 신뢰도에 따른 라우팅
        3. 필요시 Synthesis 계층 실행
        4. Quantum Optimizer 실행
        5. 최종 거래 결정 반환
        
        Args:
            market_data: 시장 데이터 (OHLCV)
            news_data: 뉴스 데이터 (선택)
            onchain_data: 온체인 데이터 (선택)
        
        Returns:
            dict: 거래 결정
                - action: 'buy', 'sell', 'hold'
                - quantity: 수량
                - confidence: 신뢰도
        """
        try:
            # 1. Triage 계층: 기술적 지표 계산
            indicators_df = self.indicators.calculate_all_indicators(market_data)
            
            # Triage 모델이 있으면 예측
            predictions = None
            prediction_label = '횡보'
            confidence = 0.5
            
            if self.triage_model is not None:
                # 특징 추출 (기술적 지표)
                features = indicators_df.select_dtypes(include=[np.number]).fillna(0)
                
                # XGBoost는 특징 순서가 중요하므로, 학습 시 사용한 순서로 정렬
                # 모델에 저장된 특징 순서가 있다면 사용, 없으면 현재 순서 사용
                try:
                    # 마지막 행만 예측 (현재 시점)
                    features_last = features.iloc[[-1]]
                    predictions, predictions_labels, confidence_scores = self.triage_model.predict_with_labels(features_last)
                    
                    # 신뢰도
                    confidence = float(confidence_scores[-1]) if len(confidence_scores) > 0 else 0.5
                    prediction_label = predictions_labels[-1] if len(predictions_labels) > 0 else '횡보'
                except Exception as e:
                    logger.warning(f"Triage 모델 예측 실패: {e}. 기본 결정 사용")
                    prediction_label = '횡보'
                    confidence = 0.5
                    predictions = None
                
                # 2. 동적 라우팅
                prediction_idx = int(predictions[-1]) if predictions is not None and len(predictions) > 0 else 0
                should_execute_directly, reason = self.router.route(
                    prediction_idx,
                    confidence
                )
                
                strategy_text = None
                strategy_vector = None
                
                if should_execute_directly:
                    # 높은 신뢰도: Triage 판별 결과를 직접 사용
                    # Synthesis 계층은 건너뛰고 바로 Execution 계층으로
                    logger.debug(f"높은 신뢰도로 Triage 결과 사용: {prediction_label}, 신뢰도={confidence:.3f}")
                    
                    # Triage 판별 결과를 전략으로 변환
                    if prediction_label == '상승':
                        strategy_text = f"시장이 상승 국면입니다. 매수 전략을 수립합니다. (신뢰도: {confidence:.3f})"
                    elif prediction_label == '하락':
                        strategy_text = f"시장이 하락 국면입니다. 매도 전략을 수립합니다. (신뢰도: {confidence:.3f})"
                    else:
                        strategy_text = f"시장이 횡보 국면입니다. 관망 전략을 수립합니다. (신뢰도: {confidence:.3f})"
                    
                    # 전략 벡터화
                    strategy_vector = self.vectorizer.vectorize(strategy_text)
                else:
                    # 낮은 신뢰도: Synthesis 계층으로 전략 생성
                    logger.debug(f"낮은 신뢰도로 Synthesis 계층 실행: 신뢰도={confidence:.3f}")
                    
                    # 3. Synthesis 계층: 전략 생성
                    if self.strategy_generator is not None and self.synthesis_model.is_loaded:
                        try:
                            # 전략 생성
                            strategy_text = self.strategy_generator.generate_strategy(
                                chart_image=None,  # 간단화를 위해 None
                                news_text=news_data.to_string() if news_data is not None else "",
                                onchain_data=onchain_data.to_dict() if onchain_data is not None else {}
                            )
                            
                            # 전략 벡터화
                            strategy_vector = self.vectorizer.vectorize(strategy_text)
                        except Exception as e:
                            logger.warning(f"Synthesis 계층 전략 생성 실패: {e}. Triage 결과 사용")
                            # 실패 시 Triage 결과 사용
                            if prediction_label == '상승':
                                strategy_text = f"시장이 상승 국면일 가능성이 있습니다. (신뢰도: {confidence:.3f})"
                            elif prediction_label == '하락':
                                strategy_text = f"시장이 하락 국면일 가능성이 있습니다. (신뢰도: {confidence:.3f})"
                            else:
                                strategy_text = f"시장이 횡보 국면일 가능성이 있습니다. (신뢰도: {confidence:.3f})"
                            strategy_vector = self.vectorizer.vectorize(strategy_text)
                    else:
                        # Synthesis 모델이 없으면 Triage 결과 사용
                        logger.warning("Synthesis 모델이 로드되지 않았습니다. Triage 결과 사용")
                        if prediction_label == '상승':
                            strategy_text = f"시장이 상승 국면일 가능성이 있습니다. (신뢰도: {confidence:.3f})"
                        elif prediction_label == '하락':
                            strategy_text = f"시장이 하락 국면일 가능성이 있습니다. (신뢰도: {confidence:.3f})"
                        else:
                            strategy_text = f"시장이 횡보 국면일 가능성이 있습니다. (신뢰도: {confidence:.3f})"
                        strategy_vector = self.vectorizer.vectorize(strategy_text)
                
            # 4. Execution 계층: Quantum Optimizer - 전술 실행 최적화
            # 논문에 따르면 Execution 계층은 항상 실행되어야 함
            # (신뢰도가 높으면 Triage 결과 사용, 낮으면 Synthesis 전략 사용)
            if strategy_vector is not None:
                if self.qubo_converter is not None and self.qaoa_solver is not None:
                    try:
                        # QUBO 문제 공식화
                        problem = TacticalExecutionProblem(
                            strategy_vector=strategy_vector,
                            market_data=market_data,
                            budget=self.config.INITIAL_CAPITAL * 0.1,  # 예산의 10%
                            max_trades=3,
                            time_horizon=24  # 24시간
                        )
                        
                        # QUBO 변환
                        qubo = self.qubo_converter.convert_to_qubo(problem)
                        
                        # QAOA로 해결
                        result = self.qaoa_solver.solve(qubo)
                        
                        # 최적 해 파싱
                        optimal_solution = result['optimal_solution']
                        
                        # 거래 결정 생성
                        if np.sum(optimal_solution) > 0:
                            # 거래가 있는 경우
                            action = 'buy'  # 예시
                            quantity = np.sum(optimal_solution) * 0.1  # 예시
                        else:
                            action = 'hold'
                            quantity = 0.0
                        
                        return {
                            'action': action,
                            'quantity': quantity,
                            'confidence': confidence if 'confidence' in locals() else 0.8,
                            'reason': 'quantum_optimization',
                            'strategy': strategy_text,
                            'triage_label': prediction_label if 'prediction_label' in locals() else None,
                            'used_synthesis': not should_execute_directly if 'should_execute_directly' in locals() else False
                        }
                    except Exception as e:
                        logger.warning(f"양자 최적화 실패: {e}. 기본 전략 사용")
                        # 양자 최적화 실패 시 기본 전략 사용
                        if 'prediction_label' in locals():
                            if prediction_label == '상승':
                                action = 'buy'
                                quantity = 0.1
                            elif prediction_label == '하락':
                                action = 'sell'
                                quantity = 0.1
                            else:
                                action = 'hold'
                                quantity = 0.0
                        else:
                            action = 'hold'
                            quantity = 0.0
                        
                        return {
                            'action': action,
                            'quantity': quantity,
                            'confidence': confidence if 'confidence' in locals() else 0.5,
                            'reason': 'quantum_optimization_fallback',
                            'strategy': strategy_text,
                            'triage_label': prediction_label if 'prediction_label' in locals() else None,
                            'used_synthesis': not should_execute_directly if 'should_execute_directly' in locals() else False
                        }
            else:
                # strategy_vector가 None인 경우 (모델이 없는 경우)
                logger.warning("전략 벡터가 생성되지 않았습니다. 기본 결정 사용")
                # Triage 모델이 있으면 기본 결정 사용
                if 'prediction_label' in locals() and prediction_label != '횡보':
                    if prediction_label == '상승':
                        action = 'buy'
                        quantity = 0.05
                    elif prediction_label == '하락':
                        action = 'sell'
                        quantity = 0.05
                    else:
                        action = 'hold'
                        quantity = 0.0
                else:
                    action = 'hold'
                    quantity = 0.0
                
                return {
                    'action': action,
                    'quantity': quantity,
                    'confidence': confidence if 'confidence' in locals() else 0.0,
                    'reason': 'no_strategy',
                    'strategy': None,
                    'triage_label': prediction_label if 'prediction_label' in locals() else None
                }
            
            # 기본 결정 (모델이 없는 경우)
            return {
                'action': 'hold',
                'quantity': 0.0,
                'confidence': 0.0,
                'reason': 'no_models'
            }
            
        except Exception as e:
            logger.error(f"의사결정 중 오류 발생: {e}")
            # 오류 발생 시 보수적 결정
            return {
                'action': 'hold',
                'quantity': 0.0,
                'confidence': 0.0,
                'reason': f'error: {str(e)}'
            }

