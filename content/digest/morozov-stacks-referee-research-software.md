---
title: "Evgeny Morozov의 자체 연구 소프트웨어 Stacks와 The Referee: 400페이지 에세이를 만든 스펙과 UI"
date: 2026-12-06T22:00:00+09:00
tags: ["UI 설계", "AI UX", "시각화", "검색", "지식 노동"]
categories: ["에이전트와 코딩"]
subjects: ["AI와 UI 디자인"]
summary: "기술 비평가 예브게니 모로조프가 400페이지, 각주 1,800개 이상의 에세이를 쓰려고 2년간 연구 소프트웨어 생태계 Stacks와 The Referee를 직접 만들었다. X 스레드와 22장의 실제 화면으로 이 소프트웨어의 아키텍처, 핵심 기능, 고밀도 다크 UI 설계를 정리한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/01-stacks-citation-universe.jpg"
  alt: "Stacks의 Citation Universe 극좌표 인용 지도 화면. 중앙에 로버트 브레너(71편)를 두고, 1972년부터 2025년까지 인용한 1,367명 중 상위 60명을 인용 횟수, 텍스트 확산도, 최초 인용 연도, 인용 깊이 네 가지 변수로 시각화했다."
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/01-stacks-citation-universe.jpg"
---

## 3줄 요약

1. 기술 비평가 예브게니 모로조프(Evgeny Morozov)가 X 스레드에 자체 연구 소프트웨어의 실제 화면 22장을 공개했다. 각주 1,800개 이상, 400페이지 분량의 다국어 에세이 <em>Max Weber in Silicon Valley?</em>를 쓰려고 지난 2년간 직접 개발한 도구다.
2. 이 시스템은 세 구성요소가 서로 연동하는 구조다. 소장 원문을 중심으로 인용 우주와 논지 변화를 추적하는 `Stacks`, 외부 학술 DB에서 인용을 대규모로 수집해 2차 문헌을 교차 발굴하는 `The Referee`, 심층 보고서를 생성하는 `the-analyst`가 역할을 분담한다.
3. 모로조프는 인용 추출, 깊이 등급화, 누락 검증 같은 기계적 작업을 AI에게 맡기고, 그 비용과 불완전성은 화면에 그대로 드러내도록 설계했다. 덕분에 인간 연구자는 수백 편의 원문을 대상으로 가설을 빠르게 기각하고 더 깊은 해석에 집중할 수 있다.

## 배경과 3단 소프트웨어 생태계

독자들이 400페이지 분량에 각주 1,800개 이상이 달린 다국어 에세이[^essay]를 어떻게 썼는지 묻자, 모로조프는 2026년 12월 6일 7개 게시물로 이어진 X 스레드와 22장의 스크린샷으로 작업 환경을 공개했다. 그는 가설을 빠르게 기각하고 방대한 인용 패턴을 분석하려고 지난 2년간 직접 만든 맞춤형 소프트웨어가 없었다면 불가능한 작업이었다고 밝혔다.

[^essay]: <em>Max Weber in Silicon Valley?</em>는 *The Ideas Letter*에 실린 장문 비평 에세이(2026년 12월 3일 PDF판 공개)로, 딜런 라일리(Dylan Riley)와 로버트 브레너(Robert Brenner)의 '정치적 자본주의(political capitalism)' 논제를 다룬다.

모로조프가 이번 에세이에서 다룬 1차 코퍼스만 해도 UCLA 경제사학자 로버트 브레너의 글 77편과 사회학자 딜런 라일리의 글 96편(인터뷰와 블로그 글 포함)에 달한다. 여기에 조반니 아리기(Giovanni Arrighi), 리처드 라흐만(Richard Lachmann), 페리 앤더슨(Perry Anderson), 엘렌 메익신스 우드(Ellen Meiksins Wood) 같은 논쟁 상대의 문헌까지 함께 올려 비교했다. 주요 저작은 이미 직접 읽었지만, 덜 알려진 글과 인터뷰 속에 결정적인 뉘앙스가 숨어 있어 대규모 교차 탐색 도구가 필요했다고 설명했다.

