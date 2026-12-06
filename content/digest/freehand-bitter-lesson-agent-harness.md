---
title: "Freehand: The Bitter Lesson Comes to Agent Harnesses"
date: 2026-12-07T00:30:00+09:00
tags: ["논문 리뷰", "하네스", "컨텍스트 관리", "코딩 에이전트", "벤치마크"]
categories: ["에이전트와 코딩"]
subjects: ["하네스와 에이전트 설계"]
summary: "Microsoft Research 등이 발표한 Freehand 논문은 프론티어 모델에게 200단어 런타임 설명, 단일 bash 도구, 편집 가능한 대화 파일(transcript.json)만 주는 실험을 제시한다. 이 설정은 Codex, Claude Code, Gemini CLI 같은 자사 하네스보다 평균 점수가 5.1%p 높고 비용은 49% 낮으며 실행 속도도 더 빠르다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/readme-header-benchmarks.png"
  alt: "GPT-6-astra와 Claude Opus 5.5로 5개 벤치마크를 평가한 Freehand와 주요 하네스의 평균 점수(63.2%), 과제당 비용(3.23달러), 정규화 실행 시간(31.7분) 비교 막대 그래프"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/readme-header-benchmarks.png"
---

## 3줄 요약

1. 2026년 12월, Microsoft Research와 시안교통대, 저장대, 푸단대 공동 연구진이 Freehand 논문(arXiv:2612.02442)을 발표했다. 이 논문은 에이전트 하네스에서 행동 규칙, 전용 도구 묶음, 임계값 자동 압축을 모두 없애고 200단어 런타임 설명, 단일 `bash` 도구, 편집 가능한 `transcript.json`, 턴별 비용 계기판만 남긴 범용 하네스를 제안한다.
2. 5개 영역 벤치마크와 3개 프론티어 모델 계열의 11개 조합에서 Freehand는 Codex, Claude Code, Gemini CLI처럼 모델 제작사가 직접 만든 자사 하네스보다 11개 조합 전부에서 점수가 높았다. 평균 점수는 5.1%p 높았고 과제당 비용은 49% 낮았으며, 통제 재실험에서는 실행 속도도 가장 빨랐다.
3. 하위 체급 모델 3종에서는 자사 하네스가 5.1%p에서 6.7%p까지 더 높은 점수를 기록했다. 약한 모델에게는 '목발'이던 사전 설정이 프론티어 모델에게는 판단을 제약하는 '우리(cage)'가 된다는 가설을 실험으로 입증한 셈이다.

## 왜 에이전트 하네스에 '쓴 교훈'이 찾아왔는가

리처드 서튼(Richard Sutton)이 제시한 '쓴 교훈(The Bitter Lesson)'은 사람이 AI 시스템에 미리 구현해 둔 도메인 지식이 초기에는 성능을 높이지만, 시간이 지나면 계산량과 일반적 학습 방법에 추월된다는 경험 법칙이다. Freehand 논문의 저자들은 이 법칙이 이제 에이전트 하네스(Agent Harness) 영역에 적용된다고 주장한다. 에이전트 하네스는 언어 모델에 대화 맥락을 전달하고, 모델이 요청한 도구를 실행해 관찰 결과를 돌려주는 바깥쪽 제어 루프를 뜻한다. 연구자 Rosinality가 X에서 이 논문을 공유하며 "Bash와 JSON 파일 하나로 충분하다(Bash and a single JSON file is enough)"라고 요약했다. 이 말은 논문의 핵심 구조를 그대로 가리킨다.[^rosinality]

오늘날 널리 쓰이는 코딩 에이전트 하네스 대부분은 모델이 과제를 받아 들기 이전에 실행 방식과 판단 기준을 미리 고정한다. 연구진이 소스 코드와 API 요청 패킷을 직접 감사한 대표 하네스 8종(아래 표는 주요 6종과 Freehand 비교)을 보면, 고정 프롬프트와 도구 스키마로 이루어진 정적 접두사가 매 턴 수천에서 1만 5천 토큰에 이른다. 연구진은 하네스가 모델 대신 미리 내리는 결정을 전략(A1), 실행(A2), 기억(A3) 세 차원으로 분류했다.

