#!/usr/bin/env python3
"""
NAVER_STATS_BACKUP 테이블 데이터 구조 및 내용 확인
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.database import DatabaseConfig

def check_stats_backup_table():
    """백업 테이블 구조 및 데이터 확인"""
    
    db_config = DatabaseConfig()
    connection = db_config.get_connection()
    cursor = connection.cursor()
    
    try:
        print("=" * 80)
        print("📊 NAVER_STATS_BACKUP_20250804_105943 테이블 분석")
        print("=" * 80)
        
        # 1. 테이블 존재 확인
        cursor.execute("""
            SELECT COUNT(*) FROM user_tables 
            WHERE table_name = 'NAVER_STATS_BACKUP_20250804_105943'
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
            WHERE table_name = 'NAVER_STATS_BACKUP_20250804_105943'
            ORDER BY column_id
        """)
        
        columns = cursor.fetchall()
        for col in columns:
            nullable = "NULL" if col[3] == 'Y' else "NOT NULL"
            print(f"   {col[0]:<20} {col[1]:<15} {col[2]:<10} {nullable}")
        
        # 3. 총 레코드 수
        cursor.execute("SELECT COUNT(*) FROM NAVER_STATS_BACKUP_20250804_105943")
        total_records = cursor.fetchone()[0]
        print(f"\n📊 총 레코드 수: {total_records:,}개")
        
        # 4. 데이터 샘플 확인
        print("\n🔍 데이터 샘플 (상위 5개):")
        cursor.execute("""
            SELECT * FROM NAVER_STATS_BACKUP_20250804_105943 
            WHERE ROWNUM <= 5
            ORDER BY stat_date DESC
        """)
        
        sample_data = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description]
        
        for i, row in enumerate(sample_data, 1):
            print(f"\n--- 레코드 {i} ---")
            for j, value in enumerate(row):
                print(f"   {column_names[j]}: {value}")
        
        # 5. 날짜 범위 확인
        cursor.execute("""
            SELECT 
                MIN(stat_date) as min_date,
                MAX(stat_date) as max_date,
                COUNT(DISTINCT stat_date) as unique_dates
            FROM NAVER_STATS_BACKUP_20250804_105943
        """)
        
        date_info = cursor.fetchone()
        print(f"\n📅 날짜 범위:")
        print(f"   시작일: {date_info[0]}")
        print(f"   종료일: {date_info[1]}")  
        print(f"   총 일수: {date_info[2]}일")
        
        # 6. 통계 유형별 분포
        cursor.execute("""
            SELECT 
                stat_type,
                COUNT(*) as count,
                COUNT(DISTINCT entity_id) as unique_entities
            FROM NAVER_STATS_BACKUP_20250804_105943
            GROUP BY stat_type
            ORDER BY count DESC
        """)
        
        print(f"\n📈 통계 유형별 분포:")
        stat_types = cursor.fetchall()
        for stat_type in stat_types:
            print(f"   {stat_type[0]:<15}: {stat_type[1]:>6,}개 레코드, {stat_type[2]:>4}개 엔티티")
        
        # 7. 주요 성과 지표 통계
        cursor.execute("""
            SELECT 
                SUM(impressions) as total_impressions,
                SUM(clicks) as total_clicks,
                SUM(cost) as total_cost,
                AVG(ctr) as avg_ctr,
                AVG(cpc) as avg_cpc,
                SUM(conversions) as total_conversions,
                AVG(conversion_rate) as avg_conversion_rate
            FROM NAVER_STATS_BACKUP_20250804_105943
        """)
        
        performance = cursor.fetchone()
        print(f"\n💰 전체 성과 요약:")
        print(f"   총 노출수: {performance[0]:,}")
        print(f"   총 클릭수: {performance[1]:,}")
        print(f"   총 비용: {performance[2]:,.0f}원")
        print(f"   평균 CTR: {performance[3]:.2f}%")
        print(f"   평균 CPC: {performance[4]:,.0f}원")
        print(f"   총 전환수: {performance[5]:,}")
        print(f"   평균 전환율: {performance[6]:.2f}%")
        
        # 8. 일별 성과 트렌드 (최근 10일)
        cursor.execute("""
            SELECT 
                stat_date,
                SUM(impressions) as daily_impressions,
                SUM(clicks) as daily_clicks,
                SUM(cost) as daily_cost
            FROM NAVER_STATS_BACKUP_20250804_105943
            WHERE stat_date >= (SELECT MAX(stat_date) - 9 FROM NAVER_STATS_BACKUP_20250804_105943)
            GROUP BY stat_date
            ORDER BY stat_date DESC
        """)
        
        print(f"\n📊 최근 일별 성과:")
        daily_stats = cursor.fetchall()
        print(f"   {'날짜':<12} {'노출수':<10} {'클릭수':<8} {'비용':<12}")
        print(f"   {'-'*12} {'-'*10} {'-'*8} {'-'*12}")
        
        for day in daily_stats:
            print(f"   {day[0]} {day[1]:>9,} {day[2]:>7,} {day[3]:>11,.0f}")
        
        return True
        
    except Exception as e:
        print(f"❌ 데이터 확인 실패: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    check_stats_backup_table()