22장의 화면 속 상단 경로, 교차 링크, 실행기 드롭다운을 종합하면 모로조프의 환경은 단일 앱이 아닌, 세 구성요소가 역할을 분담하는 생태계다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 274" role="img" aria-label="Stacks, The Referee, the-analyst로 구성된 예브게니 모로조프의 3단 연구 소프트웨어 아키텍처" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="274" fill="var(--bg-2)"/>
  <rect x="20" y="20" width="210" height="162" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="49" font-family="var(--mono)" font-size="14" font-weight="700" fill="var(--ink)">Stacks</text>
  <text x="34" y="70" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">소장 원문 기반 워크벤치</text>
  <text x="34" y="96" font-family="var(--sans)" font-size="13" fill="var(--ink)">전문 검색과 번들 조립</text>
  <text x="34" y="118" font-family="var(--sans)" font-size="13" fill="var(--ink)">저자 논지 변화 추적</text>
  <text x="34" y="140" font-family="var(--sans)" font-size="13" fill="var(--ink)">인용 우주와 공유 우주</text>
  <text x="34" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink)">코호트 가설 검증</text>
  <rect x="258" y="20" width="204" height="162" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="272" y="49" font-family="var(--mono)" font-size="14" font-weight="700" fill="var(--accent)">The Referee</text>
  <text x="272" y="70" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">외부 학술 인용 수집기</text>
  <text x="272" y="96" font-family="var(--sans)" font-size="13" fill="var(--ink)">저작과 피인용 수집</text>
  <text x="272" y="118" font-family="var(--sans)" font-size="13" fill="var(--ink)">다중 사상가 교차 분석</text>
  <text x="272" y="140" font-family="var(--sans)" font-size="13" fill="var(--ink)">교량 논문 히트맵</text>
  <text x="272" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink)">다국어 판본 검증</text>
  <rect x="490" y="20" width="210" height="162" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="504" y="49" font-family="var(--mono)" font-size="14" font-weight="700" fill="var(--ink)">the-analyst</text>
  <text x="504" y="70" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">AI 분석과 검증 파이프라인</text>
  <text x="504" y="96" font-family="var(--sans)" font-size="13" fill="var(--ink)">인용 깊이 4단계 채점</text>
  <text x="504" y="118" font-family="var(--sans)" font-size="13" fill="var(--ink)">memo lane 경량 메모</text>
  <text x="504" y="140" font-family="var(--sans)" font-size="13" fill="var(--ink)">심층 자료집 PDF 생성</text>
  <text x="504" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink)">연구 질문별 트리아지</text>
  <line x1="230" y1="88" x2="254" y2="88" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="258" y1="112" x2="234" y2="112" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="462" y1="100" x2="486" y2="100" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="20" y="208" width="680" height="46" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="236" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">인간 연구자: strike/keep 큐레이션, 원문 PDF 쪽수 대조, 가설 기각, 에세이 집필</text>
  <line x1="125" y1="182" x2="125" y2="204" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="360" y1="182" x2="360" y2="204" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="595" y1="182" x2="595" y2="204" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 486" role="img" aria-label="Stacks, The Referee, the-analyst 3단 연구 소프트웨어 아키텍처 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="486" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="290" height="102" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="45" font-size="15"><tspan font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--ink)">Stacks</tspan><tspan dx="8" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">소장 원문 워크벤치</tspan></text>
  <text x="28" y="72" font-family="var(--sans)" font-size="15" fill="var(--ink)">전문 검색, 번들 조립, 논지 추적</text>
  <text x="28" y="99" font-family="var(--sans)" font-size="15" fill="var(--ink)">인용 우주, 공유 우주, 코호트 검증</text>
  <line x1="146" y1="118" x2="146" y2="138" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <line x1="176" y1="142" x2="176" y2="122" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="142" width="290" height="102" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="171" font-size="15"><tspan font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--accent)">The Referee</tspan><tspan dx="8" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">외부 인용 수집기</tspan></text>
  <text x="28" y="198" font-family="var(--sans)" font-size="15" fill="var(--ink)">외부 저작과 피인용 19,000건 수집</text>
  <text x="28" y="225" font-family="var(--sans)" font-size="15" fill="var(--ink)">다중 사상가 교차, 교량 논문 탐색</text>
  <line x1="161" y1="244" x2="161" y2="264" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="268" width="290" height="102" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="28" y="297" font-size="15"><tspan font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--ink)">the-analyst</tspan><tspan dx="8" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">AI 분석 실행기</tspan></text>
  <text x="28" y="324" font-family="var(--sans)" font-size="15" fill="var(--ink)">인용 깊이 채점, memo lane 메모</text>
  <text x="28" y="351" font-family="var(--sans)" font-size="15" fill="var(--ink)">심층 자료집 PDF, 연구 질문 선별</text>
  <path d="M 306 67 H 326 M 306 193 H 326 M 306 319 H 326" fill="none" stroke="var(--ink-2)" stroke-width="1.5"/>
  <line x1="326" y1="67" x2="326" y2="390" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="394" width="318" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="423" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">인간 연구자의 해석과 검증</text>
  <text x="28" y="451" font-family="var(--sans)" font-size="15" fill="var(--ink)">큐레이션, PDF 대조, 가설 기각, 집필</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">스크린샷 22장에서 확인되는 3단 연구 생태계 연동 구조.</figcaption>
</figure>

화면 상단에 `OUTWARD FROM THE TEXTS WE HOLD`라는 부제를 단 `Stacks`는 연구자가 손수 확보한 PDF와 텍스트를 출발점으로 삼아 내부 인용망과 논지 변천을 추적한다. 반대로 `The Referee`는 외부 학술 DB에서 특정 사상가의 저작과 그 저작을 인용한 논문들을 수집해 2차 문헌을 역추적한다. `Stacks` 상단에는 `Referee thinker: 1080`, `Push to the Referee`, `the Referee knows 157 works, 42 of them held` 같은 표시가 있어 양쪽의 보유 현황을 확인하고 바로 동기화할 수 있다. 여기에 `the-analyst`와 경량 경로 `memo lane`이 AI 분석 백엔드로 붙어 사상가 쌍별 보고서와 심층 자료집(dossier)을 생성한다.

| 도구 | 출발 데이터 | 핵심 역할 | 화면 연동 표지 |
|---|---|---|---|
| Stacks | 로컬 소장 원문(PDF, 기사, 책, 인터뷰) | 전문 검색, 번들 조립, 논지 추적, 인용 우주, 코호트 검증 | Push to the Referee, Referee 보유 열, Held 링크 |
| Referee | 외부 학술 DB 및 구글 스칼라([GS]) 수집 자료 | 사상가 전체 저작 수집, 다중 엔티티 교차 분석, 교량 논문 발굴 | 170/171 WORKS HARVESTED 99%, Watching (Quarterly), In DB 필터 |
| Analyst | Stacks와 The Referee가 추린 사상가 쌍과 원장 | the-analyst와 memo lane으로 인용 깊이 평가, 경량 메모, 심층 자료집 PDF 생성 | Executor 선택기, 건별 API 비용(0.56달러부터 2.69달러), 예산 상한 60달러 |

