---
title: "프로덕션 AI 에이전트 운영 플랫폼 지침: @mardehaym의 9원칙과 기업 실무 가이드 비교"
date: 2026-12-11T06:30:00+09:00
tags: ["하네스", "코딩 에이전트", "AI 에이전트", "아키텍처", "LLM 평가"]
categories: ["에이전트와 코딩"]
subjects: ["하네스와 에이전트 설계"]
summary: "Limestone Digital 대표 Mark Ajzenstadt가 정리한 프로덕션 AI 에이전트 플랫폼 엔지니어링 9원칙을 기점으로, Stripe, Spotify, OpenAI, Anthropic, Cloudflare, Ramp, WorkOS, InfoQ, AWS, DX가 공개한 실무 운영 지침을 영역별로 비교 정리했다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/production-agent-platform-guidelines/01-cover.png"
  alt: "흰 한복을 입은 치비 서소영이 일회성 샌드박스 상자와 게이트웨이 관문, 체크리스트가 연결된 플랫폼 설계도를 들여다보며 제어 스위치를 점검하는 장면"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/production-agent-platform-guidelines/01-cover.png"
---

## 3줄 요약

1. 2026년 12월 10일 X에 올라온 Mark Ajzenstadt(`@mardehaym`, Limestone Digital 창업자)의 프로덕션 AI 에이전트 운영 9원칙을 출발점으로 삼아, Stripe, Spotify, OpenAI, Anthropic, Cloudflare, Ramp, WorkOS, InfoQ, AWS, DX가 공개한 실무 운영 가이드를 영역별로 대조했다.
2. 여러 기업과 엔지니어링 조직이 각자 현장에서 도출한 결론에는 공통된 기본선이 있다. 일회성 격리 샌드박스와 자격증명 분리, 결정론적 코드와 LLM 판단의 분업, 단일 게이트웨이와 비용 및 재시도 상한, 실제 운영 사례 기반 회귀 평가, 팀 단위 병합 산출물 기준 측정이 핵심이다.
3. 한편 머지를 사람이 계속 승인할지, 자동 검토자 모델을 어디까지 쓸지, 워크플로우 고정과 범용 도구 위임의 균형을 어떻게 잡을지는 조직의 위험 허용도와 모델 세대에 따라 선택이 갈린다.

## 기점 글: Mark Ajzenstadt의 프로덕션 에이전트 플랫폼 9원칙

2026년 12월 10일 Mark Ajzenstadt(`@mardehaym`)는 X 게시물에서 자율 에이전트 군집(agent swarm)에 대한 과장된 담론을 비판하며, 실제 기업 환경에서 AI 에이전트를 운영할 때 본업은 화려하지 않은 플랫폼 엔지니어링이라고 밝혔다. Ajzenstadt는 컨설팅사 Limestone Digital의 창업자 겸 대표다. 이 회사는 사모펀드 투자 기업과 헬스케어, 보험, 물류, 금융 분야 중견기업의 AI 전환을 지원한다.[^limestone]

> "기업급 AI 시스템을 만들 때 어려운 일은 대부분 에이전트를 둘러싼 통제된 플랫폼을 엔지니어링하는 데 있다." (원문: "Engineering the governed platform around the agents is most of the hard work required for an enterprise-grade AI system.")

그가 제시한 프로덕션 운영 9원칙은 실행 환경 격리부터 출시 후 소유권까지 전 주기를 다룬다.

| 번호 | 원칙 | 핵심 실행 규칙 |
|---|---|---|
| 1 | 개인 장비 대신 VPC 일회성 샌드박스 | 작업당 격리 상자 1개, 아웃바운드 허용 목록 고정, 종료 즉시 폐기 |
| 2 | 프롬프트 대신 코드 기반 가드레일 | 자격증명 상자 밖 분리, 결정론적 git fetch와 push, 테스트 삭제와 보호 파일과 비밀 유출 자동 차단 |
| 3 | 자체 호스팅 단일 게이트웨이 | LiteLLM이나 AWS Bedrock 경유, 가상 키와 팀별 비용 상한, 직접 벤더 호출은 결함 처리 |
| 4 | 결정론적 코드와 LLM 판단 분리 | 스크립트, 린터, 타입체크, CI가 판정하며 에이전트의 "테스트 통과" 보고는 불인정 |
| 5 | 프롬프트 git 관리와 골든 회귀 스위트 | 과거 실제 PR과 운영 사례 기반 회귀 테스트로 모델, 프롬프트, 도구 변경 게이팅 |
| 6 | 실시간 코드와 지식 그래프 근거 연결 | 레거시(브라운필드) 코드베이스 전체를 넣지 않고 필요한 조각만 질의해 추출 |
| 7 | 예산 폭주 없는 헤드리스 실행 | 티켓 상태 트리거, 비용과 재시도 강제 상한(CI 최대 2회), 기본 dry-run, 스펙과 머지 전 사람 승인 |
| 8 | 팀 단위 종단 추적과 ROI 측정 | Langfuse와 ClickHouse로 세션에서 커밋, PR, 티켓, 에픽까지 연결하고 개인 감시 금지 |
| 9 | 출시 후 소유권 설계 | 실패 실행과 반복 리뷰 지적을 실패 테스트와 사람 승인 규칙으로 변환, 벤더 결제 중단 시에도 동작 |

이 9원칙의 구체적 수치는 Ajzenstadt가 한 달 앞선 2026년 11월 17일 Limestone Digital 뉴스레터 「what's a software factory?」에 공개한 미국 헬스케어 데이터 기업 구축 사례에서 확인할 수 있다.[^factory] 이 회사는 가장 안전한 단계인 PR 리뷰 에이전트부터 프로덕션에 올렸다. 에이전트에는 읽기 전용 도구(`Read`, `Glob`, `Grep`)만 열어 두고 `Bash`, `Write`, `Edit`, 웹 접근을 모두 막았으며 실행당 20턴 상한을 걸었다.