| 하네스 | 정적 접두사(토큰) | A1: 대표 행동 규칙 | A2: 기본 도구 수 | A3: 기본 컨텍스트 관리 |
| --- | --- | --- | --- | --- |
| Codex CLI | 약 15.1K | 병렬 배치, `rg` 우선 검색, 테스트 규칙 | 23개 | 컨텍스트 90% 도달 시 자동 요약 |
| Gemini CLI | 약 9.5K | 조사, 전략, 실행, 검증으로 이어지는 수명주기 강제 | 16개 | 임계값 압축과 대용량 출력 마스킹 |
| Claude Code | 약 8.5K | 편집 전 읽기 강제, 전용 도구 우선, 런타임 리마인더 | 22개 | 창 한계 근접 시 자동 요약과 과거 출력 비우기 |
| DeepSeek Harness | 약 6.5K | 병렬 하위 에이전트, 편집 전 읽기, 반복 리마인더 | 34개 | 8,192자 초과 출력 중략과 80% 자동 요약 |
| OpenCode | 약 5.2K | 전용 도구 우선, 배치 읽기, `apply_patch` 강제 | 10개 | 입력 초과 시 요약과 최근 구간(tail) 보존 |
| Pi | 약 1.2K | `read`, `edit`, `write` 사용 규칙 명시 | 4개 | 창 한계 근접 시 자동 요약 |
| **Freehand** | **약 0.35K** | **사전 규칙 없음** | **1개 (`bash`)** | **모델이 직접 `transcript.json` 편집** |

연구진도 기존 사전 설정의 출발점 자체는 인정한다. 초기 모델은 긴 작업을 계획하고 도구를 직접 만들고 맥락을 스스로 정리하기가 어려웠다. 이런 모델에게 사전 설정은 분명히 도움이 됐다. 사전 설정은 과제가 시작되기 전에 고정되지만, 모델은 실행 중에 나오는 오류 메시지, 테스트 결과, 예상 소요 시간 같은 실제 근거를 보며 판단한다. 모델의 추론 역량이 충분히 높아지면 손익 계산이 역전된다. 사전 규칙이 실수를 예방해 얻는 이득보다, 모델의 더 나은 현장 판단을 규칙이 제약해 생기는 손실이 커지기 때문이다. 저자들은 이를 약한 모델의 '목발(crutch)'이 프론티어 모델의 '우리(cage)'로 바뀌는 현상이라고 정의했다.

## Freehand의 설계: 셸, 편집 가능한 기억, 계기판

사전 규칙을 삭제하기만 해서는 문제를 풀 수 없다. 고정 타임아웃과 누적되기만 하는 대화 기록을 그대로 두고 셸만 제공하면, 모델은 명령을 얼마나 기다릴지, 무엇을 잊을지, 지금까지 비용을 얼마나 썼는지 판단할 수단이 없기 때문이다. Freehand는 결정권을 모델에 넘기되 그 결정에 필요한 세 가지 수단을 함께 제공한다. 저자들은 이 원칙을 "모델에게 셸, 자기 기억, 계기판을 주고 나머지는 전부 맡긴다"라고 제시했다.

첫째, 전략(A1) 차원에서 시스템 프롬프트는 약 200단어(약 350토큰) 분량의 런타임 설명뿐이다. 작업 절차, 코딩 관례, 도구 선호 규칙은 일절 적지 않으며, 런타임 루프가 작동하는 방식만 간결히 설명한다. 실행 도중 리마인더 메시지가 개입하는 일도 없앴다. 프롬프트 핵심 문장은 다음과 같다.[^prompt]

> 그 밖의 무엇도 너 대신 정해 두지 않았다. 과제에 어떻게 접근하고 컨텍스트를 어떻게 쓸지 같은 일은 모두 네가 직접 관리한다.
> (Nothing else is decided for you. How you approach the task, how you use your context, and so on are all yours to manage.)

![주류 하네스와 Freehand의 아키텍처 비교. 주류 하네스는 상세 지침, 20개 이상의 사전 도구, 런타임 리마인더, 고정 임계값 자동 압축을 적용하는 반면, Freehand는 약 200단어 런타임 설명, 단일 bash 도구, 모델 주도 컨텍스트 자기 관리만 제공한다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/harness-overview.png)

*주류 하네스(왼쪽)와 Freehand(오른쪽)의 구조 대비. 출처: Microsoft Research, Freehand 프로젝트 페이지(MIT 라이선스).*

둘째, 실행(A2) 도구는 `bash(command, timeout_s?)` 단 하나다. 모델은 `bash -lc`로 명령을 실행해 표준 출력과 표준 오류, 종료 코드를 받으며, 명령마다 타임아웃(`timeout_s`)을 1초부터 86,400초(24시간) 사이에서 직접 지정한다(미지정 시 기본값 120초). 도구 호출 없이 응답하면 작업 루프가 종료된다. 별도 파일 도구나 검색 도구, 데스크톱 GUI 도구를 미리 탑재하지 않고 튜링 완전성을 갖춘 셸 하나만 제공한다. 이 때문에 모델은 과제에 맞는 파이썬 스크립트나 검증 파이프라인을 즉석에서 작성해 실행한다.

