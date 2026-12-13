# 텐미닛 타로

**다정한 쎈언니, AI 레나의 10분 전화 타로**

> “크리스마스 전에 애인이 생길까?”

<p align="center">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/images/ten-minutes-tarot/readme-hero-mobile.webp">
    <img src="docs/images/ten-minutes-tarot/readme-hero.webp" width="760" alt="밝은 분홍 배경에 놓인 텐미닛 타로 메인 화면">
  </picture>
</p>

AI 타로 리더 레나에게 언제든 전화해 고민을 이야기해 보세요.\
레나가 타로 카드 세 장을 한 장씩 해석하고, 고민에 맞는 조언을 들려줍니다.

<br>

### Demo<br><img src="docs/images/ten-minutes-tarot/section-rule.webp" width="896" height="12" alt="">

<table>
  <tr>
    <td align="center" valign="top"><a href="docs/images/ten-minutes-tarot/lena-intro.webp"><img src="docs/images/ten-minutes-tarot/lena-intro.webp" width="220" alt="레나가 ‘공주야, 안녕!’이라고 인사하는 상담 시작 화면"></a><br><strong>상담 시작</strong></td>
    <td align="center" valign="top"><a href="docs/images/ten-minutes-tarot/concern-intake.webp"><img src="docs/images/ten-minutes-tarot/concern-intake.webp" width="220" alt="레나가 ‘공주야, 무슨 일 있었어?’라고 묻고 상담 질문 예시를 보여주는 화면"></a><br><strong>고민 말하기</strong></td>
    <td align="center" valign="top"><a href="docs/images/ten-minutes-tarot/spoken-card-selection.webp"><img src="docs/images/ten-minutes-tarot/spoken-card-selection.webp" width="220" alt="레나가 음성으로 고른 34번, 51번, 6번이 맞는지 확인하는 화면"></a><br><strong>음성으로 카드 선택</strong></td>
  </tr>
  <tr>
    <td align="center" valign="top"><a href="docs/images/ten-minutes-tarot/first-card-reading.webp"><img src="docs/images/ten-minutes-tarot/first-card-reading.webp" width="220" alt="레나가 현재 상태에 해당하는 첫 번째 카드 달을 공개한 화면"></a><br><strong>카드 해석</strong></td>
    <td align="center" valign="top"><a href="docs/images/ten-minutes-tarot/combined-reading.webp"><img src="docs/images/ten-minutes-tarot/combined-reading.webp" width="220" alt="달, 펜타클 3, 소드 9를 함께 해석하는 화면"></a><br><strong>종합 해설</strong></td>
    <td align="center" valign="top"><a href="docs/images/ten-minutes-tarot/report-cards.webp"><img src="docs/images/ten-minutes-tarot/report-cards.webp" width="220" alt="선택한 세 카드와 상담 요약, 달 카드의 해석이 담긴 리포트"></a><br><strong>상담 리포트</strong></td>
  </tr>
</table>

1. **고민 말하기** · 레나에게 전화해 고민을 이야기하는 최대 10분 상담
2. **번호로 카드 뽑기** · 타로 카드 1~78번 중 서로 다른 번호 세 개를 말해 카드 선택
3. **한 장씩 리딩** · AI 타로 리더 레나가 카드를 해석하고, 사용자가 궁금한 점을 물으면 그 자리에서 답변
4. **리포트 확인** · 뽑은 카드, 상담 요약, 카드별 조언을 통화 후 다시 확인

<br>

### Persona & Voice<br><img src="docs/images/ten-minutes-tarot/section-rule.webp" width="896" height="12" alt="">

<a href="docs/images/ten-minutes-tarot/lena-persona.webp"><img src="docs/images/ten-minutes-tarot/lena-persona.webp" width="760" alt="연분홍과 메탈릭 실버 배경의 텐미닛 타로 리더 레나"></a>

#### Persona

레나는 다정하고 솔직한 ‘친한 쎈언니’입니다. 자연스러운 한국어 반말로 대화하며 사용자를 ‘공주’라고 부릅니다.

#### Voice

OpenAI·ElevenLabs·Typecast를 비교해 레나의 페르소나에 맞는 Typecast 한국어 음성 채택

#### Pace & Length

기본 합성 속도 1.3배. 카드당 핵심 해석과 근거를 1~2문장으로 전달

<br>

### Architecture<br><img src="docs/images/ten-minutes-tarot/section-rule.webp" width="896" height="12" alt="">

<a href="docs/images/ten-minutes-tarot/voice-architecture.webp"><img src="docs/images/ten-minutes-tarot/voice-architecture.webp" width="640" alt="프론트엔드 React·TypeScript, 백엔드 FastAPI, 외부 서비스의 흐름도. WebRTC 음성 입력과 Realtime 응답, FastAPI의 Typecast 스트림 중계, 발화 시 재생 취소, 카드 검증, 통화 종료 후 리포트 생성 및 Supabase PostgreSQL 저장"></a>

#### Frontend

React·TypeScript 통화·카드 화면, WebRTC 음성 연결, 사용자 발화 감지 시 재생 취소

#### Backend

FastAPI 상담 상태 관리·카드 선택 및 공개 순서 검증·Typecast 스트림 중계, Supabase PostgreSQL 상담·리포트 저장

#### Voice Services

OpenAI Realtime 음성 이해·텍스트 응답 생성, Typecast 문장 단위 음성 합성

[개발·실행 안내](docs/development.md)

<br>

### Team & Links<br><img src="docs/images/ten-minutes-tarot/section-rule.webp" width="896" height="12" alt="">

*Voice UX Lab* | *OpenAI × 잇츠 스터디 5기*

#### 프로젝트 기록

[Voice UX Lab 8주 스터디 기록](https://voice-uxlab.github.io/pages/weeks.ko.html)

#### 팀원별 역할

| 팀원 | 담당 |
| :--- | :--- |
| **최형택** | 스터디 리드, 제품·AI 기획, Realtime 프롬프트, 통합 QA |
| **고홍비** | 타로 조사, 사용자 시나리오, Figma UI와 로고 디자인 |
| **권내영** | 상담·카드 UI, Realtime·Typecast 연동, 상담 시간 제어 |
| **배영주** | 백엔드·DB, 인증, 상담·리포트 저장, 배포 인프라 |
| **이지원** | 로그인 UI, 카드 리딩 문구, 프론트엔드 배포 |
| **최 연** | 레나 페르소나, 대화 UX 개선, 백엔드 프롬프트 연동 |
| **최정인** | UX 기획, Figma 프로토타입, 고민 유형별 대화 예시 |

#### 협업 방식

기능 명세 공유 → Codex로 구현·테스트 → 동료 PR 리뷰 → 통합 환경 검증