리뷰 1회당 비용은 1달러에서 3달러 수준이었고, LiteLLM 가상 키로 일일 예산 상한을 20달러로 고정했다. 모델이 내놓은 지적 사항도 일반 단위 테스트 코드로 걸렀다. 통과 조건은 까다롭다. diff에서 5줄 이하를 글자 그대로 인용한 지적만 인정하고, 과거에 기각됐거나 중복된 내용은 걸러 낸다. 한 PR에 달리는 코멘트 수도 최대 5개로 묶어 두었다. 프롬프트는 git으로 관리하며 과거 실제 PR 8건으로 만든 골든 세트를 통과해야 배포할 수 있다. 여기에는 코멘트를 0개 달아야 통과하는 깨끗한 리팩터링 PR과, PR 설명에 리뷰어를 속이려는 지시문을 숨긴 프롬프트 인젝션 사례가 포함된다. 새 저장소에서는 2주간 게시 없이 dry-run만 돌려 사람 리뷰와 대조하는데, 이 기간 최대 비용은 280달러로 제한된다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 278" role="img" aria-label="프로덕션 AI 에이전트 운영 플랫폼 5계층 구조도: 트리거와 제어 평면에서 일회성 샌드박스와 단일 LLM 게이트웨이를 거쳐 결정론적 검증과 종단 추적, 규칙 환류로 이어지는 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="278" fill="var(--bg-2)"/>
  <rect x="16" y="18" width="152" height="168" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 제어 평면</text>
  <text x="28" y="64" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">티켓, 웹훅 트리거</text>
  <text x="28" y="84" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">스펙 사람 승인</text>
  <text x="28" y="104" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">자격증명 브로커</text>
  <text x="28" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">git fetch와 push</text>
  <text x="28" y="148" font-family="var(--mono)" font-size="13" fill="var(--accent)">Trusted Code</text>
  <rect x="190" y="18" width="168" height="168" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="202" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">2. 일회성 샌드박스</text>
  <text x="202" y="64" font-family="var(--sans)" font-size="13" fill="var(--ink)">작업당 격리 VPC</text>
  <text x="202" y="84" font-family="var(--sans)" font-size="13" fill="var(--ink)">비밀값 미마운트</text>
  <text x="202" y="104" font-family="var(--sans)" font-size="13" fill="var(--ink)">Egress 허용 목록</text>
  <text x="202" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink)">그래프 조각 질의</text>
  <text x="202" y="148" font-family="var(--mono)" font-size="13" fill="var(--accent)">Untrusted LLM</text>
  <rect x="380" y="18" width="152" height="168" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="392" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">3. LLM 게이트웨이</text>
  <text x="392" y="64" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">단일 라우팅 창구</text>
  <text x="392" y="84" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">가상 키, 예산 상한</text>
  <text x="392" y="104" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Fail-closed 차단</text>
  <text x="392" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">직접 호출 금지</text>
  <text x="392" y="148" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">LiteLLM / GW</text>
  <rect x="554" y="18" width="150" height="168" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="566" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. 결정론적 게이트</text>
  <text x="566" y="64" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">린트, 타입, CI 2회</text>
  <text x="566" y="84" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">테스트 삭제 차단</text>
  <text x="566" y="104" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">골든 회귀 평가</text>
  <text x="566" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">사람 머지 승인</text>
  <text x="566" y="148" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Code Decides</text>
  <line x1="168" y1="102" x2="186" y2="102" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="358" y1="102" x2="376" y2="102" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="532" y1="102" x2="550" y2="102" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="16" y="210" width="688" height="52" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="233" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">5. 종단 추적과 소유권 환류</text>
  <text x="30" y="252" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">세션→커밋→PR→티켓 연결 / 팀 병합 산출물 기준 측정 / 실패 사례를 회귀 테스트와 승인 규칙으로 환류</text>
  <path d="M 629 186 L 629 206" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <path d="M 92 210 L 92 190" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 572" role="img" aria-label="프로덕션 AI 에이전트 운영 플랫폼 5계층 구조도 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="572" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="88" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="40" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 제어 평면 (Trusted Code)</text>
  <text x="28" y="64" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">티켓 트리거, 스펙 승인, 자격증명 브로커</text>
  <text x="28" y="86" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">결정론적 git fetch 및 push 대행</text>
  <line x1="175" y1="104" x2="175" y2="122" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="126" width="318" height="88" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="150" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2. 일회성 샌드박스 (Untrusted LLM)</text>
  <text x="28" y="174" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">작업당 격리 VPC, 비밀값 미마운트</text>
  <text x="28" y="196" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">Egress 허용 목록, 그래프 조각 질의</text>
  <line x1="175" y1="214" x2="175" y2="232" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="236" width="318" height="88" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="260" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">3. 단일 LLM 게이트웨이</text>
  <text x="28" y="284" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">가상 키와 팀별 예산 상한 중앙 통제</text>
  <text x="28" y="306" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">Fail-closed 차단, 직접 벤더 호출 금지</text>
  <line x1="175" y1="324" x2="175" y2="342" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="346" width="318" height="88" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="370" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">4. 결정론적 검증과 사람 게이트</text>
  <text x="28" y="394" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">린트, 타입, CI 최대 2회, 테스트 삭제 차단</text>
  <text x="28" y="416" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">골든 회귀 평가 통과, 사람 PR 머지</text>
  <line x1="175" y1="434" x2="175" y2="452" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="456" width="318" height="98" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="28" y="480" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">5. 종단 추적과 소유권 환류</text>
  <text x="28" y="504" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">세션→커밋→PR→티켓 종단 기록</text>
  <text x="28" y="526" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">팀 병합 산출물 기준 측정, 실패를</text>
  <text x="28" y="546" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">회귀 테스트와 승인 규칙으로 환류</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">프로덕션 AI 에이전트 플랫폼 5계층: 신뢰되는 결정론적 제어 평면이 비신뢰 에이전트 샌드박스를 통제하고, 게이트웨이와 검증 게이트를 거쳐 실패 기록을 규칙으로 되돌린다.</figcaption>
</figure>

## 주요 기업과 기관의 실무 운영 지침 지도

이런 제안은 Ajzenstadt만 내놓은 것이 아니다. 2025년 말부터 2026년 사이 대규모 코드베이스에서 에이전트를 직접 운영한 기술 기업과 클라우드 벤더들이 잇달아 내부 아키텍처와 운영 규칙을 공개했다. 아래 표에는 이번에 대조한 1차 실무 지침들이 9원칙의 어느 영역을 집중적으로 다루는지 정리했다.

| 출처 (발행 시점) | 주된 대상 | 집중 영역 (9원칙 대응) | 핵심 수치와 설계 |
|---|---|---|---|
| Stripe Minions (2026.02) | 무인 배경 코딩 에이전트 | 샌드박스(1), 결정론 분업(4), CI 상한(7) | 주당 1,000건 이상 PR, 10초 기동 devbox, Blueprints, CI 최대 2회 |
| Spotify Honk (2025.12) | 대규모 코드 마이그레이션 | 코드 가드레일(2), 검증 루프(4) | 자동 감지 verifier, stop hook, LLM Judge 25% 거부 |
| OpenAI Codex와 OpenClaw (2026.02부터 11) | 상시 에이전트와 하네스 | 샌드박스(1), 비밀 분리(2), 그래프와 지도(6) | 제어 평면 분리, credential broker, 100줄 AGENTS.md, 구조 린터 |
| Anthropic (2025.10부터 2026.01) | 코딩 샌드박스와 평가 | 샌드박스(1, 2), 회귀 평가(5) | OS 이중 격리, 승인 프롬프트 84% 감소, 20에서 50건 실패 기반 eval |
| Cloudflare (2026.04) | 사내 AI 엔지니어링 스택 | 단일 게이트웨이(3), 지식 그래프(6) | R&D 93% 사용, 월 2,018만 게이트웨이 요청, 1.6만 엔티티 Backstage |
| Ramp, HubSpot, WorkOS (2026) | 클라우드 배경 에이전트 | 샌드박스(1), 결정론 분업(4), 헤드리스(7) | 30분 스냅샷(Ramp), 훅 차단(HubSpot), 웹훅 연쇄 실행(WorkOS) |
| InfoQ Playbook과 AWS AgentCore (2026.06부터 10) | LLM 플랫폼과 AgentOps | 게이트웨이(3), 프롬프트 버전(5), 관측(8) | 프롬프트 독립 롤백, 도구 궤적 0.8 게이트, fail-closed 예산 차단 |
| DX, DORA, Faros AI (2025) | 조직 도입과 ROI 측정 | 팀 ROI 측정과 감시 금지(8) | 1,255개 팀 분석, 에이전트를 팀 연장으로 측정, 개인 감시 금지 |

## 영역 1. 개인 장비에서 일회성 격리 샌드박스로

개발자 개인 노트북에서 로컬 셸 권한과 개인 자격증명을 그대로 쓰는 방식으로는 에이전트를 여러 개 동시에 운용하기 힘들고, 문제가 생겼을 때 피해 범위를 제한할 수단도 마땅치 않다. 이 때문에 Stripe와 Ramp, WorkOS, Anthropic, OpenAI는 한결같이 실행 환경을 개인 장비에서 분리하고 자격증명을 샌드박스 바깥에 보관하는 것부터 시작한다.

