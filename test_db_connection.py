#!/usr/bin/env python3
"""
데이터베이스 연결 테스트 스크립트
"""
import os
import sys
import oracledb
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

def test_direct_connection():
    """직접 DB 연결 테스트"""
    print("=" * 50)
    print("DB 연결 테스트 시작")
    print("=" * 50)
    
    # 환경 변수 확인
    db_host = os.getenv('DB_HOST')
    db_port = os.getenv('DB_PORT', '1521')
    db_service = os.getenv('DB_SERVICE_NAME')
    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')
    
    print(f"Host: {db_host}")
    print(f"Port: {db_port}")
    print(f"Service: {db_service}")
    print(f"User: {db_user}")
    print(f"Password: {'*' * len(db_password) if db_password else 'None'}")
    
    if not all([db_host, db_port, db_service, db_user, db_password]):
        print("❌ 환경 변수가 설정되지 않았습니다.")
        return False
    
    try:
        print("\n연결 시도 중...")
        
        # 타임아웃을 짧게 설정
        dsn = f"{db_host}:{db_port}/{db_service}"
        connection = oracledb.connect(
            user=db_user,
            password=db_password,
            dsn=dsn,
            tcp_connect_timeout=10  # 10초 타임아웃
        )
        
        print("✅ DB 연결 성공!")
        
        # 간단한 쿼리 실행
        cursor = connection.cursor()
        cursor.execute("SELECT 1 FROM dual")
        result = cursor.fetchone()
        print(f"테스트 쿼리 결과: {result}")
        
        # 테이블 확인
        cursor.execute("""
            SELECT COUNT(*) 
            FROM user_tables 
            WHERE table_name LIKE 'NAVER%'
        """)
        table_count = cursor.fetchone()[0]
        print(f"NAVER 관련 테이블 수: {table_count}")
        
        cursor.close()
        connection.close()
        return True
        
    except oracledb.DatabaseError as e:
        error, = e.args
        print(f"\n❌ DB 연결 실패: {error.message}")
        return False
    except Exception as e:
        print(f"\n❌ 예상치 못한 오류: {e}")
        return False

def test_network_connectivity():
    """네트워크 연결 테스트"""
    import socket
    
    db_host = os.getenv('DB_HOST')
    db_port = int(os.getenv('DB_PORT', '1521'))
    
    print(f"\n네트워크 연결 테스트: {db_host}:{db_port}")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    
    try:
        result = sock.connect_ex((db_host, db_port))
        sock.close()
        
        if result == 0:
            print(f"✅ 포트 {db_port}이(가) 열려있습니다.")
            return True
        else:
            print(f"❌ 포트 {db_port}에 연결할 수 없습니다.")
            return False
    except Exception as e:
        print(f"❌ 네트워크 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    # 네트워크 연결 테스트
    network_ok = test_network_connectivity()
    
    if network_ok:
        # DB 연결 테스트
        db_ok = test_direct_connection()
        
        if db_ok:
            print("\n" + "=" * 50)
            print("✅ 모든 테스트 통과!")
            print("실제 데이터를 사용할 수 있습니다.")
            print("=" * 50)
        else:
            print("\n" + "=" * 50)
            print("⚠️ DB 연결 실패")
            print("VPN 연결을 확인하거나 DB 접근 권한을 확인하세요.")
            print("=" * 50)
    else:
        print("\n" + "=" * 50)
        print("⚠️ 네트워크 연결 실패")
        print("VPN 연결이 필요할 수 있습니다.")
        print("=" * 50)