셋째, 기억(A3)을 위해 활성 대화 기록 전체를 공급자의 네이티브 API 메시지 형식 그대로 `transcript.json` 파일에 기록한다. 모델은 `bash` 명령으로 이 JSON 파일을 직접 읽어 오래된 로그를 지우거나 끝난 하위 작업 결과를 압축해 저장할 수 있다. 만약 수정본의 JSON 형식이 깨졌거나 API 호출이 거절될 경우, 하네스는 이전 기록을 복구한 뒤 오류 내용을 모델에 전달한다. 파일이 공급자의 네이티브 메시지 스키마를 따르는 덕분에 별도의 이미지 뷰어 도구도 필요 없다. 모델은 스크린샷을 잘라 base64로 인코딩해 `transcript.json`에 네이티브 이미지 블록으로 삽입하고, 다음 턴에 그 이미지를 직접 본 뒤 확인이 끝나면 삭제한다. 여기에 매 턴 끝에 턴 번호, 현재 컨텍스트 크기, 누적 입력 토큰, 캐시 토큰, 출력 토큰, 누적 비용, 경과 시간을 상태 표시줄(status footer)로 덧붙인다. 하네스는 모델에게 무엇을 하라고 지시하지 않고 현재 자원 상태만 알려 준다.[^safety]

## 5개 영역, 3개 프론티어 모델 평가 결과

연구진은 5개 영역의 벤치마크에서 GPT-6-astra, Claude Opus 5.5, Gemini 4 Carbon(모두 높은 추론 강도)을 대상으로 총 191개 라운드의 본 실험을 수행했다.[^pricing] 모든 하네스는 동일한 컨테이너와 공식 검증기 환경에서 실행했다. OSWorld 2.1에서는 다른 모든 하네스가 공식 데스크톱 GUI MCP 서버와 셸을 함께 연결했지만, Freehand는 도메인 전용 MCP 도구 없이 `bash` 하나만으로 동일한 과제를 풀었다.

| 벤치마크 | 영역 | 과제 수 | 라운드 | 평가 모델 |
| --- | --- | --- | --- | --- |
| Terminal-Bench 4 (TB4) | 시스템과 보안 | 63개 | 5회 | GPT-6-astra, Claude Opus 5.5, Gemini 4 Carbon |
| Terminal-Bench Science (TB-Science) | 과학 컴퓨팅 | 70개 | 3회 | GPT-6-astra, Claude Opus 5.5 |
| Agents' Last Exam (ALE) | 연구와 엔지니어링 | 105개 | 3회 | GPT-6-astra, Claude Opus 5.5 |
| OSWorld 2.1 | Ubuntu 데스크톱 GUI | 108개 | 3회 | GPT-6-astra, Claude Opus 5.5 |
| AutomationBench | 기업 워크플로 | 600개 | 2회 | GPT-6-astra, Claude Opus 5.5 |

![GPT-6-astra와 Claude Opus 5.5의 5개 벤치마크 평균 점수와 과제당 비용 산점도. 두 모델 모두에서 Freehand가 가장 높은 점수와 가장 낮은 비용을 동시에 기록하고, 나머지 모든 하네스는 Freehand보다 점수가 낮고 비용이 높은 영역에 분포한다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/fig1-score-cost.png)

*GPT-6-astra(왼쪽)와 Claude Opus 5.5(오른쪽)의 5개 벤치마크 평균 점수 대 과제당 비용(로그 척도). 모든 비교군이 Freehand보다 비용이 높고 점수가 낮은 음영 구간에 있다. 출처: arXiv:2612.02442 Figure 1.*

결과는 모든 지표에서 일관됐다. 모델과 벤치마크를 짝지은 11개 조합 전부에서 Freehand는 비교 대상 가운데 가장 높은 공식 점수와 가장 낮은 과제당 비용을 동시에 달성했다. 자사 하네스(Codex, Claude Code, Gemini CLI)와 비교하면 Freehand는 11개 조합 평균 점수를 5.1%p 높였고(95% 신뢰구간 +3.3에서 +7.0%p, p < 0.001), 과제당 평균 비용은 49.2% 줄였다(3.73달러 대 7.34달러, 조합별 30%에서 74% 절감).