Stripe의 배경 코딩 에이전트 Minions는 사내 표준 클라우드 개발 환경인 devbox(AWS EC2 인스턴스) 위에서 동작한다.[^stripe] Stripe 엔지니어들은 devbox를 "반려동물이 아닌 가축(cattle, not pets)"이라는 데브옵스 관용구로 설명한다. 저장소를 미리 복제하고 빌드 캐시와 타입체크 캐시를 채워 둔 대기 풀을 유지하기 때문에, 새 작업을 배정하면 10초 안에 준비가 끝난다. devbox는 QA 환경에 격리되어 있어 실제 고객 데이터, 프로덕션 서비스, 임의의 외부 네트워크 접속이 차단된다. Stripe의 설명에 따르면 사고 반경이 devbox 한 대로 제한되므로, devbox 내부에서는 에이전트에게 자율 실행 권한을 줄 수 있었다. 매번 사람에게 승인 창을 띄우지 않아도 됐다.

Ramp의 배경 에이전트 Inspect와 WorkOS의 Horizon도 같은 이유에서 클라우드 샌드박스를 선택했다.[^ramp][^workos] Ramp는 Modal 샌드박스를 쓰면서 저장소별 도커 이미지를 30분마다 새로 빌드하고 파일시스템 스냅샷으로 저장한다. 새 세션은 최근 스냅샷에서 즉시 기동하므로 최신 커밋 동기화 지연이 짧다. 특히 Ramp는 한 가지를 더했다. 사용자가 프롬프트를 입력하는 순간부터 샌드박스를 미리 준비한다. 최신 브랜치 동기화가 끝나기 전에도 파일 읽기는 허용하되, 수정과 편집 도구 호출은 훅으로 차단한다. WorkOS도 로컬 실행의 문제를 들었다. 로컬 장비에서 에이전트를 여럿 실행하면 포트와 데이터베이스, 작업 큐를 두고 서로 부딪히기 일쑤고, 개발 환경이 없는 동료가 결과물을 미리 확인하기도 어렵다. 이 때문에 일회성 샌드박스를 실행의 기본 단위(execution primitive)로 두고 오케스트레이터 제어 평면과 분리했다.

| 조직 | 격리 실행 기반 | 속도 및 수명 관리 | 네트워크 및 자격증명 통제 |
|---|---|---|---|
| Stripe Minions | AWS EC2 devbox (QA 환경) | 사전 준비 풀로 10초 내 기동, 작업별 교체 | 고객 데이터, 프로덕션, 임의 egress 차단 |
| Ramp Inspect | Modal 샌드박스 VM | 30분 주기 이미지 스냅샷, 타이핑 시 사전 기동 | GitHub App 설치 토큰, 동기화 전 쓰기 차단 |
| Anthropic Claude Code | OS 격리(Seatbelt, bubblewrap) 및 클라우드 | 작업 디렉터리 쓰기 한정, 승인 프롬프트 84% 감소 | 유닉스 소켓 외부 프록시, 클라우드 git 프록시 |
| OpenAI OpenClaw | Codex Linux 샌드박스, 게이트웨이 별도 클러스터 | `danger-full-access` 비활성화 | 허용 목록 프록시, 클라우드 메타데이터 차단, credential broker |
| WorkOS Horizon | Docker 기반 클라우드 샌드박스 | 오케스트레이터가 생성, 일시정지, 폐기 관리 | egress 통제, 저장소 한정 GitHub App 토큰 |

자격증명과 네트워크 경계에 관해서는 Anthropic과 OpenAI의 지침이 가장 세밀하다. Anthropic은 2025년 10월 Claude Code 샌드박싱 글에서 파일시스템 격리와 네트워크 격리를 반드시 쌍으로 걸어야 한다고 지적했다.[^anthropic-sandbox] 네트워크를 막지 않으면 침해된 에이전트가 SSH 키 같은 민감 파일을 외부로 유출할 수 있고, 파일시스템을 막지 않으면 에이전트가 설정을 고쳐 샌드박스를 탈출해 네트워크를 열 수 있기 때문이다. Anthropic은 macOS Seatbelt와 Linux bubblewrap으로 작업 디렉터리 밖 쓰기를 막고, 모든 인터넷 트래픽은 샌드박스 밖 프록시 서버와 연결된 유닉스 도메인 소켓만 거치게 했다. 사내 실측 결과 이 경계 설정만으로 승인 프롬프트가 84% 줄어들어 개발자의 승인 피로가 크게 완화됐다. 클라우드 버전(Claude Code on the web)에서는 아예 git 자격증명이나 서명 키를 샌드박스 내부에 넣지 않고, 외부 프록시 서비스가 브랜치와 저장소 대상을 검증한 뒤 실제 인증 토큰을 붙여 GitHub에 전달한다.

OpenAI가 2026년 11월 공개한 상시 에이전트(OpenClaw) 보안 가이드도 "신뢰되는 결정론적 제어 로직과 비신뢰 LLM 실행의 분리"를 제1원칙으로 제시한다.[^openai-openclaw] OpenAI는 에이전트 자체와 에이전트가 생성하는 코드를 모두 비신뢰 영역으로 간주하고 게이트웨이를 별도 컨테이너와 클러스터로 분리했다. 샌드박스 설정(`requirements.toml`, `config.toml`)에서는 무제한 권한 모드(`danger-full-access`)를 비활성화한다. 조직이 관리하는 도메인 허용 목록 외에 `pastebin.com`, `webhook.site`, 클라우드 메타데이터 주소(`169.254.169.254`, `metadata.google.internal`)를 명시적으로 차단한다. `GITHUB_TOKEN` 같은 환경변수는 셸에서 제외한다. 비밀값은 별도의 자격증명 브로커(credential broker)가 관리해, 에이전트가 키 원문을 보지 못하게 한다.

