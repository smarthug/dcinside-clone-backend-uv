
# DCInside Clone — Backend (Django + DRF + PostgreSQL) — UV Edition

오케이—VSCode(Windows, PowerShell)에서 **uv + 로컬 실행** 바로 되게 “명령어 + 무슨 일 하는지”를 깔끔히 정리했어.
(DB는 **Docker의 Postgres**로 띄우고, **Django 앱은 로컬에서 uv**로 실행하는 흐름이 안정적입니다.)

---

# 0) 프로젝트 폴더 준비

```powershell
# 다운받은 zip 풀기 -> 폴더로 이동
cd "C:\path\to\dcinside-clone-backend-uv"
```

* 압축을 푼 프로젝트 루트로 이동합니다.

---

# 1) uv & 가상환경

```powershell
# uv 설치 (없다면)
python -m pip install --upgrade uv

# 가상환경 생성 (.venv 폴더)
uv venv

# 가상환경 활성화 (PowerShell)
. .\.venv\Scripts\Activate.ps1
```

* `uv venv`는 `.venv`를 만들고
* `Activate.ps1`는 가상환경을 현재 터미널 세션에 적용합니다.
* **실행 정책 오류**가 뜬다면:

  ```powershell
  Set-ExecutionPolicy -Scope Process RemoteSigned
  ```

---

# 2) 의존성 설치

```powershell
# pyproject.toml 기반으로 의존성 설치
uv sync
# (동일효과) uv pip install -e .
```

* Django, DRF, psycopg, simplejwt 등 전체 패키지를 설치합니다.

---

# 3) Postgres(DB) 띄우기 — Docker

### A안: compose로 DB만 켜서 사용 (추천)

```powershell
# Docker Desktop 실행되어 있어야 함
docker compose up -d db
```

* `postgres:16-alpine` 컨테이너가 5432 포트를 엽니다.
* 컨테이너 이름은 compose 내부적으로 `dcinside-clone-backend-uv-db-1` 비슷하게 생성됩니다.

### B안: 단독 docker run (compose 안쓰고)

```powershell
docker run -d --name dcclone-db `
  -e POSTGRES_DB=dcclone `
  -e POSTGRES_USER=postgres `
  -e POSTGRES_PASSWORD=postgres `
  -p 5432:5432 postgres:16-alpine
```

* 이름을 `dcclone-db`로 지정해 독립 실행합니다.

---

# 4) 환경변수 파일(.env) 만들기

```powershell
copy .env.example .env
notepad .env
```

* 열리는 메모장에서 **DATABASE_URL**을 아래처럼 확인/수정:

  * Docker DB 쓰는 로컬 실행이면 보통:

    ```
    DATABASE_URL=postgres://postgres:postgres@localhost:5432/dcclone
    ```
  * 프런트 개발 환경을 쓸 거면 CORS도 필요에 따라 수정:

    ```
    CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
    ```
* `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`도 필요 시 조정.

---

# 5) Django 초기화(마이그레이션)

우리 프로젝트는 **커스텀 User + 게시판 모델들**이 있으니, **makemigrations**부터 실행해야 합니다.

```powershell
# 장고 체크(선택)
uv run python -m django --version

# 마이그레이션 파일 생성
uv run python manage.py makemigrations users core

# DB 반영
uv run python manage.py migrate

# 관리자 계정 생성
uv run python manage.py createsuperuser
```

* `makemigrations`는 모델 변경점을 마이그레이션 파일로 생성
* `migrate`는 해당 파일을 DB에 반영
* `createsuperuser`는 /admin 로그인용 관리자 생성

---

# 6) 서버 실행

```powershell
uv run python manage.py runserver
```

* 브라우저에서:

  * API root: [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)
  * Admin: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## (옵션) 전체 Docker로 실행하고 싶다면

```powershell
docker compose up --build -d
# 최초 1회
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

* 이 모드는 **웹(장고)도 컨테이너**로 돌고, 포트 8000을 엽니다.

---

## 자주 막히는 포인트 & 해결법

1. **DB 연결 실패 (OperationalError: connection refused)**

* 원인: Postgres 컨테이너가 아직 안 올라왔거나 포트 충돌.
* 확인:

  ```powershell
  docker ps
  docker logs <컨테이너이름>
  Test-NetConnection localhost -Port 5432
  ```
* 조치: 컨테이너 재시작 또는 포트 사용 중인 프로세스 종료.

2. **`psycopg` 관련 오류**

* 대부분 `uv sync`가 제대로 안 되었거나 venv 미적용.
* 조치: 가상환경 다시 활성화 → `uv sync`.

3. **가상환경 활성화 정책 오류**

* PowerShell 실행 정책 이슈:

  ```powershell
  Set-ExecutionPolicy -Scope Process RemoteSigned
  . .\.venv\Scripts\Activate.ps1
  ```

4. **마이그레이션 안 함으로 인한 테이블 없음**

* 증상: 쿼리 시 테이블 관련 에러.
* 조치:

  ```powershell
  uv run python manage.py makemigrations users core
  uv run python manage.py migrate
  ```

5. **포트 8000 이미 사용 중**

* 조치: 다른 터미널/앱 종료 또는 포트 바꾸기:

  ```powershell
  uv run python manage.py runserver 0.0.0.0:8001
  ```

6. **JWT 요청 시 401**

* 인증 토큰 필요. 로그인:

  * `POST /api/auth/jwt/create/` `{ "username": "관리자ID", "password": "암호" }`
* 응답 `access` 토큰을 Authorization 헤더로 사용:

  ```
  Authorization: Bearer <access>
  ```

---

필요하면 **WSL(우분투)**에서 똑같이 돌리는 스크립트도 바로 만들어줄게.
지금 어디에서 막혔는지 에러 메시지 붙여주면, 거기서 이어서 뚫어줄게!


API: http://127.0.0.1:8000/api/  
Admin: http://127.0.0.1:8000/admin/
