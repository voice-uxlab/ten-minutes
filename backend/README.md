# Ten Minutes Backend

FastAPI 기반의 상담, 카드, 리포트, 공유 API입니다. OpenAI는 Realtime 음성 상담에만 사용하며 로그인 Provider는 카카오만 지원합니다.

## 로컬 실행

Python 3.9 이상과 `uv`가 필요합니다.

```bash
cd backend
cp .env.example .env
uv sync --locked
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000 --no-access-log
```

- Health check: `GET http://localhost:8000/health`
- OpenAPI UI: `http://localhost:8000/docs`
- 테스트: `uv run pytest`

## API 문서 사용법

서버 실행 후 `http://localhost:8000/docs`에서 API별 요청 파라미터, 응답 필드와 상태 코드
예시를 확인할 수 있습니다. 테스트하려면 API 항목을 펼치고 `Try it out`을 누른 뒤 값을
입력해 `Execute`를 실행합니다. 인증이 필요한 API는 먼저 같은 브라우저에서 카카오 또는
카카오 로그인을 완료해야 HttpOnly 세션 쿠키가 자동으로 전달됩니다.

- `400`: OAuth state나 목록 cursor처럼 요청 자체가 올바르지 않음
- `401`: 서비스 세션이 없거나 만료되어 로그인 필요
- `404`: 본인 소유 리소스가 없거나 공개 공유 토큰이 유효하지 않음
- `409`: 카드 공개 순서, 종료 상태, 리포트 중복처럼 현재 서버 상태와 요청이 충돌
- `422`: 요청 body, path, query 또는 header 값의 형식과 검증 규칙이 맞지 않음
- `500`: 예상하지 못한 백엔드 또는 DB 처리 오류. 응답의 `request_id`로 서버 로그 확인
- `502`~`504`: OpenAI, Typecast 등 외부 서비스 오류, 미설정 또는 timeout

오류 응답은 모두 다음 형식이며 내부 예외와 비밀값은 응답에 포함하지 않습니다.

```json
{
  "error": {
    "code": "INTERNAL_SERVER_ERROR",
    "message": "The server could not process the request.",
    "request_id": "req_..."
  }
}
```

`pyproject.toml`과 `uv.lock`이 의존성의 기준입니다. `requirements*.txt`는 Vercel과 `uv`를 사용할 수 없는 환경을 위한 호환 파일입니다.

로컬과 배포 환경 모두 PostgreSQL만 사용합니다. FastAPI는 `DATABASE_URL`, Alembic은
`MIGRATION_DATABASE_URL`을 사용합니다. migration URL을 생략하면 `DATABASE_URL`로
대체합니다. 스키마와 78장 카드 기준 데이터는 Alembic으로 관리하며 새 DB에는 서버를
실행하기 전에 `uv run alembic upgrade head`를 실행합니다. 앱 시작 시 테이블을 자동
생성하지 않습니다.

Supabase에서는 로컬 실행과 migration에 Session pooler(5432)를 사용할 수 있습니다.
Vercel에서는 FastAPI의 `DATABASE_URL`에 Transaction pooler(6543)를 사용하고 migration은
Session 또는 Direct 연결로 실행합니다. 런타임 연결 풀은 서버리스 인스턴스당 1개이며
transaction pooler 호환을 위해 psycopg prepared statement를 비활성화합니다.

Alembic 대신 Supabase SQL Editor에서 카드 테이블과 78장 기준 데이터만 먼저 생성하려면
`sql/supabase_tarot_cards.sql` 전체를 실행합니다. 이 SQL은 재실행 가능한 upsert이며 실행 후
총 78장, 메이저 22장, 마이너 56장을 확인하는 검증 쿼리도 포함합니다.

PostgreSQL 연결 확인은 별도 테스트 DB의 `TEST_DATABASE_URL`을 설정한 뒤 실행합니다.

```bash
uv run pytest -m postgresql
```

이 테스트는 migration 적용 여부와 78장 seed를 읽기 전용으로 확인합니다. URL이 없으면
건너뛰며 일반 테스트는 계속 인메모리 DB 대역을 사용합니다.

OAuth callback의 API origin은 `BACKEND_ORIGIN`, 로그인 후 이동·CORS·공유 링크의 웹
origin은 `PUBLIC_WEB_ORIGIN`으로 설정합니다. 카드 이미지는 프론트엔드 정적 자산으로
관리합니다. 백엔드는 공개된 카드의 `card_id`와 안정적인 `card_code`만 반환하며,
프론트엔드는 `card_code`를 이미지 파일과 매핑합니다. DB와 API에는 카드 이미지 경로나
URL을 저장하거나 반환하지 않습니다. 공유 미리보기의 `image_url`은 카드 이미지와 별도입니다.

