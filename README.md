# 네이버 검색광고 성과 분석 대시보드

네이버 검색광고 API에서 수집한 캠페인 데이터를 Oracle DB에 저장하고, Flask 웹 대시보드로 시각화하는 분석 도구입니다.

## 주요 기능

- **캠페인 성과 요약** — 전체 노출수, 클릭수, 비용, CTR, CPC 지표 한눈에 확인
- **일별 트렌드** — 기간별 성과 추이 차트 (Chart.js)
- **캠페인 / 광고그룹 / 키워드별** 성과 TOP 랭킹
- **입찰 효율 분석** — CPC/입찰가 비율로 효율 구간 분류 (효율/보통/비효율)
- **실시간 DB 조회** — Oracle 커넥션 풀 기반 빠른 응답

## 기술 스택

| 구분 | 사용 기술 |
|------|----------|
| 백엔드 | Python 3.x, Flask 2.3.3 |
| 데이터베이스 | Oracle DB (oracledb 2.0.0) |
| 프론트엔드 | Bootstrap 5, Chart.js 3.9, Plotly.js, DataTables |
| 기타 | python-dotenv, flask-cors, gunicorn |

## 프로젝트 구조

```
├── src/
│   └── real_dashboard.py        # Flask 앱 및 API 엔드포인트
├── config/
│   ├── settings.py              # 환경별 설정 (Dev/Prod/Test)
│   └── database.py              # Oracle 커넥션 풀 (싱글톤)
├── templates/
│   └── real_dashboard.html      # 대시보드 UI
├── test_db_connection.py        # DB 연결 테스트
├── check_table_structure.py     # 테이블 구조 확인
├── requirements.txt
└── .env.example                 # 환경 변수 예시
```

## 설치 및 실행

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env.example`을 복사해 `.env`를 만들고 값을 채웁니다.

```bash
cp .env.example .env
```

```env
# Oracle DB 연결 정보
DB_HOST=your_oracle_host
DB_PORT=1521
DB_SERVICE_NAME=orcl
DB_USER=your_db_user
DB_PASSWORD=your_db_password

# 테이블명
STATS_TABLE_NAME=NAVER_STATS_BACKUP_YYYYMMDD_HHMMSS
KEYWORDS_TABLE_NAME=NAVER_KEYWORDS_BACKUP_YYYYMMDD_HHMMSS

# 서버 설정
FLASK_ENV=development
PORT=5001
```

### 3. 실행

```bash
python src/real_dashboard.py
```

브라우저에서 `http://localhost:5001` 접속

프로덕션 환경:

```bash
gunicorn -w 4 src.real_dashboard:app
```

## API 엔드포인트

| 엔드포인트 | 설명 | 파라미터 |
|-----------|------|---------|
| `GET /` | 대시보드 메인 페이지 | - |
| `GET /api/summary` | 전체 성과 요약 | - |
| `GET /api/performance/daily` | 일별 성과 추이 | `limit=30` |
| `GET /api/campaigns` | 캠페인별 성과 TOP | `limit=10` |
| `GET /api/keywords` | 키워드별 성과 TOP | `limit=20` |
| `GET /api/adgroups` | 광고그룹별 성과 TOP | `limit=15` |
| `GET /api/health` | 서버 및 DB 상태 확인 | - |

## 진단 도구

```bash
# DB 연결 테스트
python test_db_connection.py

# 테이블 컬럼 구조 확인
python check_table_structure.py

# 키워드 데이터 현황 확인
python src/check_keywords_data.py

# 통계 데이터 현황 확인
python src/check_stats_data.py
```

## 데이터 흐름

```
네이버 검색광고 API
        ↓
  Oracle DB (NAVER_*)
        ↓
  Flask REST API
        ↓
  웹 대시보드 (Chart.js)
```

## 입찰 효율 기준

| 구간 | 기준 | 의미 |
|------|------|------|
| 효율 (green) | CPC/입찰가 < 50% | 낮은 비용으로 클릭 획득 |
| 보통 (yellow) | 50% ~ 80% | 평균 수준 |
| 비효율 (red) | CPC/입찰가 > 80% | 입찰가 조정 필요 |

## 주의사항

- `.env` 파일에 DB 접속 정보를 저장하며, 절대 git에 커밋하지 마세요.
- Oracle Instant Client가 필요할 수 있습니다. [설치 가이드](https://python-oracledb.readthedocs.io/en/latest/user_guide/installation.html)