## Stacks: 소장 원문 서재, 논지 추적, 인용 우주

### 1. 3단 서재 워크스페이스와 각주 단위 번들 조립

![Stacks의 3단 서재 및 전문 검색 화면. 좌측에 저자, 연도 히스토그램, 출판처 필터가, 중앙에 브레너 관련 검색 결과 95편이, 우측에 Footnote 80 번들 조립 패널이 있다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/02-stacks-search-bundles.jpg)
*Stacks 3단 검색 워크스페이스: 좌측 패싯 필터와 연도 히스토그램, 중앙 전문 검색(결과 95편), 우측 각주별 문헌 번들 조립기. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533030402531358)*

`Stacks`의 기본 서재 화면은 고밀도 3단 데스크톱 레이아웃을 따른다. 상단 글로벌 바에는 `Search`, `Brief (114)`, `Drafts`, 저자 한정 검색창(`in works by brenner...`)이 있고, 이어서 `+ desk`, `Advanced`, `Go to (⌘K)`, `Think-tank inquiry`, `Pile (2841)`, `Activity`가 한 줄로 늘어선다. 검색 범위는 대상(`full text`, `metadata`, `authors`)과 자료 종류(`primary`, `analyses`, `conversations`, `press`, `all`)로 좁힐 수 있다.

좌측 사이드바에는 저자 체크박스, 연도 분포 히스토그램(`1972-2026`), 출판처(`New Left Review`, `Verso` 등), 저장된 필터 뷰, 자주 찾는 저자와 핵심 개념 목록이 모여 있다. 기간을 좁히고 싶을 때는 히스토그램을 드래그하거나 Shift 클릭하면 된다. 저장된 필터 뷰를 활용하면 `brenner but not by him 74`처럼 브레너 본인이 쓴 글을 빼고 브레너를 다룬 문헌만 따로 추릴 수도 있다.

오른쪽 사이드바는 글쓰기와 직결된 **번들(Bundle)** 작업대다. 모로조프는 문헌을 단순 폴더에 보관하는 대신 `Bundle Footnote 80`처럼 특정 각주나 쟁점 단위로 22편짜리 문헌 묶음을 조립한다(화면 기준으로 번들 198개를 운용 중이다). 하단 상세 창에서는 번들 안의 글을 역할별로 묶어 정리하고(`1 The citing text`, `2 What footnote 80 cites`, `3 The monopoly-stage theory criticised...`), 원본이 갱신되어 번들이 오래되면 `stale (rebuild)` 경고를 띄운다. 아직 확보하지 못한 문헌의 조달 현황(`Wanted: 4 (4 must), 2 arrived, 2 being fetched, 4 not found`)까지 한 패널에서 관리한다.

### 2. 저자 지성사 프로파일과 입장 변화 추적

![Stacks 저자 프로파일 상단. 로버트 브레너의 소장 저작 62편에서 추출한 Defines, Criticizes, Builds on, Answers 항목과 58개 논쟁 주제의 연도별 입장 변화가 정리되어 있다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/03-stacks-author-debates.jpg)
*저자 프로파일 상단: 브레너 소장 저작 62편에서 추출한 개념 정의, 비판 대상, 계승 대상, 58개 논쟁 주제의 연대기적 변화. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533030402531358)*

특정 사상가의 프로필 페이지로 들어가면 지성사 지도가 나타난다. AI가 그 저자의 소장 원문 전체(브레너는 분석 완료 62편)를 읽고 구조화한 결과다.

- **관계 태그 요약**: 저자가 직접 정의한 개념(`Defines 47`)에는 `rate of profit 19`, `long downturn 16`, `social-property relations 15`가 있다. 비판한 사상가(`Criticizes 217`)는 폴 스위지 9건, 애덤 스미스 9건, 앨런 그린스펀 8건이고, 논지를 이어받은 선행자(`Builds on 137`)는 마르크스 14건, 로자 룩셈부르크 6건이다. 직접 응수한 상대(`Answers`)로는 스위지, 모리스 돕, 피케티 등이 꼽힌다.
- **논쟁과 입장 변화(`Debates`)**: 62편에서 뽑은 301개 입장을 58개 논쟁 주제로 통합한 뒤, 연구자가 따로 모아 둔 자체 분석과 대화 404건에 담긴 주장 1,191개와 다시 대조한다(`re-examined against 1,191 of 1,191 claims`). 각 항목에는 `developed`나 `sharpened 12-03` 같은 갱신 배지와 연도 목록(`1976 1982 2001 2007`)이 달린다.

![Stacks 저자 프로파일 하단. 입장이 이동한 네 가지 지점, CITES 종합 에세이와 6편의 메모, 역인용 확인, 누적 비용 33.04달러, 그리고 제3자 주장을 원문과 대조하는 Re-read a claim 입력창이 보인다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/04-stacks-author-cites.jpg)
*저자 프로파일 하단: 입장 이동 요약, CITES 에세이와 메모, 누적 분석 비용(33.04달러), 제3자 인용 검증기(Re-read a claim about Brenner). 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533030402531358)*