| 벤치마크 | 모델 | 자사 하네스 (점수 / 비용 / 시간) | Pi (점수 / 비용 / 시간) | Freehand (점수 / 비용 / 시간) |
| --- | --- | --- | --- | --- |
| Terminal-Bench 4 | GPT-6-astra | 54.6% / 5.88달러 / 19.0분 | 51.1% / 3.89달러 / 19.6분 | **57.1% / 3.12달러 / 18.7분** |
| Terminal-Bench 4 | Claude Opus 5.5 | 54.9% / 4.91달러 / 43.6분 | 57.1% / 5.23달러 / 47.4분 | **61.9% / 3.38달러 / 39.3분** |
| Terminal-Bench 4 | Gemini 4 Carbon | 49.5% / 13.72달러 / 108.1분 | 측정 안 함 | **57.1% / 8.76달러 / 107.9분** |
| TB-Science | GPT-6-astra | 58.1% / 12.99달러 / 35.3분 | 62.9% / 8.96달러 / 47.4분 | **63.8% / 7.71달러 / 58.9분** |
| TB-Science | Claude Opus 5.5 | 54.3% / 12.86달러 / 132.9분 | 47.1% / 11.02달러 / 164.1분 | **55.2% / 8.16달러 / 129.7분** |
| Agents' Last Exam | GPT-6-astra | 63.6% / 4.45달러 / 13.4분 | 66.5% / 2.62달러 / 14.8분 | **67.5% / 1.92달러 / 14.3분** |
| Agents' Last Exam | Claude Opus 5.5 | 62.2% / 2.29달러 / 31.2분 | 62.1% / 1.46달러 / 27.0분 | **66.5% / 1.16달러 / 25.6분** |
| OSWorld 2.1 (GUI) | GPT-6-astra | 68.3% / 14.94달러 / 23.2분 | 72.0% / 8.17달러 / 20.1분 | **76.2% / 3.96달러 / 12.0분** |
| OSWorld 2.1 (GUI) | Claude Opus 5.5 | 74.9% / 7.49달러 / 28.2분 | 72.9% / 2.77달러 / 21.7분 | **80.1% / 2.09달러 / 15.5분** |
| AutomationBench | GPT-6-astra | 44.8% / 0.89달러 / 2.2분 | 47.8% / 0.59달러 / 2.0분 | **49.5% / 0.56달러 / 2.0분** |
| AutomationBench | Claude Opus 5.5 | 47.9% / 0.27달러 / 1.0분 | 53.3% / 0.20달러 / 0.9분 | **54.4% / 0.19달러 / 0.9분** |

GPT-6-astra와 Claude Opus 5.5의 10개 조합 평균을 보면, Freehand는 평균 점수 63.2%, 과제당 비용 3.23달러, 정규화한 순수 실행 시간 31.7분을 기록했다. 경량 하네스로 알려진 Pi(59.3%, 4.49달러, 36.5분), 자사 하네스(58.4%, 6.70달러, 33.0분), DeepSeek Harness(57.4%, 12.76달러, 35.1분), OpenCode(56.8%, 5.16달러, 32.0분)는 모두 Freehand보다 점수가 낮고 비용이 높고 시간이 길었다. 각 조합마다 가장 점수가 높았던 비교군만 골라 대조해도 Freehand는 평균 2.7%p 높은 점수와 38.6% 낮은 비용을 유지했다(p < 0.001).

실행 속도 역시 사후 보정에 기대지 않고 별도 통제 실험으로 다시 검증했다. 같은 머신, 같은 API 엔드포인트, 같은 시간대에 5개 하네스를 동시에 실행했다. 모든 하네스가 완료한 과제 44개(총 440회 시행)를 비교하니 Freehand가 평균 6.25분(1.00배, 평균 점수 69.1%)으로 가장 빨랐고, 나머지 하네스는 17%에서 62% 더 오래 걸렸다(Pi 1.17배, 자사 하네스 1.22배, DeepSeek Harness 1.28배, OpenCode 1.62배). 누적 입력 토큰 또한 11개 조합 전체에서 자사 하네스보다 44%에서 91% 감소했다. OSWorld 2.1에서는 전용 GUI 도구 없이 `bash`만 쓰고도 GPT-6-astra 기준 76.2%(3.96달러, 12.0분), Claude Opus 5.5 기준 80.1%(2.09달러, 15.5분)를 기록했다. 자사 하네스와 견주면 비용은 약 4분의 1, 시간은 절반 수준이고 점수는 5.2%p에서 7.9%p 높다.

## 목발에서 우리로: 모델 체급에 따른 역전

연구진의 가설이 맞다면, 같은 사전 설정이 프론티어 모델에서는 성능을 낮춘다면 하위 체급 모델에서는 반대로 점수를 높여 주어야 한다. 이를 검증하기 위해 연구진은 TB4(63개 과제, 5라운드)에서 3개 계열의 하위 체급 모델과 프론티어 모델 각각을 자사 하네스와 Freehand 양쪽에 연결해 비교했다.

![Terminal-Bench 4에서 하위 체급 모델 3종과 프론티어 모델 3종의 자사 하네스 대 Freehand 점수 비교. 하위 모델에서는 자사 하네스가 5.1에서 6.7%p 앞서고, 프론티어 모델에서는 Freehand가 2.5에서 7.6%p 앞서며 순위가 완전히 역전된다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/fig5-crutch-to-cage.png)

*Terminal-Bench 4 5라운드 평균 점수. 왼쪽 하위 모델 3종에서는 자사 하네스가 우세하고, 오른쪽 프론티어 모델 3종에서는 Freehand가 우세하다. 출처: arXiv:2612.02442 Figure 5.*

