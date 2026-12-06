# 경기대 점심 뭐먹지 🍚

경기대학교 수원캠퍼스 점심 추천·동행 웹 서비스입니다.
예산·위치·못 먹는 재료만 정하면 교내 학식, 정문·후문 식당, 배달(3km) 메뉴를 한 번에 추천하고,
캠퍼스 지도와 혼잡도를 보고 고른 뒤 카카오톡으로 같이 먹을 사람을 모아 식사비 정산까지 할 수 있습니다.

- **바로 써보기:** https://kgu-lunch.streamlit.app/ (오래 안 쓰면 잠들어 있어서 처음 열 때 "Yes, get this app back up!"을 누르고 30초~1분 기다리면 됩니다)
- 심화프로그래밍 팀 프로젝트 · 교수님밥사조 (노혜린 · 이동근 · 이성찬 · 김주하)

## 주요 기능

| 화면 | 기능 |
|---|---|
| 홈 | 예산·위치·기피 재료 조건 추천, 오늘의 학식(감성코어·기숙사), 인기 식당, 메뉴 검색 |
| 지도 | 캠퍼스 모양 지도 위 식당 핀, 혼잡도, 키오스크식 메뉴판·장바구니 |
| 고르기 | 근처(만다라트) / 배달(3km) 고르기, 최근 3일 간 식당 빼기, 미니게임 7종(돌림판·룰렛·핀볼·뽑기·해적룰렛·악어이빨·사다리타기)으로 식당과 그 식당 메뉴까지 고르기 |
| 같이 먹기 | 카카오 로그인, 모집·초대 링크·참여 승인, 메뉴별/N빵 정산, 송금 정보 보호 |

## 내 컴퓨터에서 실행하기

### 1. 준비
- Python **3.12** (3.11 이상 권장)
- 인터넷 연결 (지도 그림·글꼴·카카오 기능을 인터넷에서 불러옴)

### 2. 설치
```bash
git clone https://github.com/EehdrmsS/kgu-lunch.git
cd kgu-lunch
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```
> 아나콘다 기본 환경에서는 numpy·pandas 버전 충돌로 화면이 안 뜰 수 있어, 위처럼 **가상환경(.venv)** 사용을 권장합니다.

### 3. 실행
```bash
streamlit run app.py
```
브라우저에서 http://localhost:8501 이 열립니다. 같은 와이파이의 휴대폰에서 보려면 `streamlit run app.py --server.address 0.0.0.0` 로 실행하고 터미널에 나오는 Network URL로 접속합니다.

**설정 없이도 실행됩니다.** 추천·지도·고르기·같이 먹기(비회원)는 그대로 동작하고, 데이터는 `state.json`(로컬 파일)에 저장됩니다.
카카오 로그인·카카오톡 공유·DB 저장을 쓰려면 아래 설정이 필요합니다.

### 4. (선택) 설정
환경변수로 넣거나, `.streamlit/secrets.toml`(배포 서버에서는 Streamlit Cloud의 Secrets)에 넣습니다. **키 값은 절대 저장소에 올리지 마세요** (`.gitignore`에 등록됨).

| 이름 | 용도 | 없을 때 |
|---|---|---|
| `KAKAO_REST_KEY` (또는 `.kakao_key` 파일) | 카카오 로그인, 주변·배달 식당 수집 | 로그인 버튼 대신 "설정이 없어요" 안내, 주변 식당 수집 건너뜀 |
| `KAKAO_CLIENT_SECRET` (또는 `.kakao_secret` 파일) | 카카오 로그인 보안 | 카카오 앱 설정에 따라 로그인 실패 가능 |
| `KAKAO_JS_KEY` | 카카오톡 공유 버튼 | 코드에 든 공개용 키 사용 (등록된 배포 도메인에서만 동작) |
| `SUPABASE_URL`, `SUPABASE_KEY` | 클라우드 DB 저장 | 로컬 `state.json`에 저장 |
| `APP_URL` | 초대 링크 주소 | 접속한 주소로 자동 |
| `APP_SECRET` | 로그인 서명 키 | 처음 실행 때 자동 생성해 저장 |
| `ACCOUNT_KEY` | 송금 계좌 암호화 키 | `SUPABASE_KEY` 또는 로그인 서명 키에서 만들어 사용 |
| `ADMIN_IDS` | 운영자(모집 삭제 권한) 카카오 회원번호 | 운영자 없음 |
| `LUNCH_STATE` | 저장 파일 경로 바꾸기 (테스트용) | `state.json` |

카카오 키는 [카카오 디벨로퍼스](https://developers.kakao.com)에서 앱을 만들고 **카카오맵 사용 설정을 켠 뒤** REST API 키를 받습니다(무료).

## 테스트
```bash
python test_app.py     # 추천·혼잡도·재료 거르기·모집·정산 등 로직
python test_store.py   # 저장소 (JSON / Supabase)
python test_ui.py      # Streamlit 화면 테스트
```
GitHub에 push할 때마다 GitHub Actions(`.github/workflows/test.yml`)가 같은 테스트를 자동으로 실행합니다.

## 데이터 갱신
```bash
python crawl.py
```
- 경기대 홈페이지 교내 식당 정보, 감성코어 주간 식단(PDF), 기숙사 금주의 식단, 카카오 로컬 API(정문·후문 주변, 배달 3km)를 모아 `data.json`을 갱신합니다.
- 배포 저장소에서는 GitHub Actions(`.github/workflows/crawl.yml`)가 **평일 오전 7:30**에 자동 실행하고 커밋합니다.
- 웹에서 따로 조사한 메뉴·가격은 `prices.json`에 있어 크롤링해도 지워지지 않습니다.

## 파일 구조
| 파일 | 설명 |
|---|---|
| `app.py` | Streamlit 앱 (화면, 추천·혼잡도·지도·모집·정산·로그인) |
| `crawl.py` | 데이터 수집 |
| `store.py` | 저장소 (Supabase 또는 로컬 JSON) |
| `data.json` / `prices.json` / `campus_geo.json` | 식당·메뉴 데이터 / 조사한 가격 / 캠퍼스 지도 모양 |
| `cookie_bridge/` | 로그인 유지 쿠키 컴포넌트 |
| `minigame/` | 고르기 미니게임 컴포넌트 (고른 식당을 앱으로 돌려줌) |
| `supabase/functions/kakao-unlink/` | 카카오 연결 해제 시 회원 정보 삭제 웹훅 |
| `test_*.py`, `fixtures/` | 테스트와 테스트용 실제 PDF·HTML |

## 자주 생기는 문제
- **화면이 하얗게 나오거나 numpy 오류** → 가상환경을 만들어 `pip install -r requirements.txt`로 다시 설치.
- **디자인이 깨져 보임** → `requirements.txt`의 `streamlit==1.67.0` 버전을 그대로 설치 (다른 버전은 화면 구조가 달라 CSS가 맞지 않음).
- **지도가 안 보임** → 인터넷 연결 확인 (OpenStreetMap·Leaflet을 인터넷에서 불러옴).
- **"카카오 로그인 설정이 아직 없어요" 안내가 나옴** → `KAKAO_REST_KEY` 설정 필요.

## 데이터 출처
경기대학교 수원캠퍼스 식당 안내·감성코어 주간 식단, 경기드림타워 금주의 식단, 카카오 로컬 API, © OpenStreetMap contributors,
경기대 밥먹자(kgumeal.com) 교내 매장 메뉴, 다이닝코드 등 웹 조사(가격은 바뀌었을 수 있음).