스크롤을 내리면 `Where the position moved` 절이 이어진다. 이 절에는 입장이 바뀐 사례가 원문 연도와 함께 정리되어 있다. 가령 브레너는 자본주의의 핵심 정의를 '자유 임노동'에서 '사회적 소유관계가 강제하는 시장 의존'으로 수정했고(`1977 → 1999`), 민주당 후보 지지 전략을 바꿨으며(`1984-93 → 2004`), 바이든 산업정책에 대한 평가도 달라졌다(`2022 → 2026`).

하단 `CITES` 블록에는 8,740건의 인용을 종합한 에세이(`Sol Pro`, 0.44달러, 15개 판본), 주제별 인용 메모 6편, 피인용자가 거꾸로 브레너를 인용했는지 추적하는 `Cited back?` 행, 누적 분석 비용(`75 of 81 held texts read`, 33.04달러, `read the rest (6)`)이 모인다. 맨 아래 **`Re-read a claim about Brenner`** 입력창은 검증 도구다. 여기에 제3자가 브레너를 인용하거나 해석한 문장을 입력하거나 책 페이지 스크린샷을 Ctrl+V로 붙여 넣으면, 도구가 소장 원문에서 해당 각주와 구절을 찾아내 브레너 자신의 텍스트와 맞대어 검증한다.

### 3. 인용 우주(Citation Universe), 인물 깊이 표, 원장 서랍

![Stacks의 Citation Universe 극좌표 차트와 우측에 열린 애덤 스미스 Citation Ledger 서랍. 좌측 방사형 그래프에서 인물을 클릭하면 우측에 중요도별 피인용 저작, 등급 근거 구절, PDF 쪽수 링크가 즉시 나타난다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/05-stacks-universe-ledger.jpg)
*Citation Universe와 우측 Citation Ledger 동시 표시: 애덤 스미스(57건, 9편)의 인용 등급 근거와 PDF 페이지 직행 링크. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533035616116739)*

`Citation Universe`는 모로조프 소프트웨어의 핵심 분석 모듈이다. 인용 횟수만 세는 데 그치지 않고 다섯 가지 조건을 조합해 필터링한다.

- **문헌 유형**: `articles 32`, `chapters 14`, `books 6`, `magazine 22`, `interviews 4`, `podcasts 3`
- **인용 출현 지점**: `in the text 1,351`, `footnotes 4,387`, `endnotes 3,002`. 참고문헌 목록에만 올라간 `reference list 94`는 기본으로 제외한다.
- **인용 방식**: `explicit 439`, `parenthetical 2,009`, 저자명을 밝히지 않은 `not named 1,803`
- **자기 인용 제외**: `Self-citations` 토글
- **저자 검증 엄격도**: `Author check: Strict`

메인 `Universe` 뷰(본문 상단 커버와 위 이미지 좌측)는 **극좌표 방사형 버블 차트**다. 중심에 브레너(스코프 대상 71편)를 두고 네 가지 변수를 한 평면에 동시에 인코딩한다.

- **원의 면적**: 총 인용 건수(예: 카를 마르크스 182회, 마이클 만 167회).
- **중심에서의 거리(반지름)**: 인용이 나온 텍스트 편수. 중심에 인접할수록 여러 글에서 꾸준히 인용된 인물이다.
- **각도(12시 방향에서 시계 방향)**: 브레너가 그 인물을 처음 인용한 연도. 1972년부터 2006년까지 순서대로 배열된다.
- **원의 색상 명도**: 해당 인물 저작 중 가장 깊은 인용 등급(밝은 하늘색 `Central`에서 짙은 회청색 `Passing`까지).

어느 원이든 클릭하면 오른쪽에서 **`Citation Ledger`(인용 원장)** 서랍이 나타난다. 위 화면에서 애덤 스미스(57건, 14곳, 9편)를 고른 사례를 보자. AI가 『국부론』에 `Central` 등급을 부여한 사유를 요약해 놓았고, 그 아래에 `Why this rank` 근거 인용구 2개와 원문 파일로 직행하는 `PDF p. 37 ↗` 링크가 함께 붙어 있다. 폴 스위지 원장 화면에서는 각주 텍스트 발췌 하단에 `more context`와 `explain this citation` 버튼까지 붙어 있어, 거시적 인용 지도와 미시적 각주 원문을 한 화면에서 대조할 수 있다.

![Stacks의 People 탭. 피인용 저작 2,742편 중 2,473편을 Central, Substantive, Supporting, Passing 네 등급으로 평가한 요약과 인물별 인용 역할 태그(builds-on, criticizes, ally 등)를 표로 보여준다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/13-stacks-people-engagement.jpg)
*People 탭: 2,473편의 피인용 저작에 매긴 인용 깊이 등급 요약과 인물별 인용 역할 태그(builds-on, criticizes, ally, evidence). 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533045451698184)*

이 인용 지도가 따르는 기준은 **인용 깊이(`Source engagement`)** 모델이다. `People` 탭을 열면 AI가 피인용 저작 2,742편 중 2,473편의 문맥을 판독해 매긴 `Central(20)`, `Substantive(197)`, `Supporting(1,515)`, `Passing mention(741)` 분포가 상단에 요약된다. 아래 표에서는 인물마다 브레너가 그 저작을 어떻게 활용했는지를 짧은 단락으로 설명하고, `How cited` 열에 `builds-on`, `criticizes`, `ally`, `evidence`, `comparison`, `subject` 같은 인용 역할 태그를 건수별로 붙인다.