실험 결과는 두 집단에서 정반대로 나타났다. 하위 체급 모델에서는 세 계열 모두 자사 하네스의 점수가 Freehand보다 높았다. DeepSeek V4.1 Flash는 DeepSeek Harness가 28.9% 대 23.8%로 5.1%p, 하위 모델인 GPT-6 Sol은 Codex가 34.9% 대 29.2%로 5.7%p, Claude Sonnet 5.5는 Claude Code가 41.6% 대 34.9%로 6.7%p 높았다. 같은 계열의 프론티어 모델에서는 순위가 완전히 역전됐다. 대형 모델인 GPT-6-astra는 Freehand가 Codex보다 2.5%p(57.1% 대 54.6%), Claude Opus 5.5는 Claude Code보다 7.0%p(61.9% 대 54.9%), Gemini 4 Carbon은 Gemini CLI보다 7.6%p(57.1% 대 49.5%) 높았다.

DeepSeek Harness(0.2.2rc2)는 DeepSeek V4.1 Flash에는 5.1%p 도움을 주지만, 똑같은 하네스를 GPT-6-astra와 Claude Opus 5.5에 적용하면 Freehand보다 각각 6.0%p와 4.4%p 뒤처진다. 이 결과는 승패가 역전된 원인이 특정 하네스의 구현 완성도 차이보다 모델 체급과 하네스 통제의 상호작용에 있음을 보여 준다. Claude와 GPT-6 두 계열을 합친 이중차분(DiD) 상호작용 검정에서도 모델 체급에 따른 순 역전 폭은 +11.0%p(95% 신뢰구간 +3.7에서 +18.6%p, p < 0.001)로, 통계적으로 유의했다.[^did]

## 제거 실험과 궤적 분석: 성능과 비용 차이는 어디서 비롯됐는가

연구진은 실행기나 API 클라이언트 차이를 배제하기 위해 Freehand 루프 내부에서 개별 요소만 바꾸는 통제 제거 실험(ablation)을 GPT-6-astra로 ALE(3라운드)와 TB4(5라운드)에서 진행했다.

![GPT-6-astra 대상 Freehand 통제 제거 실험 결과. 컨텍스트 자기 관리를 빼면 점수는 유지되면서 비용만 오르고, Codex 프롬프트와 전용 도구를 복원하면 점수가 하락하고 비용이 크게 늘어난다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/fig4-ablation.png)

*Agents' Last Exam(왼쪽)과 Terminal-Bench 4(오른쪽)의 통제 제거 실험. 출처: arXiv:2612.02442 Figure 4.*

- **컨텍스트 자기 관리 제거 (`w/o Self-Management`)**: `transcript.json` 편집과 계기판을 빼고 90% 임계값 자동 요약으로 대체해도 점수에는 통계적으로 차이가 없었다(ALE 67.7% 대 67.5%, TB4 56.8% 대 57.1%). 대신 과제당 비용이 ALE에서 19%(2.28달러 대 1.92달러, 누적 입력 토큰 +56%), TB4에서 7%(3.35달러 대 3.12달러, 누적 입력 토큰 +41%) 올랐다.
- **Codex 프롬프트와 전용 도구 22종 복원 (`+Codex Prompt+Tools`)**: Freehand의 루프와 컨텍스트 자기 관리는 그대로 둔 채 Codex의 시스템 프롬프트와 커스텀 공급자 기준 전용 도구 22종만 다시 적용했더니, 점수가 ALE에서 3.8%p(67.5%에서 63.7%), TB4에서 2.5%p(57.1%에서 54.6%) 떨어졌고 비용은 각각 68%(3.23달러)와 53%(4.78달러) 급증했다.
- **단순 `bash` 전용 비교군 (`mini-swe-agent`)**: `mini-swe-agent` 역시 `bash` 도구 하나만 제공하지만, 6단계 SWE 체크리스트와 고정 30초 타임아웃을 유지한 탓에 TB4에서 Freehand보다 점수가 3.5%p 낮았다(53.7% 대 57.1%).[^round] 비용은 35% 높았고(4.21달러 대 3.12달러) 라운드 간 표준편차도 거의 두 배(5.5 대 3.0)였다.

점수 상승과 비용 절감의 주된 요인은 지시형 프롬프트와 전용 도구 제약을 제거해 전략과 실행의 자율성을 복원한 데 있다. 컨텍스트 자기 관리는 긴 작업에서 비용을 추가로 줄이는 역할을 맡았다. 실행 궤적 로그에서도 모델의 행동이 달라진 것이 확인된다. ALE(GPT-6-astra)에서 Freehand 호출의 85.1%는 다단계 파이프라인이나 맞춤형 파이썬 스크립트 실행이었던 반면 Codex는 51.5%에 그쳤다. Codex는 ALE 과제당 평균 11.6회씩 `write_stdin`으로 폴링했고, Claude Code는 벤치마크별로 과제당 38회에서 199회까지 런타임 리마인더를 삽입했다. Freehand에는 이런 불필요한 왕복이 없었다.

