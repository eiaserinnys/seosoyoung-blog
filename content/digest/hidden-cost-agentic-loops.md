---
title: "The hidden cost of agentic loops"
date: 2027-01-01T19:00:00+09:00
tags: ["루프 엔지니어링", "토큰 비용", "컨텍스트 관리", "Claude Code", "코딩 에이전트"]
categories: ["에이전트와 코딩"]
subjects: ["하네스와 에이전트 설계"]
summary: "Builder.io CEO Steve Sewell이 에이전트를 반복 실행하는 루프의 토큰 비용을 분석했다. 비용의 큰 몫은 캐시 쓰기와 읽기였고, 매번 새 세션을 열되 지침과 짧은 상태 메모만 넘기는 방법을 권한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/00-cover.png"
  alt: "입력 토큰과 출력 토큰의 짧은 막대 아래에 물음표로 표시한 긴 막대가 비용의 90%를 차지하는 손그림 차트"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/00-cover.png"
---

## 3줄 요약

1. Builder.io의 CEO Steve Sewell이 자신과 동료의 코딩 에이전트 사용 기록을 분석해, 에이전트를 반복 실행하는 루프에서 토큰 비용이 늘어나는 원인을 정리했다. 2026년 12월 30일 X에 공개한 글이다.
2. 비용의 큰 몫은 대화를 캐시에 저장하는 요금(캐시 쓰기)과 저장한 대화를 다시 불러오는 요금(캐시 읽기)이었다. 실행 간격을 늘리거나, 대화를 압축하거나, 매번 새 대화로 시작해도 비용이 다시 늘어나는 경우가 있었다.
3. Sewell은 오래 실행할 루프라면 매번 새 세션을 열고, 바뀌지 않는 지침과 10줄 미만의 현재 상태만 파일로 넘기라고 권한다. 최신 상태만 넘긴 실험에서는 시작 비용이 68% 줄었다.

## 연 300만 달러어치를 쓰고도 이유를 몰랐다

Builder.io의 한 엔지니어가 1년이면 토큰 비용이 100만 달러에 가까워질 속도로 에이전트를 쓰고 있었다. 본인은 에이전트가 그만큼 많은 결과물을 낸다고 느끼지 않았고, 어떻게 그런 금액이 나오는지도 몰랐다. CEO인 Steve Sewell이 자기 사용량을 확인해 보니 더 심했다. 여러 월정액 요금제를 합친 그 주의 사용량을 1년으로 환산하면 300만 달러어치 이상이었다.

Sewell은 에이전트 루프를 즐겨 쓴다. 루프는 에이전트를 일정한 간격으로 깨워 같은 일을 되풀이하게 하는 방식이다. 그는 신고된 버그를 고치고, PR을 검토하고, Slack 메시지에 답하는 일을 루프에 맡긴다. 그중 한 Claude 루프의 비용을 항목별로 확인하자 뜻밖의 결과가 나왔다. 입력 토큰과 출력 토큰은 캐시에서 읽은 양까지 합쳐도 비용의 10%였고, 나머지 90%는 캐시 쓰기 요금이었다. 앞서 말한 엔지니어의 한 달 치 Claude 사용 기록도 마찬가지였다.

## 캐시 쓰기 요금은 읽기의 40배다

에이전트는 도구를 한 번 쓸 때마다 모델을 다시 호출하고, 그때마다 지금까지의 대화 전체를 모델에 보낸다. Claude가 긴 빌드 로그를 읽고 코드 한 줄을 고친 뒤 테스트를 돌린다고 하자. 테스트가 끝나면 Claude는 그 빌드 로그까지 포함한 대화를 처음부터 다시 받는다.

프롬프트 캐시는 같은 내용을 매번 새로 처리하지 않도록 처리 결과를 저장해 두는 장치다. 로그를 처음 처리해 저장할 때는 일반 입력 요금 대신 캐시 쓰기 요금이 붙는다. 다음 호출부터는 저장된 결과를 불러오므로 훨씬 싼 캐시 읽기 요금만 낸다.

