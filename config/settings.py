import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

class Config:
    """기본 설정 클래스"""
    
    # Flask 설정
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # 데이터베이스 설정
    DB_HOST = os.getenv('DB_HOST')
    DB_PORT = int(os.getenv('DB_PORT', 1521))
    DB_SERVICE_NAME = os.getenv('DB_SERVICE_NAME')
    DB_USER = os.getenv('DB_USER')
    DB_PASSWORD = os.getenv('DB_PASSWORD')
    
    # 연결 풀 설정
    DB_POOL_MIN = int(os.getenv('DB_POOL_MIN', 2))
    DB_POOL_MAX = int(os.getenv('DB_POOL_MAX', 10))
    DB_POOL_INCREMENT = int(os.getenv('DB_POOL_INCREMENT', 1))
    
    # 테이블 설정 (환경 변수로 관리)
    STATS_TABLE = os.getenv('STATS_TABLE_NAME', 'NAVER_STATS_BACKUP_20250804_105943')
    KEYWORDS_TABLE = os.getenv('KEYWORDS_TABLE_NAME', 'NAVER_KEYWORDS_BACKUP_20250804_105943')
    
    # 로깅 설정
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_FILE = os.getenv('LOG_FILE', 'app.log')
    
    # API 설정
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', 30))
    API_MAX_RETRIES = int(os.getenv('API_MAX_RETRIES', 3))
    
    # CORS 설정
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')  # 쉼표로 구분된 도메인 리스트
    
    # 캐시 설정
    CACHE_TYPE = os.getenv('CACHE_TYPE', 'simple')
    CACHE_DEFAULT_TIMEOUT = int(os.getenv('CACHE_DEFAULT_TIMEOUT', 300))

class DevelopmentConfig(Config):
    """개발 환경 설정"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'

class ProductionConfig(Config):
    """운영 환경 설정"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'
    
class TestingConfig(Config):
    """테스트 환경 설정"""
    TESTING = True
    LOG_LEVEL = 'DEBUG'

# 환경별 설정 매핑
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """현재 환경에 맞는 설정 객체 반환"""
    env = os.getenv('FLASK_ENV', 'development')
    return config_map.get(env, config_map['default'])()