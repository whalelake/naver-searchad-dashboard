import os
import logging
import oracledb
from dotenv import load_dotenv
from contextlib import contextmanager
from typing import Optional

load_dotenv()

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConfig:
    """데이터베이스 연결 풀 관리 클래스"""
    
    _instance = None
    _pool = None
    
    def __new__(cls):
        """싱글톤 패턴 구현"""
        if cls._instance is None:
            cls._instance = super(DatabaseConfig, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """데이터베이스 설정 초기화"""
        if not hasattr(self, 'initialized'):
            # DB_USER와 DB_USERNAME 둘 다 지원
            self.host = os.getenv('DB_HOST')
            self.port = int(os.getenv('DB_PORT', 1521))
            self.service_name = os.getenv('DB_SERVICE_NAME')
            self.user = os.getenv('DB_USER') or os.getenv('DB_USERNAME')
            self.password = os.getenv('DB_PASSWORD')
            
            # 연결 풀 설정
            self.pool_min = int(os.getenv('DB_POOL_MIN', 2))
            self.pool_max = int(os.getenv('DB_POOL_MAX', 10))
            self.pool_increment = int(os.getenv('DB_POOL_INCREMENT', 1))
            
            self.initialized = True
            self._create_pool()
    
    def _create_pool(self):
        """데이터베이스 연결 풀 생성"""
        try:
            if self._pool is None:
                self._pool = oracledb.create_pool(
                    user=self.user,
                    password=self.password,
                    dsn=f"{self.host}:{self.port}/{self.service_name}",
                    min=self.pool_min,
                    max=self.pool_max,
                    increment=self.pool_increment,
                    getmode=oracledb.POOL_GETMODE_WAIT,
                    timeout=60,
                    ping_interval=60
                )
                logger.info(f"데이터베이스 연결 풀 생성 완료 (min:{self.pool_min}, max:{self.pool_max})")
        except oracledb.DatabaseError as e:
            logger.error(f"데이터베이스 연결 풀 생성 실패: {e}")
            raise
    
    def get_connection(self):
        """풀에서 연결 획득"""
        try:
            if self._pool is None:
                self._create_pool()
            connection = self._pool.acquire()
            return connection
        except oracledb.DatabaseError as e:
            logger.error(f"데이터베이스 연결 획득 실패: {e}")
            raise
    
    @contextmanager
    def get_db_connection(self):
        """컨텍스트 매니저를 사용한 안전한 연결 관리"""
        connection = None
        try:
            connection = self.get_connection()
            yield connection
        except oracledb.DatabaseError as e:
            logger.error(f"데이터베이스 작업 중 오류 발생: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if connection:
                try:
                    self._pool.release(connection)
                except Exception as e:
                    logger.error(f"연결 반환 중 오류: {e}")
    
    @contextmanager
    def get_db_cursor(self, **cursor_kwargs):
        """커서를 포함한 컨텍스트 매니저"""
        with self.get_db_connection() as connection:
            cursor = None
            try:
                cursor = connection.cursor(**cursor_kwargs)
                yield cursor
            finally:
                if cursor:
                    cursor.close()
    
    def close_pool(self):
        """연결 풀 종료"""
        if self._pool:
            try:
                self._pool.close(force=True)
                logger.info("데이터베이스 연결 풀 종료")
            except Exception as e:
                logger.error(f"연결 풀 종료 중 오류: {e}")
            finally:
                self._pool = None

# 전역 인스턴스
db_config = DatabaseConfig()