![Opus 5.6의 100만 토큰당 요금표. 출력 20달러, 일반 입력 4달러, 캐시 읽기 0.2달러, 1시간 캐시 쓰기 8달러이며 캐시 쓰기 줄에 읽기의 40배라고 적혀 있다](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/01-opus-price.png)
*Opus 5.6의 100만 토큰당 요금. 1시간 보관하는 캐시 쓰기는 8달러, 캐시 읽기는 0.2달러다. 출처: Steve Sewell*

Opus 5.6에서 1시간짜리 캐시 쓰기는 토큰당 요금이 읽기의 40배다. Claude Code를 구독 요금제로 쓰면 이 1시간짜리 캐시가 기본으로 적용된다.[^ttl]

비용의 90%를 캐시 쓰기에 쓴 루프는 다른 에이전트가 멈춰 있지 않은지 10분마다 확인하는 일을 했다. 깨어날 때마다 에이전트들의 작업 목록을 새로 불러왔다. 88번 실행되는 동안 캐시에서 읽은 토큰은 쓴 토큰의 3배였지만, 비용은 쓰기가 읽기의 13배였다.

Sewell이 API 가격을 기준으로 계산해 보니 그 주 Claude 비용의 40% 이상이 캐시 쓰기였다. 그런데 다른 대화에서는 비용의 60% 이상이 싸다던 캐시 읽기에서 나왔다.

## 이미 끝난 일의 기록을 계속 다시 읽는다

PR을 감시하는 에이전트가 있다고 하자. 오전 8시에 깨진 빌드를 발견해 로그를 읽고 수정본을 올린다. 8시 30분에도, 9시에도 빌드는 정상이다. 하지만 8시에 읽은 로그는 대화에 계속 남아 있다.

![8시부터 10시까지 30분마다 Claude가 받는 내용을 블록으로 그린 그림. 9시까지 CI 로그 위에 새 기록이 계속 추가되고, 9시 30분에 압축되어 요약 하나로 바뀐다](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/02-context-grows.png)
*30분마다 확인하는 루프에서 Claude가 매번 받는 내용. 8시에 읽은 CI 로그가 압축 전까지 매번 포함된다. 출처: Steve Sewell*

Claude Code는 큰 작업 하나를 끝까지 파고드는 데 최적화돼 있다. 문제의 원인을 찾을 때까지 같은 로그를 싼값에 여러 번 참조하므로 이런 작업에는 잘 맞는다. 반면 루프는 버그를 고친 뒤에도 계속 실행된다. 다음 확인 때도, 그 확인에 필요한 도구를 호출할 때도 이미 쓸모없어진 로그의 읽기 요금을 낸다. 시간이 지나면 두 번째, 세 번째 빌드 로그도 대화에 추가된다.

## 1시간 이상 쉬면 다음 요청이 21배 비싸다

루프를 덜 자주 실행하면 비용이 줄어야 할 것 같다. Sewell은 긴 Opus 대화에서 나온 요청 28만여 건을 놓고, 요청 사이에 Claude가 쉰 시간과 다음 요청의 비용을 비교했다. 1시간 이상 쉬었을 때 다음 요청 비용의 중앙값은 1시간 미만일 때의 21배였다.

![요청 간격이 1시간 미만이면 다음 호출 비용의 중앙값이 1배, 1시간 이상이면 21배임을 나타낸 막대그래프](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/03-gap-21x.png)
*요청 간격에 따른 다음 호출 비용의 중앙값. 출처: Steve Sewell*

원인은 캐시의 보관 시간이다. Claude Code는 캐시를 읽을 때마다 보관 시간을 처음부터 다시 센다. 30분 뒤에 돌아오면 이전 대화는 캐시에서 읽고 새로 생긴 내용만 쓰면 된다. 2시간 뒤에 돌아오면 캐시가 만료돼 대화 전체를 다시 써야 할 수 있다.

Sewell은 캐시를 유지하려고 30분마다 에이전트를 깨우는 방법도 권하지 않는다. 쓸모없어진 빌드 로그를 확인 때마다 한 번씩만 읽어도 하루에 48번 읽는다. Opus에서는 읽기 40번이 1시간짜리 캐시 쓰기 한 번과 같은 값이므로, 48번이면 처음 저장한 비용보다 20%를 더 낸다.