### 4. 공유 인용 우주(Shared Citation Universe)와 반원 분할 비교

![브레너와 라흐만의 공유 인용 우주 전체 화면. 좌측에 브레너의 인용에만 나오는 인물 목록, 우측에 라흐만의 인용에만 나오는 인물 목록이 있고 중앙에 공통 인용 60명을 비율 축으로 배치했다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/06-stacks-shared-universe.jpg)
*공유 인용 우주(Brenner ∩ Lachmann): 좌우 단독 인용 목록과 중앙 공통 인용 60명의 비율 분포. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533035616116739)*

모로조프가 스레드에서 특히 유용하다고 강조한 기능이 두 사상가의 <strong>공유 인용 우주(<code>Compare with...</code>)</strong>다. 로버트 브레너(스코프 71편)와 리처드 라흐만(스코프 83편)을 겹쳐 놓으면 상단에 자카드 유사도(`Jaccard: persons 6.5%, works 1.2%`)와 상호 인용 비대칭이 즉시 계산된다. 실제로 라흐만은 16편에 걸쳐 브레너를 123회 인용한 데 반해, 브레너가 라흐만을 언급한 경우는 단 1편 1회에 그친다.

화면 좌측에는 브레너의 인용에만 나오는 상위 인물(발레리 펄, 앤드루 글린, 케네스 포메란츠 등), 우측에는 라흐만의 인용에만 나오는 상위 인물(찰스 틸리, 조반니 아리기 등)이 세로로 정렬된다. 그리고 중앙 캔버스에는 두 사람이 공통으로 인용하는 163명 중 상위 60명이 표시된다.

![공유 인용 우주 확대 화면. 각 원이 좌우 반원으로 구분되어 왼쪽은 브레너의 인용 깊이, 오른쪽은 라흐만의 인용 깊이를 서로 다른 명도로 보여준다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/07-stacks-shared-detail.jpg)
*공유 인용 우주 확대 컷: 좌우 반원 분할(split-circle)로 두 사상가 사이의 인용 깊이 비대칭을 한 도형에 담았다. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533035616116739)*

확대 화면을 보면 이 시각화의 구조가 분명하게 드러난다. 가로 스케일은 `10× ← 3× ← equal → 3× → 10×`로 이어지는 로그 비율이다. 왼쪽에 놓일수록 브레너가, 오른쪽에 놓일수록 라흐만이 상대적으로 더 자주 인용한 인물이라는 뜻이다. 원의 면적은 두 사람의 인용 횟수 중 <strong>작은 값(min)</strong>에 비례한다. 두 사상가 가운데 한쪽만 유독 많이 인용한 인물이 교집합 차트에서 과도하게 부각되는 왜곡을 막기 위해서다.

여기에 각 원을 세로선으로 **좌우 반원**으로 구분해, 왼쪽 반원은 브레너의 인용 깊이, 오른쪽 반원은 라흐만의 인용 깊이를 색 명도로 표현한다. 가령 애덤 스미스(브레너 57회, 라흐만 7회), 카를 마르크스(182회, 27회), 모리스 돕(44회, 24회), 폴 스위지(30회, 14회)는 왼쪽 반원이 밝은 하늘색(`Central`)인 반면 오른쪽 반원은 어둡다. 반대로 이매뉴얼 월러스틴(42회, 131회)은 양쪽 반원이 모두 밝고, 라흐만이 세 배 이상 자주 인용해 가로축 오른쪽에 표시된다. 하단에는 공통 인용 인물과 공통 인용 저작 표(`Shared persons`, `Shared works`)가 이어지며 클릭 시 양쪽 원장 서랍과 연동된다.

### 5. 시계열과 학파 코호트 가설 검증

![Stacks의 Timeline 탭. 상단에 브레너 저작의 연도별 총 인용 막대 그래프가, 하단에 상위 12명 인용 인물의 연도별 스몰 멀티플스 막대가 동일 시간축으로 정렬되어 있다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/08-stacks-timeline.jpg)
*Timeline 탭: 연도별 총 인용(2003년 2,919건, 2006년 1,016건)과 상위 12인의 연도별 등장 패턴. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533045451698184)*

`Timeline` 탭은 사상가의 지적 관심사가 연대기적으로 어떻게 변해 왔는지 보여준다. 먼저 상단 막대 그래프로 브레너 저작의 연도별 전체 인용 추이를 확인할 수 있다. 대작 *Merchants and Revolution*이 나온 2003년에는 2,919건, 2006년에는 1,016건으로 급증한다. 하단에는 인용 깊이 기준 상위 12명의 스몰 멀티플스(small multiples) 행을 1972년부터 2025년까지 동일한 시간축과 동일한 높이 스케일(최대 122건)로 정렬했다. 발레리 펄은 2003년 한 해에 122건이 집중되어 있다. 케네스 포메란츠와 필립 황은 2002년 '대분기(Great Divergence)' 논쟁 시기에, 미셸 아글리에타는 1991년 조절이론 비판 시기에 두드러진다. 이 시기별 분포가 한눈에 읽힌다.

![Stacks의 Cohorts 탭. 조절학파 가설을 검증하기 위해 AI가 추린 49명 중 연구자가 strike/keep으로 대상을 거르고, memo lane과 the-analyst 실행기별 비용과 PDF 보고서를 관리하는 표다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/09-stacks-cohorts.jpg)
*Cohorts 탭: 학파 가설 검증, strike/keep 인간 큐레이션, 실행기 선택(memo lane / the-analyst), 비용과 예산 상한 관리. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533045451698184)*