로컬 HTTP 환경에서는 `SESSION_COOKIE_SECURE=false`, `SESSION_COOKIE_SAMESITE=lax`를
사용합니다. 프론트엔드와 백엔드가 서로 다른 HTTPS 도메인으로 배포되는 Vercel 환경에서는
브라우저가 인증 쿠키를 교차 사이트 API 요청에도 보내도록
`SESSION_COOKIE_SECURE=true`, `SESSION_COOKIE_SAMESITE=none`으로 설정해야 합니다.
프론트엔드 요청에도 `credentials: "include"`가 필요합니다.

OAuth Provider의 프로필 닉네임은 상담용 `nickname`과 구분합니다. 상담용 호칭은
`PATCH /api/v1/users/me`에서 사용자가 `CUSTOM`을 선택했을 때만 저장하며, Provider 이메일은
현재 수집하거나 저장하지 않습니다.

회원 탈퇴 API가 카카오 앱 연결을 해제할 수 있도록 기존 카카오 앱의 서비스 앱 어드민 키를
백엔드 환경변수 `KAKAO_ADMIN_KEY`에 설정합니다. 앱 오너는 카카오디벨로퍼스의 앱 관리 페이지
`앱 > 어드민 키`에서 확인할 수 있습니다. 서비스에서 시작하는 탈퇴는 [연결 해제 REST API](https://developers.kakao.com/docs/ko/kakaologin/rest-api#unlink)를 호출합니다.

음성 상담은 `OPENAI_API_KEY`, `TYPECAST_API_KEY`, `TYPECAST_VOICE_ID`를 백엔드에서 읽습니다. 모델은 `OPENAI_REALTIME_MODEL`과 `TYPECAST_MODEL`로 설정합니다.

음성 상담의 시스템 프롬프트는 OpenAI Realtime에 게시한 `voice-uxlab-lena`를 사용합니다. 로컬 백엔드와 Vercel 백엔드에 아래 값을 설정합니다. 프런트엔드의 `VITE_*` 설정에는 넣지 않습니다.

```env
OPENAI_REALTIME_PROMPT_ID=pmpt_6b05b9cb92ec819499e176f52029ce1e02bea492ff9326d0
OPENAI_REALTIME_PROMPT_VERSION=5
```

버전을 명시하지 않으면 세션을 만들지 않습니다. `OPENAI_API_KEY`는 위 프롬프트 버전에 접근 가능한 프로젝트의 키여야 합니다. 앱에서 모델, 텍스트 출력, 한국어 전사, server VAD·잡음 제거 및 함수 정의를 명시하므로 프롬프트의 중복 설정은 덮어씁니다. 들리는 음성은 기존 Typecast 설정을 사용합니다. 세션 시작 시 로컬 지시문을 보내지 않습니다. [기존 프롬프트](app/prompts/tarot_reader.md)는 보관용이며 자동 대체용이 아닙니다. 별도 리포트 응답의 지시문은 유지합니다.


### 작은 잡음에 의한 음성 중단 줄이기

Realtime 입력에 잡음 제거와 `server_vad`를 명시합니다. 프론트의 에코 제거·잡음 억제·자동 음량 조절은 유지합니다.

```env
OPENAI_VAD_THRESHOLD=0.7
OPENAI_INPUT_NOISE_REDUCTION=far_field
```

- `OPENAI_VAD_THRESHOLD`: 0~1. 높을수록 발화를 시작하는 데 더 큰 음성이 필요합니다. 기본값 0.7은 초기 조정값이며 실제 소음 환경에서 검증한 값이 아닙니다. 너무 높이면 작은 목소리와 짧은 번호 응답을 놓칠 수 있습니다.
- `OPENAI_INPUT_NOISE_REDUCTION`: 기본 `far_field`는 스피커폰처럼 마이크에서 떨어진 사용을 가정합니다. 입 가까이 사용하는 헤드셋은 `near_field`로 조정할 수 있습니다.
- 문장 의미로 발화 종료를 판단하던 `semantic_vad`에서 음량 기반 `server_vad`로 변경합니다. 발화 종료는 600ms 침묵으로 판단하고, 시작 전 300ms 오디오를 포함합니다. 긴 생각 멈춤을 문맥으로 기다리는 동작은 달라질 수 있습니다.
- 사용자 끼어들기는 유지합니다. `speech_started`가 감지되면 기존 프론트 코드가 Typecast 재생과 응답을 취소합니다. 이 변경은 잘못된 감지 빈도를 줄이기 위한 설정이며, 모든 잡음이나 주변 사람의 말을 구별한다고 보장하지 않습니다.
- 백엔드 재시작·배포 후 새로 연결한 통화에 적용됩니다. 검증은 조용한 발화, 짧은 카드 번호, 키보드·팬 소음, 스피커 재생 중 실제 끼어들기를 각각 확인합니다.

공식 문서: [VAD](https://developers.openai.com/api/docs/guides/realtime-vad), [입력 잡음 제거](https://developers.openai.com/api/reference/resources/realtime/subresources/calls/methods/create).


## 구현된 API 범위

- 카카오 OAuth, HttpOnly 서비스 세션, 로그아웃, 사용자 설정, 회원 탈퇴
- 상담 생성/목록/조회/종료
- 78장 서버 덱, 4개 스프레드, 중복 없는 3장 확정, 카드 순차 공개
- FastAPI가 생성·종료하는 OpenAI Realtime WebRTC 연결과 상담 도구, Typecast 1.3배 WAV 스트리밍 프록시
- 같은 상담으로 재연결
- 상담 이벤트, 공개된 카드 기준으로 조기 종료 리포트 저장/조회
- 상담 요약과 공개 카드의 해석 메모 저장, 예약 작업을 통한 리포트 생성
- 후킹 문구 기반 공유 링크 생성과 공유 미리보기 조회

공개 공유 API는 질문, 카드, 카드별 해석, 상황 요약, “언니”의 한마디를 반환하지 않습니다. 개인 리포트 전문은 인증된 상담 소유자만 조회할 수 있습니다.


### 음성 종료

사용자가 종료 버튼을 누르면 FastAPI가 상담 종료를 기록한 뒤 OpenAI Realtime 연결을 정리합니다.
리포트 메모가 있는 경우 브라우저는 종료 기록을 받은 뒤 통화 종료와 리포트 생성 요청을 각각 보냅니다.
실패 시 같은 종료 요청을 다시 보낼 수 있습니다. 배포 환경에서는 [Supabase 예약 작업](../docs/deployment.md#음성-상담-배포)이
브라우저의 연결 유지 신호가 끊긴 통화를 정리합니다.

### 리포트 생성

상담 중 확정 질문을 바탕으로 요약과 공개 카드별 짧은 해석 메모를 저장합니다. 종료를
기록하면 메모가 리포트 생성 대상으로 바뀝니다. 탭을 닫아 종료 요청이 오지 않은 경우
예약 작업은 상담의 10분 기한이 지난 뒤 마지막 저장 내용으로 처리합니다.
`OPENAI_REPORT_MODEL`의 기본값은 `gpt-4.1-mini`입니다. 모델 요청을 재시도해도
실패하면 저장된 메모로 기본 리포트를 작성합니다. 초안은 리포트 저장 시 삭제되며
완료되지 않은 작업은 상담 기한 24시간 후부터 예약 정리 대상입니다.

기본 한도는 계정당 동시 통화 1개, 상담당 연결 시도 8회, 계정당 UTC 기준 하루 연결 시도 40회, 상담당 TTS 12,000자, 계정당 하루 TTS 60,000자, 상담당 동시 TTS 요청 4개다. 환경변수 `VOICE_CONNECTIONS_PER_CONSULTATION`, `VOICE_CONNECTIONS_PER_ACCOUNT_DAY`, `TTS_CHARACTERS_PER_CONSULTATION`, `TTS_CHARACTERS_PER_ACCOUNT_DAY`, `TTS_PARALLEL_REQUESTS`로 조정할 수 있다.

## 임시 개발용 Realtime 음성 출력

Typecast 동시 호출 제한을 피해서 개발하려면 백엔드에
`APP_ENV=local`(또는 `development`), `DEV_REALTIME_AUDIO_ENABLED=true`를 설정합니다.
`npm run dev`로 연 프론트엔드의 오른쪽 아래 **DEV 플로팅 버튼**을 누르면
설정창에서 OpenAI Realtime 토글을 켜거나 끌 수 있습니다(끄면 Typecast).
로그인·홈·상담 화면에서 접근할 수 있으며, 진행 중인 통화는 변경하지 않습니다.
선택은 다음 상담 연결부터 적용하며
브라우저 메모리에만 보관됩니다. 새로고침하면 기본값 Typecast로 돌아갑니다.

`POST /api/v1/consultations/{id}/realtime-connection`의 선택 필드
`voice_output`은 `typecast`(기본값) 또는 `realtime`입니다. Realtime 모드에서는
OpenAI의 `marin` 음성을 WebRTC로 직접 재생하고 음성 전사로 자막·상담 메모를 만듭니다.
Typecast 키는 필요하지 않지만 OpenAI 키, 게시된 프롬프트 설정, DB와 로그인은 필요합니다.
OpenAI 사용 한도와 오디오 비용은 계속 적용됩니다.

배포 빌드에는 버튼이 표시되지 않습니다. 서버도 플래그가 꺼져 있거나 `APP_ENV`가
`local`/`development`가 아니면 Realtime 음성 선택을 403으로 거부합니다.
일반 Typecast 모드와 리포트의 텍스트 응답 방식은 유지합니다.