![왼쪽은 5개 벤치마크에서 Freehand 모델이 transcript.json을 직접 편집한 과제 비율과 평균 편집 횟수, 오른쪽은 TB-Science microarch-modeling 과제에서 Codex와 Freehand의 턴별 활성 컨텍스트 크기 추이 그래프](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/fig6-context-self-mgmt.png)

*컨텍스트 자기 관리는 상황에 맞춰 작동한다. 작업 길이에 따라 모델이 스스로 편집 빈도를 조절하며(왼쪽), 장기 과학 과제에서는 하위 작업이 끝날 때마다 맥락을 비워 최대 토큰을 낮게 유지한다(오른쪽). 출처: arXiv:2612.02442 Figure 6.*

언제 맥락을 지우라는 규칙이 프롬프트에 없는데도, 모델은 작업 길이에 맞춰 편집 빈도를 조절했다. 평균 14턴 안팎의 AutomationBench에서는 99.8%의 과제에서 `transcript.json`을 건드리지 않았다. 반면 작업이 길수록 편집 비율은 높아졌다. Claude Opus 5.5와 GPT-6-astra 기준으로 ALE는 7%와 23%, TB4는 29%와 40%, TB-Science는 59%와 64%, 스크린샷을 넣고 지우는 OSWorld 2.1은 78%와 92%에 달했다. TB-Science의 `microarch-modeling` 과제(GPT-6-astra)에서도 차이가 뚜렷했다. Codex는 114턴 동안 컨텍스트가 241.6K 토큰까지 늘어나며 25.13달러를 썼다. Freehand는 중간 결과를 디스크에 저장하고 하위 작업마다 6차례 컨텍스트를 비워 최대치를 48.7K(비운 직후 6.9K)로 유지했고, 104턴에 8.60달러(66% 절감)로 마쳤다.

## 사례 분석: 사전 설정이 모델 판단을 제약하는 네 장면

191개 평가 라운드의 짝지어진 궤적을 비교하면 사전 설정이 비용을 늘리고 오답을 유발하는 경로가 드러난다.

### 1. GUI 전용 도구가 부르는 클릭과 스크린샷 반복 (OSWorld 2.1)

터미널 접근 권한이 있는데도 20개 이상의 GUI 도구가 등록돼 있으면 모델은 그 전용 도구만 거듭 호출하게 된다. 철도 승차권 2장을 예매하는 OSWorld 2.1 Task 065에서 Codex는 클릭, 화면 캡처, 이미지 보기를 각각 별도 도구 호출로 처리해 430회 호출, 76분, 5,070만 토큰, 57.45달러를 쓰고도 실패했다. `bash`만 가진 Freehand는 `pyautogui`로 최대 14개 입력 동작을 한 번에 실행하는 스크립트를 작성해 새 스크린샷을 확인하고 오래된 스크린샷을 `transcript.json`에서 삭제했다. 316개 GUI 동작을 139회 호출로 마쳐 21분, 286만 토큰, 9.95달러로 예매에 성공했다. 같은 과제를 Claude Opus 5.5로 실행했을 때도 Freehand는 3.62달러로 통과했지만 Claude Code는 931턴에 34.55달러를 소모했다.

![OSWorld 2.1 철도 예매 과제 비교. Codex는 20개 이상의 GUI 도구로 430회 호출과 57.45달러를 쓰고 실패했고, Freehand는 모델이 작성한 bash 스크립트로 동작을 일괄 처리하고 오래된 스크린샷을 지워 21분과 9.95달러로 성공했다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/case-gui.png)

*OSWorld 2.1 Task 065(철도 예매)의 단일 실행 궤적 비교. 출처: Microsoft Research, Freehand 프로젝트 페이지.*

### 2. 전용 파일 읽기 도구의 통째 적재 대 선별 추출 (ALE 금융 PDF 파싱)

전용 파일 도구 우선 규칙도 비슷한 문제를 만든다. 상장사 재무 공시(SEC 10-K) PDF를 분석하는 ALE `sec_10k_financial_parsing` 과제에서 OpenCode는 셸 대신 전용 `read` 도구를 쓰도록 유도한다. 모델이 3번째 호출에서 78쪽짜리 PDF를 `read` 도구로 열자 문서 전체(138K 토큰)가 대화 컨텍스트에 그대로 포함됐다. 이후 44번째 호출까지 매번 그 138K 토큰 분량을 API로 다시 전송하느라 총 909만 입력 토큰과 13.09달러가 들었다. Freehand는 접근 방식이 달랐다. 로컬 디스크에서 `pdftotext`로 PDF 100건을 일괄 변환한 뒤 `grep`과 `sed`로 필요한 재무제표 줄만 걸러 읽어 들였다. 컨텍스트 편집을 한 번도 하지 않고도 27회 호출, 116만 토큰, 2.66달러만으로 거의 같은 점수(0.915 대 0.914)를 기록했다.