`Cohorts` 탭은 연구 가설을 체계적으로 검증하는 파이프라인 작업대다. 가령 `"Brenner and the regulation school"`(브레너와 프랑스 조절학파)라는 주제를 입력하면, AI 모델(`Fable` 및 `claude`, 3,500단어 계획)이 학파 구성원 후보를 제안한다. 이 후보를 `The Referee`의 학파 DB(`Regulation School`, 36명)와 대조해 `founder`, `member`, `associate` 등급을 부여한다.

연구자는 학파 외부 인물(`outside cohort school`)로 잡힌 데이비드 하비, 토머스 와이스코프, 새뮤얼 볼스 등에 `strike` 버튼을 눌러 취소선으로 분석 대상에서 제외한다(언제든 `keep`으로 복구할 수 있다). 남은 핵심 인물마다 `accuracy`(인용 정확도)와 `reception`(수용 맥락) 분석 렌즈를 체크한다. 이어서 실행기를 경량 `memo lane`(아글리에타 0.56달러, 알랭 리피에츠 0.61달러)과 심층 `the-analyst`(로베르 부아예 2.69달러) 중에서 고른다. 상단에는 누적 지출과 예상치, 상한(누적 4.29달러, 쌍 분석 예상 9.76달러, 상한 60달러)이 표시되고, 완료된 행에서는 `Short synthesis PDF ↗`, `Full report (reader)`, `Passages PDF ↗`, `Record ↗`를 곧장 열 수 있다.

## The Referee: 외부 인용 수집과 2차 문헌 교차 발굴

모로조프가 스레드 후반부에서 소개한 또 하나의 핵심 과제는 외부 학술 문헌 속에서 결정적인 <strong>2차 문헌(secondary literature)</strong>을 찾는 일이다. 브레너, 월러스틴, 아리기, 하비, 페리 앤더슨은 서로 다른 전통의 사상가 다섯 명이다. 이들의 저작을 **동시에** 가장 많이 인용한 논문을 찾는 작업은 기존 학술 검색 엔진으로는 거의 수작업에 의존해야 했다. 모로조프의 `The Referee`는 이 문제를 수십 초 만에 해결한다.

![The Referee의 Cross-Entity Citation Analysis 대상 선택 화면. 브레너의 19,187건 인용을 기준으로 공통 인용 사상가 6,377명, 학파 418개, Journal Atlas, 저널 1,213종 중에서 교차 비교 대상을 고른다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/10-referee-cross-selector.jpg)
*The Referee 교차 분석 선택 화면: 사상가(6,377명), 학파(418개), Journal Atlas(학문 분과와 전통 트리), 개별 저널(1,213종) 조합. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533050417729909)*

`The Referee`의 로버트 브레너 프로필 상단에는 `170/171 WORKS HARVESTED 99%`, `19,187/18,079 CITATIONS 106%`, `Watching (Quarterly) +143` 같은 수집 지표와 `Verification OK`, `Upkeep` 상태 탭이 표시된다. `Cross-Analysis` 탭에서는 비교 대상을 사상가 개인(`Thinkers with shared citations 6377`)에 한정하지 않는다. 하위 폴더를 포함한 <strong>학파(<code>Schools of thought 418</code>)</strong>, 학문 분과와 지적 전통을 계층 트리로 엮은 **`Journal Atlas`**, <strong>개별 저널(<code>Journals 1213</code>)</strong>까지 조합해 교차 질의를 실행한다. `Journal Atlas`에서는 해당 노드 단독(`own`)이나 하위 트리 전체(`cone`)를 선택할 수 있다. 저널 목록 상단에 한국어 학술지 `국제지역연구(30편)`와 `21세기정치학회보(7편)`까지 잡혀 있을 만큼 수집 범위가 다국어에 걸쳐 있다.

![The Referee의 다섯 사상가 교차 분석 Coverage Matrix 화면. 교량 논문 20,000편 중 다섯 명 모두를 인용한 340편을 컬러 히트맵으로 정렬하고, 행을 펼치면 사상가별 피인용 저작 목록 카드가 나타난다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/11-referee-coverage-matrix.jpg)
*The Referee Coverage Matrix: 다섯 명 전원 인용 교량 논문 340편의 컬러 히트맵과 행 펼침 시 사상가별 피인용 저작 카드. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533055127966005)*

브레너(비교 대상 90편), 월러스틴(541편), 아리기(226편), 하비(599편), 앤더슨(151편), 다섯 사상가를 동시에 선택하면 시스템은 **26초 만에 교량 논문(`BRIDGING PAPERS`) 20,000편**을 산출한다[^cap]. 결과는 두 가지 뷰로 탐색한다.

[^cap]: 화면 상단 안내(`ranked set capped at 20,000 rows`)대로 결과 표는 상위 20,000편으로 상한을 두어 표시하고, 바로 아래 `Breadth Distribution` 막대는 전체 일치 분포(5/5 340편, 4/5 2,474편, 3/5 17,188편, 합계 20,002편)를 보여준다.