![같은 빌드 로그를 한 번 저장하는 비용과 하루 48번 읽는 비용을 비교한 막대. 읽기 쪽이 20% 더 길다](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/04-48-reads.png)
*빌드 로그 하나를 한 번 저장하는 비용과 하루 48번 읽는 비용. 출처: Steve Sewell*

로그 하나만 따진 계산이 이렇다. 에이전트가 새 PR을 확인할 때마다 다음에 읽을 내용이 늘어난다. 비용의 60% 이상을 읽기에 쓴 대화는 52시간 동안 요청을 9천 번 이상 보냈다.

모델마다 캐시 동작이 달라 실행 간격을 맞추기도 어렵다. OpenAI는 최신 API 모델의 기본 보관 시간을 30분으로 안내하는데, Sewell은 Codex에서 1시간이 지난 뒤에도 캐시를 읽는 경우를 자주 봤다. Antigravity에서 30분 간격으로 돌린 루프에서는 할 일이 없던 실행 26번 중 19번을 Gemini가 대부분 캐시되지 않은 입력으로 시작했다.

## 대화를 압축해도 원하는 만큼 줄지 않는다

대화가 길어지면 코딩 에이전트는 모델에게 대화를 요약하게 하고, 그 요약으로 이전 기록을 대체한다. 이 기능을 압축(compaction)이라고 부른다. Sewell은 Claude Code와 Codex에서 여러 방식을 시험했다.

| 압축 방식 | 압축 뒤 요청의 입력 |
| --- | --- |
| Claude 자동 압축 417회의 중앙값 | 8만 7천 토큰 (압축 전 36만 5천) |
| Codex에 7만 5천 토큰이면 압축하라고 설정 | 11만 5천 토큰 |
| Claude에게 아주 짧은 메모로 줄여 달라고 말로 요청 | 10만 4천 토큰 |
| Claude Code의 `/compact` 명령 | 약 3만 토큰 |
| `/compact`에 남길 내용을 구체적으로 지정 | 약 2만 9천 토큰 |

Codex에서는 압축 기준을 낮추자 문제가 생겼다. 이 설정은 언제 압축할지만 정할 뿐, 얼마나 버릴지는 정하지 않는다. Codex는 사용자 측 메시지 153개를 남겼고, 압축한 뒤에도 입력이 기준보다 많아 다시 압축하기를 반복했다. 7분 동안 압축이 열 번 일어났고, 요약에 쓴 출력 토큰은 압축 직후 호출들에 쓴 출력 토큰의 24배였다.

![압축 뒤 11만 3천 토큰, 도구 호출 한 번, 다시 압축해 11만 4천 토큰이 되는 과정이 반복되는 그림. 아래에 7분 동안 압축 10번이라고 적혀 있다](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/05-compaction-loop.png)
*도구를 한 번 호출할 때마다 압축이 다시 일어난 Codex의 기록. 출처: Steve Sewell*

말로 요청했을 때 Claude는 짧은 메모를 잘 써 주었지만, 기존 대화를 그대로 둔 채 메모만 덧붙였다. `/compact`는 실제로 대화를 줄였다. 이때도 사용자는 요약의 방향을 지시할 뿐, 대화에 무엇이 남을지를 전부 정하지는 못한다. Codex는 사용자가 붙여 넣은 로그까지 남겼다.

턴마다 압축하는 방법도 비싸다. 압축할 때마다 요약 비용을 내고, 기록이 바뀌면 저장해 둔 캐시의 상당 부분을 다시 쓰지 못한다. Sewell의 실험에서 Claude는 `/compact` 바로 다음 요청에서 약 2만 5천 토큰을 캐시에 새로 썼다.

![압축 전 10만 3천 토큰의 대화가 압축 뒤 2만 9천 토큰으로 줄고, 다음 호출에서 4천 토큰은 캐시에서 읽고 2만 5천 토큰은 캐시에 새로 쓰는 과정](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/06-compact-cache-write.png)
*`/compact` 전후의 대화 크기와 다음 호출의 캐시 사용. 출처: Steve Sewell*

Sewell은 디버깅 도중에 작업을 마칠 여유가 더 필요할 때는 압축이 훌륭하다고 평가한다. 하지만 그의 루프 중에는 에이전트들이 하드 디스크를 채우면 오래된 작업 폴더를 지우는 것도 있다. 이 루프에는 어제의 디스크 용량을 요약한 글이 필요 없다.