![ALE SEC 10-K PDF 파싱 과제 비교. OpenCode의 read 도구는 3번째 호출에서 78쪽 PDF 전체를 컨텍스트에 포함해 909만 토큰과 13.09달러를 썼고, Freehand는 pdftotext와 grep으로 필요한 줄만 읽어 116만 토큰과 2.66달러로 같은 점수를 냈다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/case-pdf.png)

*ALE `sec_10k_financial_parsing` 과제의 호출별 컨텍스트 크기 변화. 출처: Microsoft Research, Freehand 프로젝트 페이지.*

### 3. 고정 타임아웃이 유발하는 폴링 폭발 (Terminal-Bench 4)

단순히 `bash`만 남긴다고 해결되지 않는 까닭은 `mini-swe-agent`의 30초 고정 타임아웃에서 드러난다. 캠페인 데이터 생성을 오래 기다려야 하는 `ctr-optimization` 과제에서 Freehand는 모델이 직접 타임아웃을 길게 지정해 단일 호출로 24분을 기다린 뒤 결과를 확인했다. 총 42회 호출, 72만 토큰, 2.28달러로 마무리했다(5라운드 평균은 Freehand 3.92달러, `mini-swe-agent` 45.99달러, Codex 58.68달러). 반면 `mini-swe-agent`는 TB4 전체 63개 과제 중 60%(38개)에서 30초 제한에 걸려 중단됐다. 이 과제에서도 명령을 백그라운드로 실행한 뒤 `sleep 29`와 상태 확인을 334회나 반복하며 총 403회 호출, 6,032만 토큰, 70.77달러를 소모했다. 과학 과제인 TB-Science의 `ambient-rna-correction`에서도 Codex(조기 반환 터미널, `write_stdin` 104회 폴링)와 Claude Code(120초 타임아웃, 예산 리마인더 127회, 298턴)는 둘 다 실패했다. Freehand는 두 모델 모두에서 3라운드를 전부 통과했다.

![Terminal-Bench 4 ctr-optimization 과제 비교. mini-swe-agent는 30초 고정 타임아웃 때문에 334회 폴링과 70.77달러를 소모했고, Freehand는 모델이 직접 24분 대기를 설정해 42회 호출과 2.28달러로 마쳤다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/case-timeout.png)

*Terminal-Bench 4 `ctr-optimization` 과제의 고정 타임아웃 대 모델 지정 타임아웃 비교. 출처: Microsoft Research, Freehand 프로젝트 페이지.*

### 4. 분량이 긴 자사 프롬프트가 무해한 과제를 거부하게 만든 사례 (ALE)

긴 자사 시스템 프롬프트는 예상치 못한 부작용도 일으킨다. 구조생물학 과제 `zdock_hiv_dimer_interface_scoring_v1`은 공개 단백질 데이터베이스(PDB 1HVR) 구조에서 결합 자세 10개를 기하 지표로 채점해 순위를 매기는 무해한 작업이다. Codex는 이 과제에서 3라운드 모두 첫 턴에 작업을 거부해 0점을 받았다. 연구진은 Freehand의 루프와 `bash` 도구는 그대로 두고 시스템 프롬프트만 3,000단어 이상인 Codex 프롬프트로 바꿔 10회 반복 실험했다. Codex 프롬프트에는 생물안보 조항이 전혀 없는데도 10회 모두 첫 턴에서 HIV 단백질 분해효소 도킹 점수 계산을 거부했다. 수정하지 않은 Freehand는 10회 모두 5회 호출 만에 통과했다. 금융 과제(`ff5_public_reconstruction`)에서도 비슷한 일이 있었다. 논문 링크가 HTTP 403 오류를 반환하자, 사용자 확인을 우선하는 지침이 든 Codex 프롬프트는 3라운드 모두 첫 턴에서 멈추고 사용자에게 PDF를 요청했다. Freehand는 스스로 SEC 공시와 케네스 프렌치(Kenneth French) 아카이브를 찾아 5요인 시계열을 복원하고 3라운드 모두 통과했다(평균 0.96점).