- **`List View`**: 각 논문 행마다 다섯 사상가에 대한 인용 비율을 5색 누적 미니 막대(`Distribution`)로 보여준다. 그 옆에는 균형도(`Balance %`), 관련도 점수(`Relev.`), 최소 인용 저작 수(`MinW`), 동시 인용 사상가 수(`Think.`), 총 인용 저작 수(`Wrks`), 총 피인용 수(`Cites`), 로컬 DB 보유 여부(`DB`)가 이어진다.
- **`Coverage Matrix` (위 화면)**: 상단에 `Breadth Distribution` 막대로 다섯 명 전원 인용(340편), 네 명 인용(2,474편), 세 명 인용(17,188편)의 분포를 먼저 보여준다. 아래 표는 다섯 사상가를 열로 놓고, 각 논문이 그 사상가의 저작을 몇 편 인용했는지를 색 농도와 숫자로 표시하는 히트맵이다. 행을 펼치면 사상가별 고유 색 테두리를 두른 카드 5장이 나타나고, 그 논문이 정확히 어떤 저작들을 인용했는지 제목 목록이 바로 보인다.

표 위에는 **`Research triage`**(`judge the ranked papers against your research question and auto-park the relevant ones`) 패널과 `Profile Authors (34/50)` 버튼이 있다. AI가 순위권에 오른 수백 편의 교량 논문을 연구자의 현재 질문에 견주어 먼저 선별해 보관한다. 그 논문을 쓴 저자들을 프로파일링하는 단계까지 이어진다.

![The Referee의 Works 탭. 브레너 수집 저작 171편을 Accepted, Uncertain, Rejected로 검증하고 Translations 22건, Variants 1건, Standalone 68건으로 묶어 다국어 판본과 인용 언어를 관리한다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/12-referee-works-verification.jpg)
*The Referee Works 탭: 동명이인 및 오탐 걸러내기(Accepted/Uncertain/Rejected), 번역본과 판본 묶음, 다국어 인용 검증. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533050417729909)*

이 방대한 교차 분석에서 데이터 위생을 맡는 것은 `Works` 탭이다. `All`, `Accepted`, `Uncertain`, `Rejected` 탭으로 동명이인이나 잘못 귀속된 저작을 걸러내고, 동일 저작의 다국어 번역본(`Translations 22`, 예: `Agrarian class structure...` 5개 판본 통합 2,892회 인용)과 변형 판본(`Variants 1`)을 하나로 병합한다. 우측 상단의 `Verify All Languages`와 `Detect All Citation Languages` 버튼은 다국어 2차 문헌을 빠뜨리지 않기 위한 장치다. 실제 교차 분석 결과에도 영어 외에 프랑스어, 스페인어, 독일어, 우크라이나어, 러시아어, 포르투갈어 문헌이 함께 올라온다.

## 22장 화면에서 읽어 낸 UI 디자인 5대 원칙

모로조프의 소프트웨어는 상용 SaaS의 홍보용 대시보드와는 다른 설계 문법을 따른다. 전문 연구자 본인이 2년간 매일 쓰면서 개선한 도구답게, 22장의 스크린샷 전체에 다섯 가지 UI 설계 원칙이 일관되게 적용돼 있다. 설계 의도는 단순한 미관이 아닌 **연구 오류 방지**에 있다.

| 원칙 | 구현 사례 | 연구 효용 |
|---|---|---|
| 1. 의미 색채 | Stacks 파란색 4단계 명도(인용 깊이), The Referee 사상가별 5색 토큰 | 칩, 분포 바, 히트맵 열, 펼침 카드까지 한눈에 동일 인물 추적 |
| 2. 맞춤 시각화 | 4변수 극좌표 Universe, 반원 분할 Shared Universe, 동축 Timeline | 누가 언제 얼마나 깊이 인용했는지를 한 평면에 압축 |
| 3. 점진 드릴다운 | 요약 카드에서 근거 문장, 각주 설명, PDF 쪽수 링크까지 2클릭 이동 | AI 요약의 환각이 의심될 때 화면을 떠나지 않고 원문 검증 |
| 4. 상태와 비용 노출 | 미해결 인용 58건, 1 gap, stale 경고, 건당 0.04에서 2.69달러, 상한 60달러 | 데이터 누락 범위와 API 지출을 감추지 않아 신뢰 한도 통제 |
| 5. 인간 큐레이션 | strike와 keep 취소선, Accepted와 Rejected 판정, Re-read 검증창 | 기계의 전수 수집과 인간의 가설 판정을 조작 단계에서 구분 |

![The Referee List View의 행 펼침 화면. 5색 누적 분포 바가 표시된 교량 논문 행을 펼치면 사상가별 고유 색 테두리 카드 5장이 가로로 배치되어 피인용 저작 전체를 한눈에 보여준다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/14-referee-listview-cards.jpg)
*List View 행 펼침 화면: 상단 칩, 5색 미니 분포 바, 5열 피인용 저작 카드까지 동일한 사상가 색 토큰이 유지된다. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533055127966005)*

먼저 **색채와 맞춤형 시각화**는 고밀도 정보의 인지 부하를 줄이려는 설계다. 배경은 저채도 차콜과 슬레이트 톤으로 낮춰 오래 읽어도 피로가 덜하고, 채도가 있는 색은 오직 데이터 변수에만 배정한다. 위 `List View` 화면처럼 브레너는 보라, 월러스틴은 빨강, 아리기는 노랑, 하비는 초록, 앤더슨은 하늘색이다. 한 번 정한 색은 상단 요약 칩에서 5색 미니 분포 바, `Coverage Matrix` 히트맵 열, 펼친 카드의 상단 테두리까지 그대로 유지된다. 일반 네트워크 그래프는 노드가 60개 이상만 되어도 간선이 얽혀 읽을 수 없는 이른바 헤어볼(hairball)이 된다. 모로조프는 이를 피하려고 간선을 과감히 없애고 극좌표 버블과 좌우 반원 분할 산점도로 재설계했다.

