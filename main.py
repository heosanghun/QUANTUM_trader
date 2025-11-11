"""메인 실행 스크립트

전체 시스템을 실행하는 메인 스크립트입니다.
"""

import sys
from pathlib import Path
from datetime import datetime
import pandas as pd

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config.config import Config
from src.data_pipeline.loaders import MarketDataLoader, NewsDataLoader, OnChainDataLoader
from src.data_pipeline.synchronizer import DataSynchronizer
from src.agent import TSEAgent
from src.backtesting.engine import Backtester
from src.utils.logger import logger


def load_all_data(config: Config) -> pd.DataFrame:
    """모든 데이터 로드
    
    Args:
        config: 설정
    
    Returns:
        pd.DataFrame: 통합된 데이터
    """
    try:
        logger.info("데이터 로드 시작")
        
        # 데이터 로더 생성
        market_loader = MarketDataLoader()
        news_loader = NewsDataLoader()
        onchain_loader = OnChainDataLoader()
        
        # 시세 데이터 로드
        start_date = datetime.strptime(config.MARKET_START_DATE, "%Y-%m-%d")
        end_date = datetime.strptime(config.MARKET_END_DATE, "%Y-%m-%d")
        
        # API 키가 없으면 모의 데이터 사용
        use_mock = not (config.BINANCE_API_KEY and config.BINANCE_API_SECRET)
        market_data = market_loader.fetch_ohlcv(
            symbol=config.MARKET_SYMBOL,
            interval=config.MARKET_INTERVAL,
            start_date=start_date,
            end_date=end_date,
            use_mock=use_mock
        )
        
        # 뉴스 데이터 로드 (선택)
        news_data = None
        try:
            news_data = news_loader.fetch_news(
                keywords=config.NEWS_KEYWORDS,
                start_date=start_date,
                end_date=end_date
            )
        except Exception as e:
            logger.warning(f"뉴스 데이터 로드 실패: {e}")
        
        # 온체인 데이터 로드 (선택)
        onchain_data = None
        try:
            onchain_data = onchain_loader.fetch_metrics(
                metrics=config.ONCHAIN_METRICS,
                start_date=start_date,
                end_date=end_date
            )
        except Exception as e:
            logger.warning(f"온체인 데이터 로드 실패: {e}")
        
        # 데이터 동기화
        synchronizer = DataSynchronizer()
        integrated_data = synchronizer.synchronize(
            market_data=market_data,
            news_data=news_data,
            onchain_data=onchain_data
        )
        
        logger.info(f"데이터 로드 완료: {len(integrated_data)}개 행")
        return integrated_data
        
    except Exception as e:
        logger.error(f"데이터 로드 중 오류 발생: {e}")
        raise


def main():
    """메인 실행 함수"""
    try:
        logger.info("=" * 80)
        logger.info("양자-고전 하이브리드 프레임워크 실행 시작")
        logger.info("=" * 80)
        
        # 설정 로드
        config = Config()
        config.ensure_directories()
        
        # 데이터 로드
        logger.info("1단계: 데이터 로드")
        data = load_all_data(config)
        
        if data.empty:
            logger.error("데이터가 비어있습니다. 종료합니다.")
            return
        
        # 테스트 모드: 데이터 크기 제한
        if config.TEST_MODE and len(data) > config.TEST_DATA_DAYS * 24:
            logger.info(f"테스트 모드: 데이터를 {config.TEST_DATA_DAYS}일로 제한")
            data = data.tail(config.TEST_DATA_DAYS * 24)
        
        # 에이전트 초기화
        logger.info("2단계: 에이전트 초기화")
        agent = TSEAgent(config)
        agent.load_models()
        
        # 백테스팅 실행
        logger.info("3단계: 백테스팅 실행")
        backtester = Backtester(
            initial_capital=config.INITIAL_CAPITAL,
            commission_rate=config.COMMISSION_RATE
        )
        
        results = backtester.run(agent, data)
        
        # 결과 저장
        logger.info("4단계: 결과 저장")
        results_dir = config.RESULTS_DIR
        results_dir.mkdir(parents=True, exist_ok=True)
        
        # 포트폴리오 가치 저장
        if 'portfolio_values' in results and len(results['portfolio_values']) > 0:
            portfolio_file = results_dir / "portfolio_values.csv"
            results['portfolio_values'].to_csv(portfolio_file, encoding='utf-8')
            logger.info(f"포트폴리오 가치 저장: {portfolio_file}")
        
        # 거래 내역 저장
        if 'trades' in results and len(results['trades']) > 0:
            trades_file = results_dir / "trades.csv"
            results['trades'].to_csv(trades_file, encoding='utf-8')
            logger.info(f"거래 내역 저장: {trades_file}")
        
        # 성능 지표 출력
        logger.info("5단계: 성능 지표 출력")
        if 'metrics' in results:
            metrics = results['metrics']
            logger.info("=" * 80)
            logger.info("백테스팅 결과")
            logger.info("=" * 80)
            for key, value in metrics.items():
                if isinstance(value, float):
                    logger.info(f"{key}: {value:.4f}")
                else:
                    logger.info(f"{key}: {value}")
            logger.info("=" * 80)
        
        logger.info("전체 시스템 실행 완료")
        
    except Exception as e:
        logger.error(f"메인 실행 중 오류 발생: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()

