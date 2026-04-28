#!/usr/bin/env python3
"""
테이블 구조 확인 스크립트
"""
import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

def check_tables():
    """테이블 구조 확인"""
    try:
        # DB 연결
        dsn = f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_SERVICE_NAME')}"
        connection = oracledb.connect(
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            dsn=dsn
        )
        cursor = connection.cursor()
        
        # STATS 테이블 구조 확인
        stats_table = os.getenv('STATS_TABLE_NAME', 'NAVER_STATS_BACKUP_20250804_105943')
        print(f"\n=== {stats_table} 테이블 구조 ===")
        cursor.execute(f"""
            SELECT column_name, data_type
            FROM user_tab_columns
            WHERE table_name = '{stats_table}'
            AND ROWNUM <= 20
        """)
        for col in cursor.fetchall():
            print(f"  - {col[0]}: {col[1]}")
        
        # KEYWORDS 테이블 구조 확인
        keywords_table = os.getenv('KEYWORDS_TABLE_NAME', 'NAVER_KEYWORDS_BACKUP_20250804_105943')
        print(f"\n=== {keywords_table} 테이블 구조 ===")
        cursor.execute(f"""
            SELECT column_name, data_type
            FROM user_tab_columns
            WHERE table_name = '{keywords_table}'
            AND ROWNUM <= 20
        """)
        for col in cursor.fetchall():
            print(f"  - {col[0]}: {col[1]}")
        
        # 데이터 개수 확인
        print("\n=== 데이터 개수 확인 ===")
        cursor.execute(f"SELECT COUNT(*) FROM {stats_table}")
        print(f"{stats_table}: {cursor.fetchone()[0]}건")
        
        cursor.execute(f"SELECT COUNT(*) FROM {keywords_table}")
        print(f"{keywords_table}: {cursor.fetchone()[0]}건")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"오류 발생: {e}")

if __name__ == "__main__":
    check_tables()