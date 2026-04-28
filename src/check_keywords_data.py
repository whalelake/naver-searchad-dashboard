#!/usr/bin/env python3
"""
NAVER_KEYWORDS_BACKUP 테이블 데이터 구조 및 내용 확인
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.database import DatabaseConfig

def check_keywords_backup_table():
    """키워드 백업 테이블 구조 및 데이터 확인"""
    
    db_config = DatabaseConfig()
    connection = db_config.get_connection()
    cursor = connection.cursor()
    
    try:
        print("=" * 80)
        print("🔑 NAVER_KEYWORDS_BACKUP_20250804_105943 테이블 분석")
        print("=" * 80)
        
        # 1. 테이블 존재 확인
        cursor.execute("""
            SELECT COUNT(*) FROM user_tables 
            WHERE table_name = 'NAVER_KEYWORDS_BACKUP_20250804_105943'
        """)
        table_exists = cursor.fetchone()[0]
        
        if table_exists == 0:
            print("❌ 테이블이 존재하지 않습니다.")
            return
        
        print("✅ 테이블 존재 확인")
        
        # 2. 테이블 구조 확인
        print("\n📋 테이블 구조:")
        cursor.execute("""
            SELECT column_name, data_type, data_length, nullable
            FROM user_tab_columns
            WHERE table_name = 'NAVER_KEYWORDS_BACKUP_20250804_105943'
            ORDER BY column_id
        """)
        
        columns = cursor.fetchall()
        for col in columns:
            nullable = "NULL" if col[3] == 'Y' else "NOT NULL"
            print(f"   {col[0]:<25} {col[1]:<15} {col[2]:<10} {nullable}")
        
        # 3. 총 레코드 수
        cursor.execute("SELECT COUNT(*) FROM NAVER_KEYWORDS_BACKUP_20250804_105943")
        total_records = cursor.fetchone()[0]
        print(f"\n📊 총 레코드 수: {total_records:,}개")
        
        # 4. 데이터 샘플 확인
        print("\n🔍 데이터 샘플 (상위 10개):")
        cursor.execute("""
            SELECT * FROM NAVER_KEYWORDS_BACKUP_20250804_105943 
            WHERE ROWNUM <= 10
            ORDER BY KEYWORD_ID
        """)
        
        sample_data = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description]
        
        for i, row in enumerate(sample_data, 1):
            print(f"\n--- 레코드 {i} ---")
            for j, value in enumerate(row):
                print(f"   {column_names[j]}: {value}")
        
        # 5. 키워드 텍스트 통계
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT KEYWORD_TEXT) as unique_keywords,
                AVG(LENGTH(KEYWORD_TEXT)) as avg_length,
                MIN(LENGTH(KEYWORD_TEXT)) as min_length,
                MAX(LENGTH(KEYWORD_TEXT)) as max_length
            FROM NAVER_KEYWORDS_BACKUP_20250804_105943
            WHERE KEYWORD_TEXT IS NOT NULL
        """)
        
        keyword_stats = cursor.fetchone()
        print(f"\n📝 키워드 텍스트 통계:")
        print(f"   고유 키워드 수: {keyword_stats[0]:,}개")
        print(f"   평균 길이: {keyword_stats[1]:.1f}자")
        print(f"   최소 길이: {keyword_stats[2]}자")
        print(f"   최대 길이: {keyword_stats[3]}자")
        
        # 6. 입찰가 통계
        cursor.execute("""
            SELECT 
                COUNT(BID_AMOUNT) as bid_count,
                AVG(BID_AMOUNT) as avg_bid,
                MIN(BID_AMOUNT) as min_bid,
                MAX(BID_AMOUNT) as max_bid,
                STDDEV(BID_AMOUNT) as std_bid
            FROM NAVER_KEYWORDS_BACKUP_20250804_105943
            WHERE BID_AMOUNT IS NOT NULL AND BID_AMOUNT > 0
        """)
        
        bid_stats = cursor.fetchone()
        print(f"\n💰 입찰가 통계:")
        print(f"   입찰가 설정된 키워드: {bid_stats[0]:,}개")
        print(f"   평균 입찰가: {bid_stats[1]:,.0f}원")
        print(f"   최소 입찰가: {bid_stats[2]:,.0f}원")
        print(f"   최대 입찰가: {bid_stats[3]:,.0f}원")
        print(f"   입찰가 표준편차: {bid_stats[4]:,.0f}원")
        
        # 7. 키워드 텍스트 샘플
        cursor.execute("""
            SELECT KEYWORD_TEXT, BID_AMOUNT, MATCH_TYPE
            FROM NAVER_KEYWORDS_BACKUP_20250804_105943
            WHERE KEYWORD_TEXT IS NOT NULL AND BID_AMOUNT IS NOT NULL
            AND ROWNUM <= 20
            ORDER BY BID_AMOUNT DESC
        """)
        
        print(f"\n🔍 키워드 샘플 (입찰가 높은 순):")
        print(f"   {'키워드':<20} {'입찰가':<10} {'매치타입':<10}")
        print(f"   {'-'*20} {'-'*10} {'-'*10}")
        
        keyword_samples = cursor.fetchall()
        for keyword in keyword_samples:
            keyword_text = keyword[0][:20] if keyword[0] else 'N/A'
            bid_amount = f"{keyword[1]:,.0f}원" if keyword[1] else 'N/A'
            match_type = keyword[2] if keyword[2] else 'N/A'
            print(f"   {keyword_text:<20} {bid_amount:<10} {match_type:<10}")
        
        # 8. STATS 테이블과의 조인 가능성 확인
        cursor.execute("""
            SELECT COUNT(*) as join_count
            FROM NAVER_KEYWORDS_BACKUP_20250804_105943 k
            JOIN NAVER_STATS_BACKUP_20250804_105943 s ON k.KEYWORD_ID = s.ENTITY_ID
            WHERE s.STAT_TYPE = 'KEYWORD'
        """)
        
        join_count = cursor.fetchone()[0]
        print(f"\n🔗 STATS 테이블과 조인 가능한 레코드: {join_count:,}개")
        
        return True
        
    except Exception as e:
        print(f"❌ 데이터 확인 실패: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    check_keywords_backup_table()