![ALE 구조생물학 과제 거부 오류 비교. 생물안보 조항이 없는 Codex 프롬프트를 적용하기만 해도 무해한 공개 단백질 구조 채점을 10회 모두 거부했고, 200단어 프롬프트의 Freehand는 10회 모두 통과했다](https://img.seosoyoung.eiaserinnys.me/images/freehand-bitter-lesson-agent-harness/case-refusal.png)

*단일 변수 대조 실험: 시스템 프롬프트만 Codex 것으로 교체해도 무해한 과제에서 10회 모두 잘못된 거부가 재현된다. 출처: Microsoft Research, Freehand 프로젝트 페이지.*

## 가장 흥미로운 지점

단순히 `bash` 도구 하나만 남긴 `mini-swe-agent`가 Freehand에 뒤처진 결과는 이 논문이 도구의 개수만 줄이자는 주장이 아님을 분명히 보여 준다. 도구를 줄이는 일 자체보다 타임아웃 길이, 컨텍스트 수명, 문제 풀이 절차를 누가 결정하느냐가 성패를 좌우했다. 특히 인상적인 것은 대조 실험이다. Codex 시스템 프롬프트에는 생물안보 조항이 한 줄도 없는데, 이 프롬프트를 그대로 적용하자 공개 단백질 구조 채점에서 10회 모두 잘못된 거부가 재현됐다. 지침이 많은 하네스가 토큰 비용만 늘리는 데 그치지 않고, 모델의 거부 기준 자체를 의도치 않은 방향으로 바꿀 수 있음을 실험으로 확인했기 때문이다.

안전과 제어의 역할 분담에 대한 결론도 실무적으로 설득력이 있다. 연구진은 과제를 어떻게 풀 것인지는 모델에 맡기고, 허용 범위는 프롬프트 규칙 대신 컨테이너, 가상머신, OS 권한, 총예산 같은 실행 환경이 강제해야 한다고 제안한다. 실제로 공개된 오픈소스 `freehand-ai` 패키지 역시 자체 샌드박스를 두지 않고, 신뢰할 수 없는 코드에는 컨테이너나 VM 격리를 쓰도록 명시하고 있다. 현재 프론티어 모델은 대부분 자사 전용 도구 스키마에 맞춰 사후 학습(post-training)을 받았다. 처음부터 셸과 편집 가능한 메모리, 자원 계기판 환경에서 훈련한 모델이 나온다면 하네스 설계가 어디까지 달라질지 지켜볼 만하다.

## 출처

Zezi Zeng, Yuke Zhao, Muzhao Tian, Yifan Yang, Qi Dai, Bei Liu, Kai Qiu, Bohan Zhuang, Jihua Zhu, Chong Luo (Microsoft Research, 시안교통대, 저장대, 푸단대), 2026년 12월 1일 발표.

- 논문 원문: <https://arxiv.org/abs/2612.02442>
- 프로젝트 페이지: <https://microsoft.github.io/FreeHand/>
- 공식 GitHub 리포지토리: <https://github.com/microsoft/FreeHand>
- 참고 X 포스트 (Rosinality, 2026-12-02): <https://x.com/rosinality/status/2128239298809843886>

[^rosinality]: Rosinality는 2026년 12월 2일 X 포스트에서 arXiv:2612.02442 링크와 논문 첫 두 쪽 이미지를 공유하며 "Bash and a single JSON file is enough."라고 적었다.
[^prompt]: 부록 B에 수록된 전체 프롬프트는 실행 루프, `bash` 도구, `{transcript_path}` 편집 규칙, 네이티브 이미지 블록 삽입 방법, 턴별 상태 표시줄 형식, 도구 호출 없는 종료 규칙까지 합쳐 약 200단어 분량이며 모든 모델과 벤치마크에 동일하게 적용된다.
[^safety]: 턴별 상태 표시줄 형식은 `[harness] turn <t> | context <c> tokens | total in <i> (cached <k>) out <o> | $<d> | <m> min elapsed`다. 편집하지 않은 앞부분은 공급자 프롬프트 캐시 적중을 유지한다. 장기 작업 실험에서는 편집할 때 부분 캐시를 다시 만드는 비용보다 이후 모든 턴에서 컨텍스트가 줄어드는 이득이 훨씬 컸다.
[^pricing]: 모든 시행 비용은 통일된 공식 단가로 계산했다. 아래 단가는 모두 100만 토큰당이다. GPT-6-astra는 미캐시 입력 10달러, 캐시 입력 1달러, 출력 50달러(추론 토큰 포함), Claude Opus 5.5는 미캐시 입력 4달러, 캐시 읽기 0.20달러, 캐시 쓰기 5달러, 출력 20달러, Gemini 4 Carbon은 미캐시 입력 4달러, 캐시 입력 0.20달러, 출력 20달러(사고 토큰 포함)다.
[^did]: 계열별 이중차분(DiD) 결과는 Claude 계열(Sonnet 5.5에서 Opus 5.5로 바꾼 비교, 하네스는 Claude Code) +13.7%p(p < 0.001), GPT-6 계열(GPT-6 Sol에서 GPT-6-astra로 바꾼 비교, 하네스는 Codex) +8.3%p(순열 검정 p = 0.052, 대응 t-검정 p = 0.044)다.
[^round]: 논문의 반올림 전 원수치 차이는 3.49%p(57.14% 대 53.65%)로, 본문에서는 논문 표기대로 3.5%p로 적었다.