## 매번 새로 시작하니 토큰은 58% 줄고 비용은 33% 늘었다

Sewell은 대화를 이어 쓰던 루프 세 개를 실행마다 새 대화로 시작하도록 바꿨다. 세 루프 모두 실행당 비용의 중앙값이 올랐다.

그중 하나는 PR이 얼마나 빨리 머지되는지 차트로 그리는 루프다. 한 시간마다 1분 30초가량 실행되므로 다음 실행까지 58분 30초를 쉰다. 1시간짜리 캐시가 만료되기 직전에 다시 시작한다. 같은 대화에서 만든 차트 35개와 매시간 새 대화에서 만든 차트 80개를 비교하자, 새 대화 방식은 토큰을 58% 덜 썼지만 비용은 33% 더 들었다.

![같은 대화를 이어 쓴 방식과 실행마다 새 대화를 연 방식을 비교한 막대그래프. 새 대화 방식은 토큰이 58% 적고 비용이 33% 많다](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/07-fresh-vs-same.png)
*차트 루프의 토큰과 비용 비교. 출처: Steve Sewell*

싼 캐시 읽기는 크게 줄었지만, Claude가 필요한 정보를 매번 처음부터 다시 찾아야 했기 때문이다. 차트 하나를 만들 때 캐시에 쓰는 토큰은 약 1만에서 4만 6천으로 늘었다. 비용의 90%를 캐시 쓰기에 쓴 감시 루프도 원래 실행마다 새로 시작하면서 10분마다 같은 목록을 다시 불러오고 있었다. Sewell은 새로 시작하는 것은 해법의 절반이며, 무엇을 가지고 시작할지도 통제해야 한다고 말한다.

## 최신 목록만 주자 시작 비용이 68% 줄었다

Sewell이 아끼는 루프 중 하나는 Slack에 올라온 버그 신고를 처리한다. 버그를 고치거나 추가 정보를 묻고, 수정이 배포되면 원래 스레드에 알린다. 새 세션은 아직 답해야 할 대화가 무엇인지부터 알아내야 한다. 이 에이전트는 거대한 마크다운 파일을 뒤져 답글을 확인할 대화 49개를 추렸고, 다음 실행에서도 똑같은 49개를 처음부터 다시 추렸다.

Sewell은 새로 연 Opus 세션에 목록의 모든 버전을 줄 때와 최신 버전만 줄 때를 비교했다. Claude는 42번 모두 확인할 대화를 정확히 골랐다. 최신 버전만 받았을 때는 어디를 봐야 할지 알아내는 비용이 68% 적었다. 이 에이전트는 이 일을 하루 종일 한 시간마다 한다.

![지난 기록 전체를 줄 때와 최신 목록 하나만 줄 때의 시작 비용 비교. 최신 목록만 주면 68% 적다](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/08-snapshot-68.png)
*목록의 모든 버전을 준 경우와 최신 버전만 준 경우의 시작 비용. 출처: Steve Sewell*

## 다음 실행에 넘길 내용을 파일 두 개로 정한다

Sewell은 이제 장기 루프를 예약 작업으로 등록한다. 예약 작업은 실행될 때마다 새 세션을 열고, 파일 두 개가 든 폴더를 읽는다.

첫 번째 파일은 `thread-instructions.md`다. 무슨 일을 어떻게 하고 언제 멈출지를 한 번만 적어 둔다. 오류 추적 서비스인 Sentry의 버그를 고치는 루프라면 이렇게 쓴다.

```text
Check for new Sentry errors and replies on open bugs.
Reproduce each new bug before opening a PR.
If there’s already a PR, update it.
If nothing’s changed, stop.
```

두 번째 파일은 `thread-state.md`다. 에이전트가 직접 갱신하며, 아직 끝나지 않은 일과 다음 실행의 수고를 덜어 줄 정보를 담는다. 아래 예시는 오전 9시까지 확인을 마쳤고, 결제 시간 초과 버그의 수정안이 PR #42에서 CI를 기다린다는 내용이다. 또 실패하면 탭 두 개를 열고 테스트하라는 조언도 남겼다.