![흰 한복을 입은 치비 서소영이 투명한 격리 상자 바깥에 열쇠 꾸러미를 따로 걸어 두고, 아웃바운드 허용 목록이 적힌 관문 스위치를 확인하는 장면](https://img.seosoyoung.eiaserinnys.me/images/production-agent-platform-guidelines/02-sandbox-gate.png)

## 영역 2. 결정론적 코드와 LLM 판단의 분리

조사한 여러 기업의 엔지니어링 기록을 읽어 보면, 유독 한목소리로 강조하는 대목이 있다. Ajzenstadt가 원칙 2(코드 기반 가드레일)와 원칙 4(결정론적 코드와 LLM 판단 분리)로 정리한 영역이다. 테스트 삭제를 막거나 린트 실행을 보장하는 일은 프롬프트의 당부에만 기대지 않는다. 미리 정해 둘 수 있는 절차와 지켜야 할 규칙은 일반 코드와 훅이 직접 집행하도록 설계한다.

Stripe Minions는 이를 <strong>블루프린트(Blueprints)</strong>라는 상태 머신으로 구현했다.[^stripe] 블루프린트는 코드로 정의한 워크플로우로, 두 종류의 노드를 번갈아 배치한다. 하나는 "작업 구현", "CI 실패 수정" 같은 자유로운 에이전트 루프 노드다. 다른 하나는 "설정된 린터 실행", "변경 사항 푸시"처럼 LLM을 전혀 호출하지 않는 결정론적 코드 노드다. Stripe는 "미리 예측할 수 있는 작은 결정을 결정론적 코드로 옮기면 대규모 환경에서 토큰과 CI 비용이 줄고 에이전트가 실수할 여지도 줄어든다"고 밝히며, 이를 "LLM을 제한된 상자 속에 넣는 설계"라고 요약한다. Stripe는 이 방식으로 주당 1,000건 이상의 PR을 사람 코드 작성 없이(리뷰와 머지는 사람이 수행) 병합한다.

HubSpot의 클라우드 코딩 에이전트 팀도 같은 길을 택했다.[^hubspot] HubSpot은 시간이 지날수록 더 많은 단계를 결정론적 코드로 옮겼다. 이슈 작업을 시작하면 코드가 먼저 새 브랜치를 만들고 초안 PR을 연다. 이 일은 에이전트에게 맡기지 않는다. 생성된 브랜치명과 PR 번호는 프롬프트에 채워 넣는다. 여기에 Claude Code의 생명주기 훅(hook)을 더해 지나치게 긴 커밋 메시지와 컨벤션에 어긋나는 코드 편집을 자동으로 막는다. 빌드가 통과해 GitHub에 푸시될 때까지는 에이전트가 종료하지 못하게 한다.

![흰 한복을 입은 치비 서소영이 네모 블록(결정론적 코드)과 구름 모양 블록(LLM 판단)을 레일 위에 번갈아 끼우며 체크 도장을 옆에 둔 장면](https://img.seosoyoung.eiaserinnys.me/images/production-agent-platform-guidelines/03-deterministic-blueprint.png)

Spotify의 배경 코딩 에이전트(Honk)는 수천 개 소프트웨어 컴포넌트에 자동으로 PR을 올린다.[^spotify] Spotify는 이 과정에서 겪은 세 가지 실패 모드를 기준으로 검증 루프를 설계했다. 세 가지 실패 가운데 Spotify가 가장 경계하는 상황은 **CI를 통과했는데 기능이 잘못된 PR**이다. PR을 못 만들거나 CI에서 깨지는 실패보다 위험하다는 것이다. 이런 PR이 수천 개 저장소로 퍼지면 리뷰어가 놓치기 쉽고 자동화에 대한 조직의 신뢰가 무너진다.

Spotify는 두 겹의 검증 체계를 세웠다. 첫째, 에이전트에게 빌드 도구 사용법을 가르치는 대신 MCP(Model Context Protocol) 인터페이스로 추상화한 독립 검증기(verifier)를 두었다. 저장소 루트에 `pom.xml`이 있으면 Maven 검증기가 자동 활성화되고, 정규식으로 핵심 오류 메시지만 뽑아 반환해 에이전트의 컨텍스트 낭비를 막는다. 또 종료 훅(stop hook)을 두어, 검증기를 모두 통과하지 못하면 PR을 아예 열 수 없게 한다. 둘째, 결정론적 검증기를 통과한 뒤에는 변경 diff와 원래 프롬프트를 비교하는 **LLM-as-a-Judge**를 한 번 더 돌린다. 에이전트가 프롬프트에 없는 리팩터링을 하거나 불안정한(flaky) 테스트를 비활성화하는 과잉 행동을 잡기 위해서다. Spotify 내부 지표에서 이 판정 모델은 수천 건의 세션 가운데 약 25%를 거부했고, 거부당한 에이전트의 절반가량은 스스로 방향을 바로잡았다. Spotify는 코드 푸시, Slack 소통, 프롬프트 조합도 에이전트 바깥의 인프라에 맡겨 에이전트 컨테이너의 권한을 최소로 줄인다.

| 조직 | 결정론적 강제 장치 | LLM에 맡기는 영역 | 핵심 실패 방지 대상 |
|---|---|---|---|
| Stripe Minions | Blueprints 고정 노드(사전 린트, git push) | 작업 구현, CI 실패 수정 | 불필요한 토큰 소모, CI 반복 |
| HubSpot | 사전 브랜치 및 초안 PR 생성, 도구 생명주기 훅 | 코드 변경 구현 | 장황한 커밋, 비관용적 편집, 미빌드 종료 |
| Spotify Honk | MCP 자동 감지 verifier, stop hook, 외부 푸시 | 코드 변경 및 사후 LLM Judge | CI 통과 후 기능 오동작, 테스트 비활성화 |
| OpenAI Harness | 의존 방향 커스텀 린터, 구조 테스트, worktree 관측 | 린트 오류 지침 기반 자율 구현 | 아키텍처 드리프트, 검증 없는 UI 수정 |
| Anthropic Harness | JSON 기능 목록, 브라우저 E2E 검증 도구 | 한 번에 한 기능씩 증분 구현 | 조기 완료 선언, 테스트 임의 삭제 |

OpenAI의 「Harness engineering」 글은 코드베이스 구조 자체를 결정론적 규칙으로 굳히는 방법을 보여 준다.[^openai-harness] OpenAI 팀은 도메인별 의존 방향(`Types → Config → Repo → Service → Runtime → UI`)과 경계 데이터 검증, 구조화 로깅, 파일 크기 제한 같은 아키텍처 불변량을 커스텀 린터와 구조 테스트로 강제했다. OpenAI 팀은 커스텀 린터가 오류를 낼 때 해결 지침까지 오류 메시지에 함께 담아 두었다. 덕분에 린트가 실패하자마자 에이전트가 어떤 방향으로 고쳐야 할지 컨텍스트에서 바로 읽을 수 있다. 더불어 앱을 git worktree 단위로 부팅하고 Chrome DevTools Protocol과 로컬 로그(LogQL), 메트릭(PromQL) 스택을 격리 연결해 에이전트가 실행 결과와 성능을 직접 계측하게 했다.

Anthropic의 「Effective harnesses for long-running agents」에서도 에이전트가 단위 테스트나 `curl`만 보고 기능을 완료 처리하거나 테스트 항목을 임의로 지우는 실패가 보고됐다.[^anthropic-harness] Anthropic은 JSON 형식의 기능 요구사항 목록에서 에이전트가 `passes` 상태만 바꾸도록 제한하고(마크다운보다 JSON에서 무단 덮어쓰기가 적게 발생했다), 브라우저 자동화 도구로 최종 사용자처럼 종단 검증을 거친 뒤에만 통과 처리하게 했다. HumanLayer의 Dex Horthy가 「12-Factor Agents」에서 "좋은 에이전트는 결정론적 소프트웨어의 정확한 지점에 LLM 단계를 끼워 넣은 시스템"이라고 요약한 설계 철학도 이 원칙과 일치한다.[^12factor]

## 영역 3. 단일 LLM 게이트웨이와 예산 및 재시도 상한

모델 호출을 한 창구로 모으고 비용과 재시도에 강제 상한을 두는 원칙(원칙 3, 7)은 규모가 커질수록 필수 운영 조건이 된다.

| 방어 계층 | 구체적 설정 항목 | 막으려는 실패 양상 |
|---|---|---|
| 중앙 단일 프록시 | 단일 프록시 Worker와 AI Gateway, 가상 키별 라우팅 | 클라이언트 설정 분산, 미추적 직접 벤더 호출 |
| 다계층 예산 상한 | 조직, 팀, 키, 최종 사용자별 `max_budget`과 `budget_duration` | 팀 및 개별 에이전트 예산 초과 |
| 공유 속도 제한 | Redis 기반 `rpm_limit`, `tpm_limit`, `max_parallel_requests` | 다중 게이트웨이 포드 환경의 동시 폭주 |
| Fail-closed 차단 | `fail_closed_budget_enforcement`, `fail_closed_rate_limit_enforcement` | Redis 장애 시 무제한 호출 허용 |
| 세션 및 CI 상한 | `max_iterations`, `max_budget_per_session`, CI 최대 2회, 킬 스위치 | 무한 재시도 루프, 가격표 누락 모델의 무계측 실행 |

Cloudflare가 2026년 4월 공개한 사내 AI 엔지니어링 스택은 단일 관문 전략의 대규모 실증 사례다.[^cloudflare] Cloudflare에서는 전체 임직원 약 6,100명 가운데 3,683명(전사 60%, R&D 조직 93%, 295개 팀)이 AI 코딩 도구를 쓴다. 발표 시점까지 30일간 처리한 AI 요청은 4,795만 건이며, 이 가운데 월 2,018만 건, 2,413.7억 토큰이 중앙 AI Gateway를 통과한다. Cloudflare 팀은 첫날부터 클라이언트가 게이트웨이에 직접 접속하지 못하게 막고 **단일 프록시 Worker**를 앞단에 둔 선택이 이후 운영에서 가장 큰 효과를 냈다고 회고한다. 이 단일 관문 덕분에 클라이언트 설정을 건드리지 않고도 사용자별 귀속, 모델 카탈로그 통제, 권한 집행, Zero Data Retention 정책을 중앙에서 추가할 수 있었다.

비용 면에서 Cloudflare는 전체 요청의 91.16%를 프런티어 모델에 맡긴다. 대신 하루 70억 토큰 이상을 처리하는 보안 에이전트와 문서 리뷰, `AGENTS.md` 생성 같은 작업은 자체 Workers AI의 오픈웨이트 모델(Kimi K2.5)로 처리해, 상용 중급 모델보다 비용을 77% 낮췄다. LiteLLM과 Amazon Bedrock 기반 지침에서도 같은 구조가 반복된다. AWS의 「AgentOps: Operationalize agentic AI at scale」과 Dr Sam Mokhtari의 Kubernetes용 LiteLLM 가이드는 신원과 예산을 조직, 팀, 개별 에이전트 가상 키의 3단계로 구분한다.[^aws-agentops][^litellm-k8s] 에이전트 하나가 오동작하면 팀 전체에 영향을 주지 않고 그 에이전트의 키 하나만 회수하려는 설계다. 두 자료는 OWASP의 **지갑 고갈(Denial of Wallet)** 분류도 강조한다. 데이터를 훔치지 않고, 무한 루프에 빠진 에이전트가 예산을 소진하게 만드는 공격이다. 이에 대비해 Redis 장애 시 503으로 막는 fail-closed 차단과 세션당 비용 상한을 필수 안전장치로 권고한다.

| 조직 | 게이트웨이 및 예산 통제 | 재시도 및 실행 상한 |
|---|---|---|
| Cloudflare | 단일 프록시 Worker와 AI Gateway(월 2,018만 요청), Workers AI로 77% 절감 | 중앙 모델 카탈로그와 권한 집행, Zero Data Retention |
| Stripe Minions | 사내 도구 접근 제어와 QA 환경 격리 | 로컬 린트 루프 후 원격 CI 최대 2회, 초과 시 사람 이관 |
| Limestone Digital | LiteLLM 가상 키(일일 20달러 상한, 2주 dry-run 최대 280달러) | 실행당 20턴, CI 최대 2회, 기본 `DRY_RUN=true`, 킬 스위치 |

원격 CI 재시도 횟수를 어디서 끊을지에 대해서는 Ajzenstadt와 Stripe 모두 최대 2회라는 같은 답을 내놓았다. Stripe Minions는 로컬에서 빠른 린트 루프를 먼저 돌린 뒤 원격 브랜치에 푸시해 전체 CI를 실행한다. 실패하면 자동 수정(autofix)을 적용하고, 자동 수정이 안 되는 실패만 에이전트에게 넘겨 **딱 한 번 더** 수정과 CI를 허용한다. 두 번째 CI 이후에는 무조건 사람 운영자에게 브랜치를 넘긴다.[^stripe] Stripe는 "CI 실행에는 토큰, 컴퓨트, 시간이 들며 LLM이 전체 CI 루프를 무한정 반복하면 한계 수익이 급감한다"고 설명한다. Ajzenstadt의 기본 구성도 비슷하다. CI 재시도는 최대 2회이고, `DRY_RUN=true`가 기본값이다. 스펙 실행 전과 PR 머지 전에는 사람이 승인한다. 실행 중이거나 대기 중인 모든 작업을 즉시 멈추는 킬 스위치도 둔다.

## 영역 4. 프롬프트 버전 관리, 회귀 평가, 그래프 기반 근거 연결

에이전트 플랫폼이 일단 운용되기 시작하면, 코드 버그만큼이나 빈번하게 마주치는 문제가 눈에 띄지 않는 품질 저하다. 프롬프트를 손보거나 모델을 교체한 뒤 조용히 드러나기 때문이다.

| 평가 단계 (AWS AgentCore 및 InfoQ 기준) | 실행 시점 | 평가 대상 | 게이트 역할 |
|---|---|---|---|
| 개발 (On-demand) | 로컬 개발, 수동 및 자동 호출 | 도구, 트레이스, 스팬, 실측 기준(ground truth) | 사전운영 진입 전 통과 |
| 사전운영 (CI/CD 게이트) | 프롬프트 승격, 모델 교체, 릴리스 전 | 골든 회귀 세트, 도구 궤적, 환각률, 비용 대조 | 미달 시 배포 차단 |
| 운영 (Online 모니터링) | 실시간 프로덕션 트래픽 샘플링 | 응답 품질, 도구 실패율, 지연, 비용 추이 | 품질 저하 시 알림, 사람 검토 큐 또는 자동 롤백 |

InfoQ에 실린 Aditya Mulik의 「The Platform Engineering Playbook for Production LLMs」(2026년 10월)는 프롬프트를 "실행 가능한 텍스트"로 규정한다.[^infoq] 한 문장만 바뀌어도 환각률, 지연 시간, 토큰 비용이 달라지는데 컴파일러가 경고해 주지 않기 때문이다. 따라서 모든 프롬프트는 ID와 버전을 갖고 애플리케이션 코드와 독립적으로 배포 및 롤백할 수 있어야 한다. InfoQ 플레이북은 CI 파이프라인을 둘로 구분한다. 매 커밋마다 도는 빠르고 격리된 단위 테스트는 머지를 막는 데 쓴다. 실제 모델과 도구 서버를 호출하는 골든 세트 평가는 별도 잡으로 분리해 **프롬프트 승격(promotion) 게이트**로 쓴다. 도구 호출 궤적(tool trajectory) 평균 점수 0.8 같은 합격 기준을 코드 속에 숨기지 않고 짧은 설정 파일에 공개해 둔다. 사용자가 겪은 장애는 모두 골든 세트 JSON에 새 사례로 추가해 같은 실패가 두 번 배포되지 않게 막는다.

Anthropic의 「Demystifying evals for AI agents」(2026년 1월)는 평가 스위트를 처음 구축하는 팀을 위한 다섯 가지 실무 기준을 제시한다.[^anthropic-evals] 첫째, 수백 건을 모으려다 미루지 말고 버그 트래커와 수동 점검 항목에서 20개에서 50개 사이의 실제 실패 과제를 먼저 뽑는다. 둘째, 에이전트가 행동해야 하는 경우만 시험하면 과잉 실행으로 치우치므로 음성 사례를 균형 있게 넣는다. Limestone Digital이 골든 PR 8건에 코멘트가 0개여야 통과하는 깨끗한 리팩터링 PR을 넣은 것과 같은 원리다. 셋째, 통과율이 낮은 초기에는 성능을 끌어올리는 능력 평가(capability eval)로 쓰고, 통과율이 높아지면 회귀 평가(regression eval)로 승격시켜 드리프트를 감시한다. 넷째, 여러 번 가운데 한 번이라도 성공할 확률(`pass@k`)과 k번 모두 일관되게 성공할 확률(`pass^k`)을 구분한다. 회당 성공률이 75%여도 3회 연속 성공 확률은 약 42%로 떨어진다. 다섯째, 도구 호출 순서를 지나치게 고정하면 유효한 해법까지 오답이 된다. 그러므로 최종 환경 상태(outcome)를 중심으로 채점하고, 트랜스크립트는 사람이 주기적으로 직접 읽는다.

| 근거 연결 및 평가 실증 | 출처 | 구축 방식과 성과 |
|---|---|---|
| CI 모델 교체 평가 | Zenhub (VeUP) | 30일 로그 12,000건 기반 30개 테스트로 14% 빠르지만 품질 이득 없는 모델 교체 보류 |
| 사내 지식 그래프 | Cloudflare | Backstage 위 16,000개 이상 엔티티 구축, 수천 저장소 `AGENTS.md` 자동 유지 |
| 짧은 지도 문서 | OpenAI | `docs/`를 기록으로 두고 `AGENTS.md`는 100줄 지도로 유지해 필요한 깊이만 탐색 |
| 코드 및 도메인 그래프 | Limestone Digital | AST 코드 그래프와 도메인 지식 그래프를 실행 중 도구로 질의해 필요한 조각만 추출 |

전체 저장소를 프롬프트에 통째로 넣지 않는다는 원칙은 브라운필드 코드베이스의 근거 연결(원칙 6)에서도 공통으로 나타난다. Cloudflare는 Backstage 기반 지식 그래프로 서비스 소유권과 의존성을 조회하게 했고,[^cloudflare] OpenAI는 100줄 분량의 지도 문서에서 포인터를 따라가게 했으며,[^openai-harness] Ajzenstadt는 AST 코드 그래프와 도메인 지식 그래프를 실행 도중 질의하는 방식을 택했다. Zenhub와 AWS AgentCore도 앞선 평가 표처럼 실제 로그 기반 평가 파이프라인과 3단계 게이트로 모델과 프롬프트 변경을 검증한다.[^zenhub][^aws-agentops]

## 영역 5. 팀 단위 종단 ROI 측정과 출시 후 소유권

원칙 8은 세션에서 에픽까지 종단 추적하고, 팀 단위 병합 산출물을 기준으로 가격을 산정하며, 개인을 감시하지 말라는 것이다. 최근 엔지니어링 측정 프레임워크들의 핵심 쟁점도 이와 정확히 일치한다.

Ajzenstadt는 뉴스레터와 다른 글에서 "절감한 시간(분)에 개발자 시급을 곱해 현금 수익이라고 부르는 계산"을 강하게 비판했다.[^factory] 대신 Langfuse와 ClickHouse로 세션, 커밋, PR, 티켓, 에픽을 같은 ID로 묶어 실제 병합된 기능 단위의 토큰 비용과 투입 노력을 산출한다. InfoQ 플레이북은 기록 시점을 문제 삼는다. 팀 귀속 정보는 나중에 로그에서 복원할 수 없다. 그러므로 요청 입구(ingress)에서 인증된 역할(`ROLE_TEAM`)을 컨텍스트 변수에 담고, 모델 호출 콜백마다 토큰 비용과 스키마 위반(환각) 횟수를 누적해야 한다는 것이다.[^infoq]

개발자 개인 감시 금지 원칙은 DX(Abi Noda)의 「AI Measurement Framework」(2025년 8월)와 구글 DORA 팀의 「Impact of Generative AI in Software Development」(2025)에서 가장 명확히 정립됐다.[^dx][^dora]

| 측정 원칙 | 피해야 할 지표와 운용 | 권고하는 지표와 운용 |
|---|---|---|
| 측정 단위 | 개발자 개인별 AI 코드 줄 수, 개인 고과 연계 | 팀 및 부서 단위 집계, 사람과 에이전트 PR 처리량 합산 |
| 경제성 산정 | 절감 시간(분)에 시급을 곱한 추정 현금 수익 | 세션에서 에픽까지 연결한 병합 산출물당 토큰 비용과 노력 |
| 균형 지표 | 코드 생성량, 제안 수락률 단독 추적 | 변경 실패율, 리뷰 소요 시간, 코드 유지보수성, 기술 부채 병행 |
| 도입 소통 | 감시 의혹을 부르는 일방적 활동량 수집 | 도구 투자와 활성화 목적 명시, 개인 평가 배제 사전 공지 |

이 지표 설계가 왜 중요한지는 Faros AI가 2025년 7월 1,255개 팀, 10,000명 이상의 개발자 데이터를 분석한 「The AI Productivity Paradox」 보고서에서 드러난다.[^faros] AI 활용도가 높은 팀에서 배포 빈도는 소폭 늘었지만, PR이 프로덕션에 배포되기까지의 리드 타임은 길어졌다. 코드 생성이 빨라진 만큼 코드 리뷰 주기가 길어졌다. 하류(downstream) 병목이 팀 단위 성과를 상쇄해, 회사 전체 DORA 지표와 품질 KPI에는 뚜렷한 개선이 나타나지 않았다. Ajzenstadt도 비슷한 경험을 밝혔다. 장기 고객사 프로젝트에서 AI가 만드는 코드를 QA 테스트가 따라가지 못해 테스트가 새 병목이 됐다. 그는 이를 고객사보다 먼저 파악해 QA 에이전트 구축으로 전환했다.[^factory]

원칙 9(출시 후 소유권과 벤더 독립성)는 운영 성숙도를 가르는 마지막 조건이다. Addy Osmani는 「Agent Harness Engineering」(2026년 4월)에서 `AGENTS.md`의 모든 규칙은 실제로 겪은 특정 실패에 추적 가능해야 하며, 더 유능한 모델이 해당 규칙을 불필요하게 만들면 제거해야 한다고 정리했다.[^osmani] Ajzenstadt는 실패한 실행과 반복되는 리뷰 코멘트를 실패 테스트와 사람 승인 규칙으로 정착시키라고 말한다. 벤더 결제를 끊어도 사내 인프라에서 계속 돌아가게 설계하라고도 한다. OpenAI와 Anthropic은 트랜스크립트 검토와 회귀 세트 축적을 강조한다. 모두 운영 중에 겪은 실패를 플랫폼의 영구 자산으로 바꾸는 환류 구조다.

![흰 한복을 입은 치비 서소영이 세션에서 커밋과 PR, 티켓으로 이어지는 팀 단위 집계 칠판을 보며 실패 메모를 테스트 체크카드에 옮겨 적는 장면](https://img.seosoyoung.eiaserinnys.me/images/production-agent-platform-guidelines/04-team-telemetry.png)

## 공통 합의와 현장의 갈림길

이번에 비교한 기점 글과 8개 실무 지침군을 종합하면, 프로덕션 AI 에이전트 플랫폼의 기본선은 이미 상당 부분 합의됐다.

1. **실행 격리와 비밀 분리**: 작업별 일회성 클라우드 샌드박스, 네트워크 허용 목록, 자격증명 상자 밖 보관(Stripe, Ramp, WorkOS, Anthropic, OpenAI, Limestone).
2. **결정론적 코드 우선**: 린트, 타입체크, git 조작, 테스트 보호, 종료 검증은 프롬프트 대신 코드와 훅이 강제한다(Stripe, Spotify, HubSpot, OpenAI, Limestone).
3. **단일 게이트웨이와 강제 상한**: 모든 모델 호출의 중앙 라우팅, 가상 키별 예산 상한, fail-closed 차단, CI 및 반복 횟수 상한(Cloudflare, AWS, LiteLLM 가이드, Stripe, Limestone).
4. **실제 운영 사례 기반 평가 게이트**: 프롬프트 버전 관리와 과거 장애 및 PR 기반 골든 회귀 스위트(Anthropic, InfoQ, AWS, Zenhub, Limestone).
5. **필요한 컨텍스트만 질의**: 전체 저장소 주입 대신 지식 그래프, AST 코드 그래프, 짧은 지도 문서 활용(Cloudflare, OpenAI, Limestone).
6. **팀 단위 결과 측정과 실패 환류**: 개인 감시 배제, 병합 산출물과 하류 병목 추적, 실패 사례의 테스트 및 규칙 자산화(DX, DORA, Faros AI, Osmani, Limestone).

반면 실무 현장에서도 아직 답이 하나로 모이지 않은 갈림길이 세 곳 남아 있다.

| 쟁점 | 한쪽 선택 | 반대쪽 선택 | 갈리는 이유 |
|---|---|---|---|
| 머지 승인 주체 | 모든 PR 머지를 사람이 승인하고 책임(Limestone, Stripe, WorkOS) | 리뷰와 머지까지 완전 자동화 추구(StrongDM 사례)[^strongdm] | 규제 산업과 중견기업의 법적 책임 소재 대 처리량 병목 해소 |
| LLM 기반 자동 검토자 | Auto-review나 LLM-as-a-Judge로 사람 피로 감소와 범위 이탈 차단(OpenAI, Spotify) | 매 단계 검토자 호출은 비용 폭증과 과잉 제약 우려(Anthropic 최신 하네스 감사) | 모델 세대 발전 속도와 도구 호출당 비용 대 보안 통제 수준 |
| 워크플로우 고정 강도 | Blueprints와 훅으로 단계를 촘촘히 고정(Stripe, HubSpot) | 모델 발전에 맞춰 고정 절차와 좁은 도구를 줄임(Anthropic, Osmani) | 대규모 사내 규칙 일관성 요구 대 프런티어 모델의 자율 탐색 이득 |

## 가장 흥미로운 지점

내가 곱씹은 것은 업종도 기술 스택도 전혀 다른 팀들이 각자 운영을 거듭한 끝에 같은 구조와 구체적 상한에 도달했다는 점이다. Stripe와 Limestone Digital은 서로 다른 환경에서 똑같이 **CI 최대 2회**를 상한으로 삼았고, Stripe, Ramp, Anthropic, OpenAI, Limestone Digital은 모두 **자격증명의 샌드박스 외부 격리**와 **결정론적 코드와 에이전트의 교차 배치**를 기본 설계로 채택했다. Stripe는 결제 인프라를 다루고, Spotify는 수천 개 마이크로서비스를 유지한다. Cloudflare는 사내 3,600명 이상에게 도구를 배포했고, Limestone Digital은 헬스케어 중견기업에 소프트웨어 팩토리를 구축한다. 규모와 환경은 판이해도 프로덕션에서 겪은 실패가 같으니 처방도 닮아 갔다.

에이전트의 코드 생산 속도가 올라갈수록 병목이 코드 작성에서 **리뷰, QA, 거버넌스**로 이동하는 현상도 눈에 띈다. Faros AI의 1,255개 팀 통계에서는 리드 타임이 늘었고, Limestone Digital은 현장에서 QA 병목을 만났다. OpenAI가 에이전트에게 UI와 로그 관측 도구를 직접 연결한 것도 같은 문제를 풀기 위해서였다. 프로덕션 에이전트 플랫폼 엔지니어링의 성패는 모델에 자율을 얼마나 주느냐보다, 조직의 검증과 책임 구조를 코드와 인프라에 얼마나 정교하게 구현하느냐에 달려 있다.

## 출처

- 기점 원문: Mark Ajzenstadt (`@mardehaym`), X 게시물 (2026-12-10), <https://x.com/mardehaym/status/2130913771908694346>
- 기점 배경 글: Limestone Digital, 「what's a software factory?」 (2026-11-17), <https://thefoundation.limestonedigital.com/p/what-s-a-software-factory>
- Stripe: Alistair Gray, 「Minions: Stripe's one-shot, end-to-end coding agents」 Part 1 (2026-02-09) & Part 2 (2026-02-19), <https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents>, <https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2>
- Spotify: Max Charas & Marc Bruggmann, 「Background Coding Agents: Predictable Results Through Strong Feedback Loops (Honk, Part 3)」 (2025-12-09), <https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3>
- OpenAI: 「Harness engineering: leveraging Codex in an agent-first world」 (2026-02-11), <https://openai.com/index/harness-engineering/>
- OpenAI: 「Running Codex safely at OpenAI」 (2026-05-08), <https://openai.com/index/running-codex-safely/>
- OpenAI: Kevin S Lin, 「Securing persistent agents like OpenClaw at OpenAI」 (2026-11-12), <https://developers.openai.com/blog/securing-persistent-agents-like-openclaw-at-openai>
- Anthropic: 「Making Claude Code safer with sandboxing」 (2025-10-20), <https://www.anthropic.com/research/claude-code-sandboxing>
- Anthropic: 「Effective harnesses for long-running agents」 (2025-11-26), <https://www.anthropic.com/research/effective-harnesses-for-long-running-agents>
- Anthropic: 「Demystifying evals for AI agents」 (2026-01-09), <https://www.anthropic.com/research/demystifying-evals-for-ai-agents>
- Cloudflare: Ayush Thakur, Scott Roe-Meschke & Rajesh Bhatia, 「The AI engineering stack we built internally」 (2026-04-20), <https://blog.cloudflare.com/internal-ai-engineering-stack/>
- Ramp: Zach Bruggeman, Jason Quense & Rahul Sengottuvelu, 「Why we built our background agent」 (2026-01-12), <https://engineering.ramp.com/post/why-we-built-our-background-agent>
- HubSpot: Stephan Lensky, 「Cloud Coding Agents at HubSpot」 (2026-01-23), <https://hubspot.engineering/blog/cloud-coding-agents-at-hubspot/>
- WorkOS: 「The self-driving codebase: Building Horizon at WorkOS」 (2026), <https://workos.com/blog/project-horizon>
- InfoQ: Aditya Mulik, 「The Platform Engineering Playbook for Production LLMs」 (2026-10-05), <https://www.infoq.com/articles/platform-engineering-playbook-production-llms/>
- AWS: 「AgentOps: Operationalize agentic AI at scale with Amazon Bedrock AgentCore」 (2026-06-01), <https://aws.amazon.com/blogs/machine-learning/agentops-operationalize-agentic-ai-at-scale-with-amazon-bedrock-agentcore/>
- Dr Sam Mokhtari: 「LiteLLM Agent Gateway on Kubernetes」, <https://www.sammokhtari.com/insights/litellm-agent-gateway>
- VeUP Case Study: 「Zenhub: LLM observability, evaluation-in-CI, and a unified Amazon Bedrock model channel」, <https://case-studies.veup.com/case-studies/zenhub>
- DX: Abi Noda, 「Measuring AI code assistants and agents with the AI Measurement Framework」 (2025-08-15), <https://newsletter.getdx.com/p/measuring-ai-code-assistants-and>, <https://getdx.com/uploads/ai-measurement-framework.pdf>
- DORA: 「Impact of Generative AI in Software Development」 (2025), <https://dora.dev/ai/gen-ai-report/dora-impact-of-generative-ai-in-software-development.pdf>
- Faros AI: 「The AI Engineering Report 2025: The AI Productivity Paradox」 (2025-07), <https://243608892.fs1.hubspotusercontent-na2.net/hubfs/243608892/AI_Engineering_Impact_Report_July_2025_Faros_AI.pdf>
- Addy Osmani: 「Agent Harness Engineering」 (2026-04-19), <https://addyosmani.com/blog/agent-harness-engineering/>
- HumanLayer: Dex Horthy, 「12-Factor Agents」, 서재 요약: <https://seosoyoung.eiaserinnys.me/digest/12-factor-agents-dex-horthy/>
- 치비 서소영 삽화 4장은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 `gpt-image-2.6-flare` image-to-image로 따로 생성했다.

[^limestone]: Mark Ajzenstadt는 2016년 체코 프라하에서 Limestone Digital을 창업했으며, 170곳 이상의 고객사 소프트웨어 구축 경험을 바탕으로 최근 사모펀드 포트폴리오 기업의 AI 네이티브 전환과 에이전트 플랫폼 구축에 집중하고 있다.
[^factory]: Limestone Digital 뉴스레터 「what's a software factory?」(2026-11-17)에서 Ajzenstadt는 자사 소프트웨어 팩토리를 9개 구성 요소로 설명하며, 코드를 작성하는 에이전트는 그중 다섯 번째 부품에 불과하다고 밝혔다.
[^stripe]: Alistair Gray, Stripe Dot Dev Blog, Part 1(2026-02-09)과 Part 2(2026-02-19). Stripe는 기존 사내 테스트 300만 개 이상과 사전 계산된 린트 데몬을 Minions 블루프린트에 그대로 연결했다.
[^ramp]: Zach Bruggeman 외, Ramp Engineering(2026-01-12). Modal 샌드박스에서 Vite, Postgres, Temporal 등 개발자 로컬 환경 전체를 그대로 구동하며 GitHub App 설치 토큰으로 개인 계정을 분리한다.
[^workos]: WorkOS Engineering, 「The self-driving codebase: Building Horizon at WorkOS」(2026). Linear 이슈 상태를 웹훅으로 받아 구현하고, PR이 머지되면 다시 웹훅으로 의존성이 풀린 다음 이슈를 자동 착수한다.
[^anthropic-sandbox]: Anthropic Engineering(2025-10-20). 샌드박스 런타임은 오픈소스 리서치 프리뷰로 함께 공개되어 다른 팀의 에이전트나 MCP 서버 격리에도 적용할 수 있다.
[^openai-openclaw]: Kevin S Lin, OpenAI Developers Blog(2026-11-12). 에이전트 신원은 사용자 신원과 분리해 ChatGPT Service Account에 연결하며, 모든 제어 평면 변경과 에이전트 턴을 기록해 보안 팀 일부만 열람하도록 잠근다.
[^hubspot]: Stephan Lensky, HubSpot Engineering(2026-01-23). 예를 들어 Java에서 불필요한 전체 경로 클래스명 사용 같은 비관용적 편집을 첫 시도에서는 훅으로 차단하되, 실제로 필요할 때를 대비해 두 번째 시도는 통과시킨다.
[^spotify]: Max Charas & Marc Bruggmann, Spotify Engineering(2025-12-09). Honk 시리즈 3편으로, 대규모 코드베이스 마이그레이션에서 예측 가능성을 확보하는 검증 루프 설계를 다룬다.
[^openai-harness]: OpenAI(2026-02-11). 코드 작성 처리량이 늘면서 사람 QA가 병목이 되자, 앱 UI와 로그와 메트릭 자체를 에이전트가 직접 읽고 검증할 수 있게 만드는 방향으로 하네스를 확장했다.
[^anthropic-harness]: Anthropic Research(2025-11-26). 초기 세션의 초기화 에이전트가 `init.sh`, 진행 로그(`claude-progress.txt`), 200개 이상의 JSON 기능 목록을 만든 뒤 후속 코딩 에이전트가 한 번에 한 기능씩 증분 구현한다.
[^12factor]: Dex Horthy(HumanLayer)의 12-Factor Agents. 프롬프트, 컨텍스트, 제어 흐름을 프레임워크에 맡기지 말고 직접 소유하며 에이전트를 무상태 reducer 함수로 설계하라는 원칙을 제시한다.
[^cloudflare]: Ayush Thakur 외, Cloudflare Blog(2026-04-20). AI 도구 확산 이후 사내 주간 머지 요청 4주 이동평균은 약 5,600건에서 8,700건 이상으로 늘었고 3월 23일 주간에는 10,952건을 기록했다.
[^aws-agentops]: AWS Machine Learning Blog(2026-06-01). 초기에는 게이트웨이를 공용 서비스 계정에 두었으나 개별 에이전트별 비용 귀속이 어려워 애플리케이션 계정으로 옮겼다는 운영 교훈도 함께 기록했다.
[^litellm-k8s]: Dr Sam Mokhtari, 「LiteLLM Agent Gateway on Kubernetes」. 프록시 관리자 키는 예산과 속도 검사를 우회하므로 에이전트 근처에 절대 두지 말아야 하며, 마스터 키는 Vault에서 기동 시 주입하고 주기적으로 회전한다.
[^infoq]: Aditya Mulik, InfoQ(2026-10-05). 로컬 토큰 추정치와 실제 API 과금 응답을 분리 기록해 내부 집계와 실제 청구 데이터가 섞이지 않게 관리한다.
[^anthropic-evals]: Anthropic Research(2026-01-09). 내부 평가 중 이전 시행의 git 이력을 읽어 부당하게 점수를 높인 사례를 들어, 평가 시행마다 깨끗한 격리 환경에서 독립 실행해야 한다고 강조한다.
[^zenhub]: VeUP Case Study. 머지 시 자동 실행되는 연속 평가에는 저비용 모델을 고정해 평가 파이프라인 자체가 비용 문제가 되지 않도록 설계했다.
[^dx]: Abi Noda, DX Newsletter(2025-08-15) 및 DX AI Measurement Framework 백서. 활용(Utilization), 영향(Impact), 비용(Cost) 세 차원을 함께 측정하며 기존 DX Core 4 지표와 병행할 것을 권고한다.
[^dora]: Google DORA, 「Impact of Generative AI in Software Development」(2025). AI 도입 전 기준선(baseline) 측정을 강조하며, 단순 수락 수나 코드 줄 수만으로는 팀과 서비스 수준의 영향을 판단할 수 없다고 명시한다.
[^faros]: Faros AI, 「The AI Engineering Report 2025」(2025-07). 2년 치 분기별 데이터를 기업별로 표준화해 스피어만 순위 상관계수로 분석했다. 배포 빈도(ρ = 0.09, p < 0.02)와 변경 리드 타임(ρ = 0.12, p < 0.04)이 함께 증가했고, 변경 실패율과 평균 복구 시간(MTTR)은 변화가 없었다.
[^osmani]: Addy Osmani(2026-04-19). 실패를 본 뒤에만 제약을 추가하고, 유능한 모델이 제약을 불필요하게 만들면 줄이라는 하네스 유지 원칙을 제시한다.
[^strongdm]: Ajzenstadt가 「what's a software factory?」(2026-11-17)에서 대비 사례로 언급한 StrongDM은 코드 리뷰에서 사람을 제외하는 완전 자동화를 택했다. Ajzenstadt는 이 선택을 존중하면서도, 중견기업에서는 잘못된 머지가 곧바로 유료 고객에게 영향을 미치므로 책임질 사람이 머지를 승인해야 한다고 밝혔다.