![공유 인용 우주와 우측 폴 스위지 Citation Ledger 서랍이 동시에 열린 화면. 좌측 산점도와 하단 표를 유지한 채 우측 서랍에서 중요도별 저작, 근거 문장, PDF 링크를 즉시 대조한다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/15-stacks-sweezy-ledger.jpg)
*공간을 보존하는 원장 서랍: 좌측 공유 인용 우주와 하단 표를 그대로 둔 채 우측에 폴 스위지의 인용 근거와 각주 원문을 동시에 띄운다. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533040489808333)*

다음으로 **공간을 유지하는 드릴다운과 정직한 상태 노출**이 AI 분석의 신뢰를 뒷받침한다. `Citation Universe`나 `Shared Universe`에서 원을 눌러도 페이지가 전환되지 않고 오른쪽에서 `Citation Ledger` 서랍이 나타나기 때문에, 왼쪽의 거시 지형과 오른쪽의 각주 원문 및 `PDF p. 17 ↗` 링크를 동시에 대조할 수 있다. 모로조프는 일반 소비자용 AI 앱이 "분석 완료" 문구 뒤에 감추기 쉬운 정보도 헤더 하단에 그대로 드러냈다. 미해결 인용 58건, 누락 저작 1건(`1 gap`), 오래된 번들 경고(`stale`), 건별 API 비용(0.04달러에서 2.69달러), 예산 상한(60달러)을 매 화면에서 바로 확인할 수 있다. 학술 작업에서 가장 치명적인 사고는 빠진 자료를 빠진 줄 모르고 단정하는 것이기 때문이다.

![The Referee List View 전체 목록 화면. 상단에 Research triage 패널과 Profile Authors 버튼이 배치되어 있고, 아래 27편의 교량 논문 행마다 5색 Distribution 미니 막대와 균형도, 관련도 지표가 표시된다.](https://img.seosoyoung.eiaserinnys.me/images/morozov-stacks-referee-research-software/16-referee-listview-triage.jpg)
*The Referee List View와 Research triage: 순위권 교량 논문의 5색 인용 분포 막대와 상단 AI 선별 패널. 출처: [@evgenymorozov](https://x.com/evgenymorozov/status/2129533050417729909)*

마지막으로 **인간과 AI의 분업**을 버튼과 워크플로우로 구현했다. 모로조프는 스레드에서 "순수하게 기계적인 작업의 상당 부분을 AI가 맡는다(예: 모든 인용이 빠짐없이 정확히 추출되었는지 검증). 이 작업을 자동화하기 때문에 훨씬 더 넓은 문헌군을 대상으로 더 풍부한 인간의 해석을 발전시킬 수 있다"고 적었다. 실제로 AI가 초안을 생성하면 인간이 직접 걸러 내는 장치(`strike/keep`, `Accepted/Uncertain/Rejected`, `Re-read a claim`, `Research triage`)가 화면마다 핵심 조작 요소로 들어 있다.

## 가장 흥미로운 지점

22장의 화면 가운데 가장 의외였던 요소는 화려한 극좌표 그래프보다는 헤더 구석의 작은 숫자들과 `Cohorts` 표의 `strike` 버튼이었다. AI 도구를 만든다고 하면 흔히 채팅창 하나를 띄워 두고 "이 사상가들의 관계를 요약해 줘"라고 묻는 그림을 떠올린다. 그러나 모로조프가 2년 동안 구축한 인터페이스는 정반대 접근을 택했다. AI에게 해석을 대신 써 달라고 맡기는 대신, 모로조프는 AI를 **지식 노동의 중장비**로 배치했다. 이 중장비는 모든 각주에서 추출 누락을 검증하고, 피인용 저작 2,742편 가운데 2,473편의 맥락을 4단계로 채점하며, 다섯 사상가를 동시에 인용한 교량 논문 20,000편을 26초 만에 히트맵으로 정렬한다.

그 결과 화면에는 AI의 유창한 답변 대신 네 가지가 남았다. 원문 PDF 쪽수로 곧장 이동하는 근거 링크, 미해결 인용 58건에 대한 경고, 건당 0.04달러에서 2.69달러까지 투명하게 표시되는 API 비용, 연구자가 학파 외부 인물을 직접 취소선으로 지워 내는 `strike` 버튼이 그것이다. 숙련된 개인이 AI 시대에 사고 도구를 직접 만들면 채팅창 방식과는 다른 밀도와 책임감을 갖춘 인터페이스가 나올 수 있다. 모로조프의 소프트웨어가 그 실물 증거다.

## 출처

Evgeny Morozov, X 스레드, 2026년 12월 6일

- 원문 스레드: <https://x.com/evgenymorozov/status/2129533030402531358>
- 결과물 에세이(*Max Weber in Silicon Valley?*, *The Ideas Letter*): <https://www.theideasletter.org/essay/max-weber-in-silicon-valley/>
- 결과물 PDF(2026년 12월 3일판): <https://www.theideasletter.org/wp-content/uploads/2026/12/Max_Weber_in_Silicon_Valley_Dec_3.pdf>