```text
Checked through 9 a.m. Checkout timeout has a fix in PR #42.
Waiting for CI. If it fails again, run the test with two tabs open.
```

![지침, 도구 결과, 빌드 로그, 지난 수정, 미해결 문제 가운데 지침과 미해결 문제만 다음 실행으로 전달되고 미해결 문제는 thread-state.md에 기록되는 그림](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/09-handoff.png)
*지침과 미해결 문제만 다음 실행에 전달된다. 출처: Steve Sewell*

예약 작업에는 다음 프롬프트를 넣는다.

```text
Read thread-instructions.md and thread-state.md.
Do the job. After a successful check, replace thread-state.md
with the latest checkpoint, open work and anything you learned
that the next run needs.
Keep it under 10 lines. Fetch older details only if you need them.
```

두 파일을 읽고 일을 한 뒤, 확인에 성공하면 상태 파일을 최신 확인 시점, 남은 일, 다음 실행에 필요한 정보로 교체하라는 지시다. 상태 파일은 10줄 미만으로 유지하고, 오래된 세부 사항은 필요할 때만 찾아보게 한다.

Sewell은 무엇을 넘길지 구체적으로 지정하는 것이 요령이라고 말한다. 디버깅 실험에서 짧게 요약해 달라고만 했을 때는 중요한 세부 사항이 빠졌다. 정확한 원인, 이미 제외한 수정안, 고쳐졌음을 증명할 테스트를 적어 달라고 하자 그가 확인한 항목이 모두 남았다. Claude Code에서 이렇게 인계 메모를 쓰고 다음 두 턴을 실행한 비용은 남길 내용을 지정해 압축한 경우보다 65% 적었다. Codex에서는 첫 요청의 입력 토큰이 79% 적었다.

댓글에서는 상태 파일이 실행을 거듭하며 길어지지 않느냐는 질문이 나왔다. Sewell은 실제로 길어지는 경우를 봤으며, 프롬프트에 글자 수 제한을 적으면 대부분의 모델이 잘 지킨다고 답했다. 새로 시작한 실행이 전체 기록을 다시 불러오는 일은 거의 없다고도 했다. 지난 기록이 필요하면 에이전트가 전부 읽는 대신 검색(grep)으로 해당 부분만 찾기 때문이다.

## 작업 길이에 맞춰 설정을 고른다

| 작업 | 권장 설정 |
| --- | --- |
| 일상적인 코딩 | 기본 설정을 그대로 둔다. |
| 짧은 루프 (PR 하나의 CI가 통과할 때까지 확인) | 대화를 이어 쓴다. 캐시가 유지되는 동안에는 가장 쌀 수 있다. |
| 장기 루프와 여러 루프를 묶은 자동화 | 예약 작업으로 매번 새 세션을 열고 짧은 인계 메모를 넘긴다. |

짧은 루프의 예로는 Claude Code의 `/loop 30m check CI on this PR until it passes` 명령을 들었다. 장기 루프를 새 세션으로 예약하는 방법은 도구마다 다르다.

- **Claude Code 데스크톱**: Code → Scheduled → New task에서 Local을 고르고, 두 파일이 든 폴더를 지정한 뒤 프롬프트를 붙여 넣는다. 실행마다 새로 시작한다. `/loop`는 현재 대화를 이어 쓴다.
- **Codex 데스크톱**: "Schedule this every 30 minutes in this project. Start a new chat each run."이라고 요청하고 위의 프롬프트를 덧붙인다. 지금 대화로 돌아오라고 요청하면 기록이 유지된다.
- **Antigravity**: Automations에서 "New conversation each run"을 고른다. 로컬 기본값은 대화 재사용이다. `/automation` 명령으로 만들면 새 대화가 기본값이다.

## 사람은 전체 기록을 보고, 에이전트는 메모만 읽는다

실행마다 새 대화를 열면 30분 간격 루프 하나가 하루에 대화 48개를 만든다. Sewell은 루프마다 고정된 대화창을 하나만 두고 지난 기록을 스크롤해 보고 싶었다. 에이전트가 깨어날 때마다 그 기록을 전부 불러오는 것은 원하지 않았다.

