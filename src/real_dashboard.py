#!/usr/bin/env python3
"""
네이버 검색광고 대시보드 애플리케이션
리팩토링된 버전 - 모듈화 및 성능 최적화
"""

import os
import sys
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime

# 프로젝트 경로 설정
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import get_config
from src.utils.logger import setup_logger

# DB 연결 테스트 - 실패시 목업 데이터 사용
try:
    from src.services.data_service import data_service
    # DB 연결 테스트
    from config.database import db_config
    with db_config.get_db_connection() as conn:
        pass
    print("✅ DB 연결 성공 - 실제 데이터 사용")
except Exception as e:
    print(f"⚠️ DB 연결 실패 - 목업 데이터 사용: {e}")
    from src.services.mock_data_service import mock_data_service as data_service

# 설정 및 로깅 초기화
config = get_config()
logger = setup_logger(__name__)

# Flask 앱 초기화
app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')

app.config.from_object(config)

# CORS 설정
if config.CORS_ORIGINS == ['*']:
    CORS(app)  # 개발 환경: 모든 오리진 허용
else:
    CORS(app, origins=config.CORS_ORIGINS)  # 프로덕션: 특정 오리진만 허용

# 에러 핸들러
@app.errorhandler(404)
def not_found(error):
    """404 에러 핸들러"""
    logger.warning(f"404 에러 발생: {request.url}")
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500 에러 핸들러"""
    logger.error(f"500 에러 발생: {error}")
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(Exception)
def handle_exception(e):
    """전역 예외 핸들러"""
    logger.error(f"처리되지 않은 예외 발생: {e}", exc_info=True)
    return jsonify({'error': 'An unexpected error occurred'}), 500

# API 라우트
@app.route('/')
def index():
    """메인 대시보드 페이지"""
    try:
        logger.info("대시보드 페이지 접속")
        # 템플릿에 필요한 기본 데이터 전달
        summary = data_service.get_summary_stats()
        return render_template('real_dashboard.html', summary=summary)
    except Exception as e:
        logger.error(f"대시보드 페이지 렌더링 실패: {e}")
        return jsonify({'error': 'Failed to render dashboard'}), 500

@app.route('/api/summary')
def get_summary():
    """대시보드 요약 통계 API"""
    try:
        logger.info("요약 통계 API 호출")
        stats = data_service.get_summary_stats()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"요약 통계 조회 실패: {e}")
        return jsonify({'error': 'Failed to fetch summary statistics'}), 500

@app.route('/api/performance/daily')
def get_daily_performance():
    """일별 성과 데이터 API"""
    try:
        logger.info("일별 성과 데이터 API 호출")
        limit = request.args.get('limit', 30, type=int)
        data = data_service.get_performance_by_date(limit=limit)
        return jsonify(data)
    except Exception as e:
        logger.error(f"일별 성과 데이터 조회 실패: {e}")
        return jsonify({'error': 'Failed to fetch daily performance data'}), 500

@app.route('/api/campaigns')
def get_campaigns():
    """캠페인 성과 데이터 API"""
    try:
        logger.info("캠페인 성과 데이터 API 호출")
        limit = request.args.get('limit', 10, type=int)
        data = data_service.get_campaign_performance(limit=limit)
        return jsonify(data)
    except Exception as e:
        logger.error(f"캠페인 데이터 조회 실패: {e}")
        return jsonify({'error': 'Failed to fetch campaign data'}), 500

@app.route('/api/keywords')
def get_keywords():
    """키워드 성과 데이터 API"""
    try:
        logger.info("키워드 성과 데이터 API 호출")
        limit = request.args.get('limit', 20, type=int)
        data = data_service.get_keyword_performance(limit=limit)
        return jsonify(data)
    except Exception as e:
        logger.error(f"키워드 데이터 조회 실패: {e}")
        return jsonify({'error': 'Failed to fetch keyword data'}), 500

@app.route('/api/adgroups')
def get_adgroups():
    """광고그룹 성과 데이터 API"""
    try:
        logger.info("광고그룹 성과 데이터 API 호출")
        limit = request.args.get('limit', 15, type=int)
        data = data_service.get_ad_group_performance(limit=limit)
        return jsonify(data)
    except Exception as e:
        logger.error(f"광고그룹 데이터 조회 실패: {e}")
        return jsonify({'error': 'Failed to fetch ad group data'}), 500

@app.route('/api/health')
def health_check():
    """헬스 체크 API"""
    try:
        # 데이터베이스 연결 테스트
        from config.database import db_config
        with db_config.get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 FROM dual")
                cursor.fetchone()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '2.0.0'
        })
    except Exception as e:
        logger.error(f"헬스 체크 실패: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 503

# 애플리케이션 종료 처리
def cleanup():
    """애플리케이션 종료 시 정리 작업"""
    try:
        from config.database import db_config
        db_config.close_pool()
        logger.info("애플리케이션 정리 작업 완료")
    except Exception as e:
        logger.error(f"정리 작업 중 오류: {e}")

if __name__ == '__main__':
    try:
        import atexit
        atexit.register(cleanup)
        
        logger.info("네이버 검색광고 대시보드 서버 시작")
        app.run(
            host='0.0.0.0',
            port=int(os.getenv('PORT', 5001)),
            debug=config.DEBUG
        )
    except Exception as e:
        logger.error(f"서버 시작 실패: {e}")
        cleanup()