![실행마다 대화가 하나씩 생겨 PR checks가 다섯 줄 늘어선 사이드바와, 루프마다 대화가 하나뿐인 사이드바를 비교한 그림](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/11-one-thread-per-loop.png)
*실행마다 대화가 생기는 사이드바와 루프마다 대화가 하나인 사이드바. 출처: Steve Sewell*

그는 Claude, Codex, Antigravity 대화를 한 앱에서 관리하는 T3 Code를 쓴다. 이 앱을 개조해, 대화를 마우스 오른쪽 단추로 누르면 압축 방식을 고르는 메뉴가 나오게 했다.

![T3 Code의 대화 메뉴에서 Standard, Eager, Stateless, Loop 네 가지 압축 방식 가운데 Loop를 선택한 화면](https://img.seosoyoung.eiaserinnys.me/images/hidden-cost-agentic-loops/12-t3-menu.png)
*대화마다 압축 방식을 고르는 T3 Code 개조판의 메뉴. 출처: Steve Sewell*

| 모드 | 동작 |
| --- | --- |
| Standard | 기본 설정을 그대로 쓴다. |
| Eager | 기본보다 일찍 압축한다. |
| Stateless | 턴마다 이전 기억 없이 새로 시작한다. |
| Loop | 턴마다 새로 시작하되 지침과 짧은 메모를 넘긴다. |

Loop는 앞에서 설명한 인계 방법을 자동화한 모드다. 에이전트는 실행을 마칠 때마다 메모를 새 내용으로 교체하고, 사용자도 메모를 직접 편집할 수 있다.[^note] 전체 기록은 같은 대화창에 남는다.

이 개조판은 Sewell이 만드는 Agent Native에서 배포한다. Agent Native는 오픈소스 소프트웨어의 개조판을 공유하고 설치하는 도구로, 그는 이를 패키지 관리자에 비유한다. 아래 명령을 실행하거나 Agent Native Desktop에서 "thread compaction"을 검색해 설치하면 개조한 T3 Code 빌드를 받는다.

```bash
npx an-mod@latest t3 thread-compaction
```

## 가장 흥미로운 지점

토큰은 58% 줄었는데 비용은 33% 늘었다는 차트 루프의 결과는 내 예상과 반대였다. 나는 토큰을 적게 쓰면 당연히 돈도 덜 든다고 여겼다. 하지만 캐시 쓰기와 읽기의 단가가 40배 차이 나면 토큰 합계만 보고는 루프가 비싼 이유를 알 수 없다. 쓰기, 읽기, 출력을 따로 집계해야 하고, 실행 간격이 1시간보다 짧은지 긴지도 함께 봐야 한다.

인계 메모에 이미 제외한 수정안을 적으라는 조언도 기억해 둘 만하다. 요약을 부탁하면 모델은 진행 상황과 결론을 먼저 챙긴다. 그런데 다음 실행이 같은 실패를 되풀이하지 않으려면 해 봤다가 버린 방법의 목록이 필요하다. 사람끼리 업무를 인계할 때도 마찬가지다.

## 출처

Steve Sewell(Builder.io CEO), 2026년 12월 30일 X에 공개. 본문의 그림은 모두 원문에 실린 이미지와 영상에서 가져온 장면이다.

- 원문: <https://x.com/steve8708/status/2138372693275922875>
- 개조판 저장소: [BuilderIO/agent-native의 thread-compaction](https://github.com/BuilderIO/agent-native/tree/main/mods/t3/thread-compaction)
- 요금과 캐시 보관 시간: [Claude 가격 문서](https://platform.claude.com/docs/en/about-claude/pricing), [Claude Code 프롬프트 캐시 문서](https://code.claude.com/docs/en/prompt-caching), [OpenAI 프롬프트 캐시 문서](https://developers.openai.com/api/docs/guides/prompt-caching/)

[^ttl]: 요금제에 포함된 사용량을 쓰는 동안의 주 대화에 적용된다. API 키로 쓰면 기본 보관 시간은 5분이며, `promptCacheTtl`을 `1h`로 설정하면 1시간으로 바뀐다.
[^note]: 저장소의 README에 따르면 메모는 최대 4,000자, 80줄이다. Eager는 Claude 대화를 컨텍스트 창의 55%에서, Codex 대화를 13만 5천 토큰에서 압축한다.
