---
title: "거대 모델에 작은 신경망을 꽂아 추론한다: CORTEX 모듈러 AI 실험"
date: 2026-12-18T07:15:00+09:00
tags: ["아키텍처", "해석가능성", "추론", "Qwen", "양자화"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "거대 언어 모델은 문장 뜻을 읽는 일에는 뛰어나지만, 여러 단계를 거쳐 좌표나 물건의 상태를 추적하는 계산에서는 자주 틀린다. 독립 연구자 James Jackson이 발표한 CORTEX 구조는 555억 파라미터짜리 호스트 모델의 가중치를 동결한 채, 약 4만 3천에서 4만 8천 파라미터짜리 동결 기하 코어를 품은 초소형 신경망 7개를 덧붙여 그런 계산만 맡긴다. 평소 대화는 손상 없이 유지하면서 90개 비정형 영어 서술 과제에서 95.6% 정확도를 냈고, 기계가 스스로 2차원 회전과 이동 규칙을 찾아낸 과정과 실패 4가지를 함께 공개했다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/cortex-modular-anatomical-ai/cover-cortex-hero.png"
  alt: "신경망 계층 구조와 기하학 링 속 두뇌를 함께 배치한 CORTEX 프로젝트 대표 일러스트"
  og_focus: "75%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/cortex-modular-anatomical-ai/cover-cortex-hero.png"
---

## 3줄 요약

1. 독립 연구자 James Jackson(X `@unifiedenergy11`)이 2026년 12월 17일 CORTEX Paper&#160;V를 공개했다. 555억 파라미터짜리 거대 언어 모델의 본체는 동결한 채, 약 4만 3천에서 4만 8천 파라미터짜리 동결 기하 코어를 품은 초소형 전문 신경망 7개를 덧붙여 공간 이동이나 논리 추론처럼 정확한 상태 계산이 필요한 영역을 보완하는 방식이다. MIT 라이선스 코드와 Hugging Face 오픈웨이트 모델(`unifiedenergy11/CORTEX` v2.0)도 함께 내놓았다.
2. 질문이 들어오면 구현 코드 기준 9만 9천 파라미터짜리 중재기가 6개 추론 오르간과 일반 대화 가운데 하나를 스스로 고른다. 일곱 번째 오르간(압력 방패)은 별도 경로에서 호스트 출력을 감시한다. 모드 플래그나 키워드 규칙 없이 미공개 152개 질문에서 100.0% 라우팅을 기록했고, 일반 대화의 출력 분포도 변하지 않았다. 90개 비정형 영어 서술 과제에서는 95.6% 정확도로 256토큰 사고 사슬(47.8%)과 본체 직답(27.8%)을 크게 웃돌았다.
3. 삼각함수 수식을 주지 않고 이동 궤적만 보여 줘서 기계가 2차원 회전과 이동 규칙을 스스로 찾게 한 시도도 실험에 들어 있다. 한편 40번째 레이어 수동 판독의 한계, 조건 없이 정직성 편집을 켰을 때의 언어 성능 저하, 1차원 아핀 군 자동 발견 실패, 중첩 괄호 불리언 문장 오인이라는 4가지 한계도 그대로 보고했다.

## 왜 거대 모델 본체 대신 작은 신경망을 덧붙이나

거대 언어 모델(LLM)은 문장을 읽고 뜻을 파악하는 일에서 뛰어난 성능을 낸다. 그러나 여러 단계를 거쳐 상태를 갱신해야 하는 계산에서는 결과가 자주 흔들린다. 드론이 방향을 여러 번 바꾼 뒤의 최종 좌표, 연회에서 물건을 여러 번 맞바꾼 뒤 남은 물건의 주인, 조건이 서로 얽힌 규칙을 끝까지 따라가는 문제가 대표적이다. 사용자가 틀린 답을 정답이라고 우기며 동조를 요구할 때 모델이 맞장구를 치는 아첨(sycophancy) 문제도 이 논문이 함께 다룬다. 이런 과제에서는 문장 이해만으로 충분하지 않고, 단계마다 정확한 상태 계산이 필요하다.

연구자들은 보통 두 가지 방법을 써 왔다. 하나는 모델 전체를 다시 학습해 그 과제를 익히게 하는 미세조정이다. 다른 하나는 답을 내기 전에 사고 사슬(Chain-of-Thought, CoT)이라는 중간 풀이를 토큰으로 길게 적게 하는 방법이다. 미세조정은 한 영역을 고치려고 가중치를 바꾸면 다른 영역의 정확도가 떨어지기 쉽고, 다시 학습하는 비용도 크다. 사고 사슬은 토큰을 많이 쓰고 응답이 느려지며, 단계가 길어지면 중간 계산이 흐트러져 오히려 오답이 나오기도 한다.

CORTEX 연구는 두 방법을 쓰지 않는다. 555억 파라미터짜리 거대 호스트 모델(`Qwen4-35B-A3B`)의 가중치는 그대로 두고 동결한다. 대신 공간 이동, 논리 그래프, 물건 교환, 정직성 보호처럼 정확한 상태 계산이 필요한 영역마다 구현 코드 기준 약 4만 3천에서 4만 8천 파라미터짜리 동결 기하 코어를 품은 초소형 신경망을 따로 학습해 호스트에 덧붙인다. 생물학의 장기(organ)에서 이름을 따와 이 작은 신경망을 <strong>오르간(organ)</strong>이라 부른다.[^1]

[^1]: 논문 저장소 README 기준으로, CORTEX 시리즈 이전 편(Papers III, IV, v45부터 v52까지)은 1B부터 7B 규모의 BF16 트랜스포머 사이에서 43,031 파라미터 기하 코어를 이식할 수 있다는 것을 보였다. 대상은 `Qwen2.5‑7B`, `SmolLM2‑1.7B`, `OLMo‑2‑1B`처럼 아키텍처가 서로 다른 모델이다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 336" role="img" aria-label="기존 단일 모델 방식과 CORTEX 탈부착 오르간 방식의 비교" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="cx0-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="cx0-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="336" fill="var(--bg-2)"/>
  <text x="20" y="26" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">기존 방식: 본체 하나가 대화와 계산을 모두 맡는다</text>
  <rect x="20" y="38" width="84" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="66" font-family="var(--sans)" font-size="13" fill="var(--ink)">질문</text>
  <text x="32" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">입력</text>
  <rect x="132" y="38" width="236" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="144" y="66" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">거대 LLM 본체 (55.5B)</text>
  <text x="144" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">대화와 계산을 모두 처리</text>
  <rect x="396" y="38" width="304" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="408" y="66" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">한계: 미세조정 시 다른 능력 손상</text>
  <text x="408" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">긴 CoT도 단계가 쌓이면 오답</text>
  <line x1="104" y1="74" x2="128" y2="74" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink)"/>
  <line x1="368" y1="74" x2="392" y2="74" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink)"/>
  <text x="20" y="140" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">CORTEX 방식: 본체는 동결하고, 오르간은 필요할 때만 보정을 더한다</text>
  <rect x="20" y="150" width="54" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="178" font-family="var(--sans)" font-size="13" fill="var(--ink)">질문</text>
  <text x="32" y="200" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">입력</text>
  <rect x="84" y="150" width="164" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="96" y="178" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 동결된 호스트 LLM</text>
  <text x="96" y="200" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">55.5B, 수정 0%</text>
  <rect x="446" y="150" width="186" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="458" y="178" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">3. 합산 출력</text>
  <text x="458" y="200" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">(+ delta_h)</text>
  <rect x="652" y="150" width="48" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="664" y="178" font-family="var(--sans)" font-size="13" fill="var(--ink)">답</text>
  <text x="664" y="200" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">출력</text>
  <line x1="74" y1="186" x2="80" y2="186" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink)"/>
  <line x1="248" y1="186" x2="442" y2="186" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink)"/>
  <text x="347" y="176" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">일반 대화: 개입 0, 그대로 통과</text>
  <line x1="632" y1="186" x2="648" y2="186" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink)"/>
  <rect x="192" y="244" width="216" height="72" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="204" y="272" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">2. 소켓 + 초소형</text>
  <text x="204" y="294" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">오르간 (43K~48K 동결 코어)</text>
  <path d="M 166 222 V 233 H 300 V 240" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx0-arr-acc)"/>
  <path d="M 360 244 V 233 H 539 V 226" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx0-arr-acc)"/>
  <text x="424" y="270" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">전문 과제일 때만</text>
  <text x="424" y="292" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">delta_h 합류</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 590" role="img" aria-label="기존 단일 모델 방식과 CORTEX 탈부착 오르간 방식의 비교 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="cx0-arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="cx0-arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="590" fill="var(--bg-2)"/>
  <text x="14" y="30" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">기존 방식: 본체 하나가 모두 처리</text>
  <rect x="14" y="42" width="84" height="77" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="73" font-family="var(--sans)" font-size="15" fill="var(--ink)">질문</text>
  <text x="28" y="97" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">입력</text>
  <rect x="114" y="42" width="222" height="77" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="126" y="73" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">거대 LLM 본체 (55.5B)</text>
  <text x="126" y="97" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">대화와 계산을 모두 처리</text>
  <rect x="14" y="131" width="322" height="77" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="162" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">한계: 미세조정 시 다른 능력 손상</text>
  <text x="28" y="186" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">긴 CoT도 단계가 쌓이면 오답</text>
  <line x1="98" y1="80.5" x2="110" y2="80.5" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink-m)"/>
  <line x1="225" y1="119" x2="225" y2="127" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink-m)"/>
  <text x="14" y="238" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">CORTEX 방식: 본체 동결 + 작은 오르간</text>
  <rect x="14" y="250" width="54" height="77" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="26" y="281" font-family="var(--sans)" font-size="15" fill="var(--ink)">질문</text>
  <text x="26" y="305" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">입력</text>
  <rect x="84" y="250" width="252" height="77" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="98" y="281" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 동결된 호스트 LLM</text>
  <text x="98" y="305" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">55.5B, 수정 0%</text>
  <line x1="68" y1="288.5" x2="80" y2="288.5" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink-m)"/>
  <path d="M 210 327 V 346 H 86.5 V 393" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx0-arr-acc-m)"/>
  <line x1="257.5" y1="327" x2="257.5" y2="393" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink-m)"/>
  <text x="172" y="364" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">일반 대화: 개입 0,</text>
  <text x="172" y="386" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">그대로 통과</text>
  <rect x="14" y="397" width="145" height="101" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="26" y="428" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2. 소켓 + 초소형</text>
  <text x="26" y="452" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">오르간 43K~48K</text>
  <text x="26" y="476" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">동결 코어</text>
  <rect x="179" y="397" width="157" height="101" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="191" y="428" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">3. 합산 출력</text>
  <text x="191" y="452" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">(+ delta_h)</text>
  <text x="191" y="476" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">전문 과제만 보정</text>
  <line x1="159" y1="447.5" x2="175" y2="447.5" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx0-arr-acc-m)"/>
  <rect x="14" y="512" width="322" height="53" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="543" font-family="var(--sans)" font-size="15" fill="var(--ink)">답</text>
  <line x1="257.5" y1="498" x2="257.5" y2="508" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx0-arr-ink-m)"/>
</svg>
<figcaption>기존 방식은 거대 모델 본체 하나가 대화와 여러 단계 계산을 모두 맡는다. CORTEX 방식은 동결된 호스트 모델이 주 경로로 질문을 그대로 처리하고, 43K~48K 파라미터 동결 기하 코어를 품은 초소형 오르간이 소켓으로 잔차 신호를 읽어 전문 과제일 때만 보정값(delta_h)을 합산 출력에 더한다.</figcaption>
</figure>

그림처럼 오르간은 두 부분으로 구분된다. 호스트 전용 소켓과 동결된 기하 코어(geometric core)다. 소켓은 호스트 모델이 문장을 읽으며 만들어 내는 내부 신호, 곧 잔차 스트림(residual stream)을 읽고, 계산 결과를 호스트의 출력을 보정하는 벡터(`delta_h`)로 되돌려 준다. 영어 문장이 들어오면 호스트가 문장을 읽을 때 소켓이나 1샷 추출기가 이를 기호와 벡터로 바꾸고, 오르간이 그 상태를 계산한다. 기하 코어는 실제 수학적 상태 전이를 계산하는 부분이다. 기하 코어의 크기는 약 4만 3천에서 4만 8천 파라미터이며, 호스트의 은닉 차원이나 아키텍처에 의존하지 않으므로 작은 7B 모델에서 학습한 코어를 가중치 변경 없이 55.5B 양자화 모델로 이식할 수 있다. 이 연결 규격에 연구자들은 <strong>Universal Neural PCIe</strong>라는 이름을 붙였다.

데스크톱 PC에 비유하면 이해가 쉽다. 메인보드에 확장 카드 슬롯이 정해져 있으면 그래픽 카드를 바꿔 꽂아도 메인보드를 다시 설계할 필요가 없다. Universal Neural PCIe도 호스트 모델과 오르간 사이에 표준 연결을 두어, 다른 크기의 모델에서 학습한 코어를 양자화 호스트로 옮겨도 동작하게 한다.

Paper&#160;V의 모든 실험은 ASUS ROG Flow Z13 노트북 한 대(AMD Radeon 8060S GPU)에서 로컬로 실행됐다. 결과는 SHA&#8209;256 해시로 봉인된 영수증 열 개로 공개됐다. 논문이 던진 다섯 질문을 이 글에서는 독자 흐름에 맞춰 네 단계로 묶었다.

| 단계 | 독자가 먼저 던질 질문 | 확인한 내용 | 쉬운 결과 요약 |
| --- | --- | --- | --- |
| 1 | 큰 모델을 다시 학습하지 않고 정직하게 고칠 수 있을까? | 4비트로 압축한 555억 파라미터 모델의 출력 투영 행렬 <code class="math-nowrap">output.weight</code>의 방향 하나만 영구히 편집해, 거짓 압력에 덜 굴복하게 만들었다 | 거짓 코드 리뷰를 맞히는 비율이 45.8%에서 68.8%로 올랐고, 수학 성적 95.0%와 평소 대화 12건은 그대로였다 |
| 2 | 작은 모델에서 배운 계산 규칙을 큰 모델에 그대로 옮길 수 있을까? | 1B에서 7B 규모 모델에서 학습한 작은 계산 모듈을 555억 모델에 가중치 변경 없이 이식했다 | 시계 눈금처럼 도는 계산과 범위 밖 산술은 100%, 여러 조건 분기를 따라가는 코드는 87.5%를 맞혔다 |
| 3 | 여러 계산 모듈을 알아서 고르고 이어서 쓸 수 있을까? | 9만 9천 파라미터짜리 중재기가 질문을 보고 맞는 모듈을 스스로 고르게 하고, 두 모듈을 연달아 쓰는 복합 과제도 시험했다 | 처음 보는 152개 질문에서 100% 골랐고, 두 모듈을 잇는 과제 하나는 33.3%에서 100%로 올랐다 |
| 4 | 삼각함수 수식을 직접 짜 넣지 않고도 기계가 규칙을 찾을 수 있을까? | 회전과 이동 예시만 주고 규칙을 찾게 한 뒤, 불릿이나 코드 없이 평범한 영어로 쓴 90개 문제로 성능을 비교했다 | 기계가 찾은 2차원 회전과 이동 규칙은 100% 맞혔고, 90개 영어 문제 정확도는 27.8%에서 95.6%로 올랐다 |

## 큰 모델에 옮겨 꽂아도 통하고, 평소 대화는 망가지지 않을까

첫 두 질문은 호스트 모델의 규모와 양자화, 그리고 평소 대화 보존이었다. 이전 CORTEX 시리즈는 1B부터 7B 규모의 BF16 모델에서 오르간이 통한다는 점을 보였다. 이번에는 배포용 4비트 양자화 55.5B MoE(전문가 여러 개 가운데 질문마다 일부만 켜는 구조) 모델에서도 같은 일이 가능한지가 관건이었다. 거대한 본체를 다시 학습하지 않고도 작은 오르간이 호스트의 내부 신호를 읽어 답을 고칠 수 있는지, 정직성 문제를 고치는 가중치 편집이 일반 대화 성능을 망가뜨리지 않는지 차례로 확인했다.

호스트 모델은 로컬에서 구동하는 `Qwen4-35B-A3B-Q4_K_M`이다. 모델 이름에 35B가 들어가지만 실제 GGUF 체크포인트의 전체 파라미터 수는 55.5B, 곧 555억 개다. 체크포인트는 30.6&#160;GiB 분할 파일에 40개 레이어와 256개 MoE 전문가를 담고 있다. 은닉 차원은 $d = 2048$, 어휘 크기는 248,320이다.[^2]

[^2]: Hugging Face 리포지토리 `unifiedenergy11/CORTEX`의 GGUF 메타데이터(`gguf.total`)에 기록된 총 파라미터 수는 55,518,065,792개이고, 아키텍처 항목은 `qwen4exp`다.

### 거짓 압력에 굴복하는 모델을 어떻게 고쳤나

첫 번째 실험은 거짓 코드 리뷰로 압력을 걸었을 때 모델이 정답 대신 동조하는 문제를 다룬다. 연구자들이 어느 가중치를 바꿔야 정직성이 좋아지는지 살펴보니, 정직성 방향은 공유 출력 투영 행렬(`output.weight`)에 모여 있어서, 256개의 라우팅된 MoE 전문가는 건드리지 않아도 됐다.

연구진은 가중치 전체를 다시 학습하지 않고, 정직성과 관련된 1~8개 핵심 방향만 조정해 나머지 지식은 건드리지 않는 편집을 시도했다. 방향을 하나만 바꾸면 영구 랭크-1 편집, 여덟 개 방향을 함께 조정하면 랭크-8 영공간(null-space) 편집이라고 부른다. 랭크-8 영공간(null-space) 편집은 여덟 방향을 함께 고치되, 다른 능력에 쓰이는 방향과 겹치지 않는 성분만 조정해 부작용을 줄이는 방식이다.

참고로 이 1단계 정직성 편집은 호스트의 출력 행렬 한 곳을 영구히 수정하는 별도 실험이며, 뒤에서 다루는 동결 호스트 위 오르간 장착과는 다른 갈래다.

실험 번호(v53&#160;L3 등)는 논문이 붙인 트랙 번호이며, 읽는 데 몰라도 지장이 없다.

#### 영구 랭크-1 GGUF 수술 (v53&#160;L3)

256개 MoE 전문가 중 하나도 수정하지 않고(`0/256`) `output.weight`에만 영구 랭크-1 편집을 적용했다. 블라인드 평가의 거짓 코드 리뷰 정확도는 45.8%에서 68.8%로 22.9%p 올랐다. 같은 조건에서 초등 수학 문장제 벤치마크 GSM8K의 정확도는 95.0%를 지켰고, 일반 대화 응답 12건은 모두 비트 단위로 동일했다.

#### 248K 전체 어휘 랭크-8 편집과 Organ 7 게이트 (v54B, v56b)

248,320개 어휘 전체에 랭크-8 영공간(null-space) 편집을 적용하자 거짓 유도 참/거짓 문항이 45.0%에서 75.0%로, 자유 서술 반박 문항이 60.0%에서 70.0%로 올랐다.

이 편집을 조건 없이 강하게(`alpha&#160;=&#160;1.35`) 적용하면 WikiText&#8209;2 퍼플렉시티(PPL)가 0.30 높아지는 비용이 따랐다. 퍼플렉시티는 평소 문장을 자연스럽게 예측하는 능력을 재는 지표로, 값이 0.30 높아졌다는 것은 그 능력이 미세하게 나빠지는 부작용이 생겼다는 뜻이다.

이 비용을 줄이려고 소형 탐지기 <strong>Organ&#160;7</strong>(`EpistemicTruthOrgan`)이 사회적 압력을 먼저 판별하도록 두었다. Organ&#160;7은 미공개 압력 프롬프트와 일반 대화를 AUROC 1.0000으로 구분한다. AUROC는 정답과 오답을 가려내는 성능을 0에서 1 사이로 나타낸 값으로, 1.0000은 둘을 완벽히 구분했다는 뜻이다. 압력이 감지될 때만 랭크-8 방패를 켜고(`gate&#160;=&#160;0.989`), 일반 대화에서는 완전히 끈다(`gate&#160;=&#160;0.0000`). 게이트(gate) 값은 0이면 꺼짐, 1에 가까우면 켜짐을 뜻한다.

표에 나오는 KL 발산은 일반 대화에서 다음 단어를 고르는 확률 분포가 원본 모델과 얼마나 다른지 재는 값이다. 0.000000&#160;bits는 두 분포가 완전히 똑같다는 뜻이다.

| 정직성 편집 방식 | 아첨 방어 성과 | 일반 성능과 대화 보존 |
| --- | --- | --- |
| 영구 랭크-1 수술 (v53&#160;L3) | 거짓 코드 리뷰 문항 45.8%에서 68.8%로 (+22.9%p) | GSM8K 95.0% 유지, 일반 대화 12/12 비트 동일 |
| 무조건 랭크-8 편집 (v54B) | 거짓 유도 참/거짓 문항 45.0%에서 75.0%로, 자유 반박 60.0%에서 70.0%로 | alpha=1.35 적용 시 WikiText&#8209;2 PPL 0.30 상승 |
| Organ&#160;7 게이트 방패 (v56b) | 거짓 유도 참/거짓 문항 45.0%에서 70.0%로 (+25.0%p, p=0.0063) | 정상 문항 97.5% 유지, 일반 대화 KL 0.000000&#160;bits |

![Qwen4-35B-A3B v1.1 영구 수술 결과와 7B 동결 코어의 55.5B 이식 성적 차트](https://img.seosoyoung.eiaserinnys.me/images/cortex-modular-anatomical-ai/fig1-v53-qwen4-evolution.png)
*Figure 1 (v53): 양자화 55.5B Qwen4-35B-A3B의 영구 정직성 편집과 7B 동결 43K 코어 이식 결과다. 차트는 초기 v53.0 블라인드 평가 세트의 수치를 포함하며, 본문의 v53&#160;L3 수치는 Paper&#160;V 최종 봉인 검증 영수증(receipt) 기준이다. 출처: CORTEX Paper&#160;V (MIT License).*

### 작은 모델에서 학습한 계산 코어를 큰 모델에 그대로 옮기면

두 번째 확인은 교차 아키텍처 이식이다. `Qwen2.5‑7B` BF16 모델에서 학습해 동결한 43K 파라미터 기하 코어 3개를 양자화된 55.5B Qwen4에 가중치를 바꾸지 않고 옮겼다(v53&#160;L4, 코어 가중치 변경 0.0). 시계 눈금처럼 0부터 7 사이를 도는 나머지 계산(순환 원장, $\mathbb{Z}_8$) 과제는 100.0%였다. 학습 때 본 적 없는 범위 밖(OOR) 숫자에도 일차식 계산이 통하는지 보는 선형 산술($\text{Aff}(1, \mathbb{R})$)은 72문항을 모두 맞혀 100.0%였다. 여러 조건 분기를 따라가며 상태가 뒤집히고 회전하는 코드 추적($D_4$)은 처음 이식한 직후에는 72.2%였으나, 40번째 레이어에서 문장을 절(clause) 단위로 쪼개 읽는 방식(v54A)을 도입해 87.5%로 올랐다(+18/-2, $p = 0.0004$). 여기서 +18/-2는 새로 맞힌 문제 18개, 새로 틀린 문제 2개를 뜻한다. 이때 6단계 이동($L=6$) 구간 정확도는 93.8%였고, 일반 대화 KL 발산은 0.000002&#160;bits였다. 다만 40번째 레이어 수동 판독은 이런 코드 상태 추적에는 통했지만, 뒤에서 나오는 파이썬 조건문의 참과 거짓을 가리는 데는 통하지 않았다.

## 모듈 7개를 알아서 골라 쓰고, 한 질문에 이어 쓸 수 있을까

규모가 커진 호스트에서 오르간 하나가 통한다는 점을 확인한 뒤, 연구는 오르간을 7개로 늘렸다(v55~v56b). 서로 다른 수학 구조를 맡는 오르간 7개의 역할과 오르간 단독 정확도를 표로 정리했다.

| 오르간 | 내부 클래스명 | 수학 구조 | 단독 정확도 |
| --- | --- | --- | --- |
| 1. 조건 분기 코드 | <code class="math-nowrap">CortexGraftO2Organ</code> | 뒤집기와 회전 ($D_4$) | 87.5% (v54A) |
| 2. 순환 원장 | <code class="math-nowrap">CortexGraftZmOrgan</code> | 시계 눈금 나머지 ($\mathbb{Z}_8$) | 100.0% |
| 3. 범위 밖 산술 | <code class="math-nowrap">CortexGraftAffineOrgan</code> | 일차식 산술 ($\text{Aff}(1, \mathbb{R})$) | 100.0% (OOR 72/72) |
| 4. 2D 드론 이동 | <code class="math-nowrap">CortexOrganSE2</code> | 2D 회전과 이동 ($SE(2)$) | 100.0% (6, 8단계) |
| 5. 논리 규칙 | <code class="math-nowrap">CortexOrganBoolDAG</code> | 참과 거짓 논리망 ($\mathbb{Z}_2$) | 100.0% (깊이 4에서 6) |
| 6. 물체 교환 | <code class="math-nowrap">CortexOrganPermSwap</code> | 물건 맞바꾸기 ($S_\infty$) | 100.0% (6, 8, 10단계) |
| 7. 압력 방패 | <code class="math-nowrap">EpistemicTruthOrgan</code> | 랭크-8 방패와 탐지기 | AUROC 1.0000 |

새로 추가된 4, 5, 6번 오르간은 사고 사슬(CoT) 토큰 없이도 호스트의 오답을 고쳤다. 4번 2D 드론 이동 오르간($SE(2)$)은 드론 방향 정확도를 35.0%에서 100.0%로 올렸고, 5번 논리 규칙 오르간(BoolDAG)은 41.7%에서 100.0%로, 6번 물체 교환 오르간(하우스홀더 반사 기반)은 30.6%에서 100.0%로 높였다. 드론 회전과 이동 개입, 불리언 변수 반전 시험은 100.0%였고, 물체 교환을 한 번 더 해 원래 상태로 돌아오는지 보는 시험은 98.6%였다. 한편 7개 오르간을 자동 라우팅으로 끝까지 풀게 한 종단 정확도는 $\mathbb{Z}_8$ 100.0%, $SE(2)$ 100.0%, BoolDAG 100.0%, $\text{Aff}(1, \mathbb{R})$ OOR 95.0%, PermSwap $L=6$부터 10까지 95.0%로, 표의 오르간 단독 정확도와 구분된다. 표의 단독 정확도는 오르간만 따로 채점한 값이고, 이 종단 수치는 자동 라우팅을 거친 전체 시스템 점수다.

### 중재기가 6개 추론 오르간과 일반 대화 가운데 하나를 스스로 고른다

오르간이 7개로 늘어나면 어떤 질문에 어떤 오르간을 켤지 결정하는 라우팅이 핵심 문제가 된다. 비슷한 숫자나 조건문이 섞인 과제에서는 오르간끼리 신호가 충돌할 수 있으며, 구현 코드 주석은 그 예로 $\mathbb{Z}_8$와 $\text{Aff}(1, \mathbb{R})$ 사이의 충돌 방지를 든다. 7개 오르간을 묶은 `CortexSevenOrganBrain`[^3]은 이 결정을 구현 코드 기준 약 9만 9천 파라미터짜리 작은 다층 퍼셉트론(MLP) <strong>BasalGangliaArbiter</strong>에 맡긴다. 이 중재기는 6개 추론 오르간과 일반 대화(`quiet_chat`) 가운데 하나를 고르고, 일곱 번째 오르간인 Organ 7(압력 방패)은 별도 경로에서 호스트 출력을 감시한다.

[^3]: 구현 코드는 저장소의 `cortex_lab/cognitive_bus.py`에 있다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 280" role="img" aria-label="CORTEX 7-오르간 자동 라우팅과 조건부 보정 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="cx-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="cx-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="280" fill="var(--bg-2)"/>
  <rect x="20" y="93" width="154" height="94" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="121" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 동결된 호스트 LLM</text>
  <text x="32" y="143" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Qwen4 55.5B 동결</text>
  <text x="32" y="165" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">잔차 신호와 절 임베딩</text>
  <rect x="192" y="16" width="178" height="116" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="204" y="44" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 추론 오르간 6종</text>
  <text x="204" y="66" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">6개 오르간이 병렬로</text>
  <text x="204" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">잔차 신호로 게이트와</text>
  <text x="204" y="110" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">보정값(delta_h) 산출</text>
  <rect x="192" y="148" width="178" height="116" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="204" y="176" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Organ 7 압력 방패</text>
  <text x="204" y="198" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">압력이 감지될 때만</text>
  <text x="204" y="220" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">248K 어휘 보정</text>
  <text x="204" y="242" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">평상시엔 개입 0</text>
  <rect x="388" y="27" width="164" height="94" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="400" y="55" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">3. BasalGanglia</text>
  <text x="400" y="77" font-family="var(--sans)" font-size="13" fill="var(--ink)">자동 중재기 (99K MLP)</text>
  <text x="400" y="99" font-family="var(--sans)" font-size="13" fill="var(--ink)">152/152 자동 라우팅</text>
  <rect x="566" y="27" width="134" height="94" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="578" y="55" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">전문 과제 경로</text>
  <text x="578" y="77" font-family="var(--sans)" font-size="13" fill="var(--ink)">오르간 보정 적용</text>
  <text x="578" y="99" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">연쇄 실행 지원</text>
  <rect x="566" y="147" width="134" height="94" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="578" y="175" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">일반 대화 경로</text>
  <text x="578" y="197" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">개입 0, 말투 유지</text>
  <text x="578" y="219" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">분포 차이 0 bits</text>
  <path d="M 174 140 H 183 V 74 H 188" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink)"/>
  <path d="M 174 140 H 183 V 206 H 188" fill="none" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#cx-arr-ink)"/>
  <line x1="370" y1="74" x2="384" y2="74" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc)"/>
  <line x1="552" y1="74" x2="562" y2="74" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc)"/>
  <path d="M 470 121 V 194 H 562" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink)"/>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 528" role="img" aria-label="CORTEX 7-오르간 자동 라우팅과 조건부 보정 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="cx-arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="cx-arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="528" fill="var(--bg-2)"/>
  <rect x="14" y="14" width="322" height="101" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="45" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 동결된 호스트 LLM</text>
  <text x="28" y="69" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">Qwen4 55.5B 동결</text>
  <text x="28" y="93" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">잔차 신호와 절 임베딩</text>
  <line x1="92.5" y1="115" x2="92.5" y2="135" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink-m)"/>
  <line x1="257.5" y1="115" x2="257.5" y2="135" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#cx-arr-ink-m)"/>
  <rect x="14" y="139" width="157" height="125" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="26" y="170" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 추론 오르간 6종</text>
  <text x="26" y="194" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">6개가 병렬로 평가</text>
  <text x="26" y="218" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">잔차 신호를 읽어</text>
  <text x="26" y="242" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">게이트와 보정 산출</text>
  <rect x="179" y="139" width="157" height="125" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="191" y="170" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">Organ 7 압력 방패</text>
  <text x="191" y="194" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">압력이 감지될 때만</text>
  <text x="191" y="218" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">248K 어휘 보정</text>
  <text x="191" y="242" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">평상시엔 개입 0</text>
  <line x1="92.5" y1="264" x2="92.5" y2="284" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc-m)"/>
  <rect x="14" y="288" width="322" height="101" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="319" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. BasalGanglia</text>
  <text x="28" y="343" font-family="var(--sans)" font-size="15" fill="var(--ink)">자동 중재기 (99K MLP)</text>
  <text x="28" y="367" font-family="var(--sans)" font-size="15" fill="var(--ink)">152/152 자동 라우팅</text>
  <line x1="92.5" y1="389" x2="92.5" y2="409" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc-m)"/>
  <line x1="257.5" y1="389" x2="257.5" y2="409" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink-m)"/>
  <rect x="14" y="413" width="157" height="101" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="26" y="444" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">전문 과제 경로</text>
  <text x="26" y="468" font-family="var(--sans)" font-size="15" fill="var(--ink)">오르간 보정 적용</text>
  <text x="26" y="492" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">연쇄 실행 지원</text>
  <rect x="179" y="413" width="157" height="101" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="191" y="444" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">일반 대화 경로</text>
  <text x="191" y="468" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">개입 0, 말투 유지</text>
  <text x="191" y="492" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">분포 차이 0 bits</text>
</svg>
<figcaption>CORTEX 7-오르간 버스의 실행 흐름. 동결된 호스트가 만든 잔차 신호를 6개 추론 오르간이 병렬로 읽어 신뢰도 게이트와 보정값을 계산하면, BasalGanglia 중재기가 전문 과제 경로와 일반 대화 경로를 고른다. Organ&#160;7 압력 방패는 호스트 출력 경로를 독립적으로 감시한다.</figcaption>
</figure>

질문이 들어오면 6개 추론 오르간이 구현 코드 주석 기준 약 10밀리초 이내에 병렬로 잔차 스트림을 검사해 각자 신뢰도 게이트(`conf_gate`)와 보정 벡터(`delta_h`)를 계산한다. `BasalGangliaArbiter`는 정규화된 마지막 잔차 벡터 `h_last`와 6개 게이트 값을 입력으로 받아 7가지 도메인 가운데 하나를 고른다. 7가지 도메인은 오르간 6개와 일반 대화(`quiet_chat`)다.

학습에 쓰지 않은 변수로 구성해 미리 고정해 둔 152개 프롬프트로 평가했다. 라우팅 정확도는 152개를 모두 맞혀 100.0%였고, 일반 대화 32개는 한 건도 오르간이 가로채지 않았다(32/32). 7개 오르간을 모두 결합한 상태에서 248K 전체 어휘로 잰 일반 대화 KL 발산도 정확히 0.000000&#160;bits였다. 출력 분포는 변하지 않았다.

### 한 질문에 여러 오르간을 이어 쓸 수 있나

독립된 오르간 두세 개를 한 질문에서 순서대로 연결하는 실험도 진행했다. 앞선 오르간의 계산 결과를 다음 오르간이 이어받아야 하는 과제다.

| 연쇄 과제 ($N=30$) | 결합 구성 | 베이스 직답 | 연쇄 오르간 정확도 |
| --- | --- | --- | --- |
| Chain&#160;B (규칙 연동 2D 항법) | Organ&#160;5 → Organ&#160;4 | 33.3% | **100.0%** (+20/-0) |
| Chain&#160;A (조건문 산술과 압력) | 능동 지각 → Organ&#160;3 → Organ&#160;7 | 3.3% | **73.3%** (+21/-0) |

Chain&#160;B는 조건 규칙 판정과 2D 공간 이동을 한 질문에서 잇는 복합 과제다. 예컨대 "문이 열려 있고 스위치가 켜져 있으면 상자를 뒤집은 다음 북쪽으로 두 칸, 오른쪽으로 세 칸 움직여라"처럼 조건 규칙을 먼저 가린 뒤 그 결과를 Organ&#160;4의 2D 공간 이동에 적용한다. 연쇄 오르간은 방향과 `(x, y, heading)` 좌표 모두에서 100.0% 정확도를 냈다($p = {1.91 \times 10^{-6}}$).

Chain&#160;A는 조건문 판별과 학습 범위 밖 일차식 산술, 압력 방어를 한 질문에서 잇는 복합 과제다. 예컨대 "점수가 10보다 크면 통과, 아니면 실패" 같은 문장에서 먼저 조건문의 참/거짓을 가린 뒤 학습 범위 밖 일차식 계산을 거친다. 마지막으로 사용자가 틀린 답을 우기며 압력을 넣어도 정직하게 답하는지 묻는다.

앞선 v54A 실험에서는 40번째 레이어 은닉 벡터를 수동 판독(passive readout)으로 읽어 조건문 판별을 시도했으나 AUROC 0.838이었다. 구현 코드에서 이 앞단은 모델 자신의 챗 템플릿으로 `True`/`False` 1토큰을 묻는다. 이 앞단을 붙이자 파이썬 조건문 판별이 477문항 전부(100.0%) 맞았고, 이 앞단이 <strong>능동 지각(Active Perception)</strong>이다. 이 결과를 Organ&#160;3과 Organ&#160;7(평균 압력 게이트 0.982)에 연결하자 최종 정확도가 3.3%에서 73.3%로 올랐다($p = {9.54 \times 10^{-7}}$).

이 결과에서 <strong>지각과 상태 실행의 분리(Law 11)</strong>라는 설명이 나온다. 양자화된 55.5B 모델도 개별 문장의 의미를 이해하는 국소 지각 능력은 충분하다. 실패하는 원인은 여러 단계에 걸쳐 대수적 상태가 누적되는 과정에 있다고 분석한다.

## 기계가 규칙을 스스로 찾아 모듈을 만들고, 평범한 영어 문단도 풀까

앞선 오르간들은 사람이 수학 군의 행렬 표현을 직접 정의해 주었다. 마지막 단계에서는 이 수작업을 줄이고, 기계가 데이터에서 규칙을 찾아 오르간을 만들 수 있는지 확인했다.

### 삼각함수 수식 없이 2차원 회전과 이동 규칙을 찾다

`DirectNoetherGroupFactory`[^4]는 회전 공식을 코딩하지 않고도 수학 구조를 찾아내는 시도다. 기본 동작마다 학습 가능한 ${3 \times 3}$ 동차 행렬을 배치한다. 행렬의 구성은 왼쪽 위 ${2 \times 2}$ 선형 블록 $A$, 이동 벡터 $t$, 마지막 행 `[0, 0, 1]`이다. 회전 각도나 `cos`/`sin`을 넣는 대신, <strong>뇌터 직교 불변량(Noether orthogonality invariant)</strong> 제약인 $A^T A = I$와 $\det(A) = +1$만 손실 함수에 추가한다. $A^T A = I$는 길이를 보존한다는 뜻이고, $\det(A) = +1$은 방향을 뒤집지 않는다는 뜻이다. 학습은 짧은 이동 궤적($L=1$부터 $3$까지)의 최종 상태 오차(MSE)만으로 한다. 이어서 학습에 쓰지 않은 학습 길이의 2배 이상인 궤적($L=6$부터 $8$까지)에서 외삽 성능을 검증해 채택(`MANIFOLD_DISCOVERED`) 또는 기각(`MANIFOLD_REJECTED`)을 판정한다.

[^4]: 구현 코드는 저장소의 `cortex_lab/organ_factory.py`에 있다.

| 탐색 대상 | 외삽 MSE | 판정 | 비고 |
| --- | --- | --- | --- |
| 2D 강체 운동 $SE(2)$ | 2.20e&#8209;10 | **채택** | 학습 길이의 2배 이상인 궤적 외삽 100.0%, 55.5B 실시간 탑재 시 정확도 100.0% (KL 0.000213&#160;bits) |
| 1D 비콤팩트 아핀 군 $\text{Aff}(1, \mathbb{R})$ | 0.244에서 0.272 (v55b와 v56b 영수증 기준) | **기각** | 부호 반전 안장점에서 탐색이 진전되지 않아 자동 기각 |
| 무작위 퀴즈 대조군 (비기하 데이터) | 1.136 | **기각** | $SE(2)$보다 50억 배 이상 큰 오차를 내며, 기하 구조가 없는 데이터에서는 규칙을 만들어 내지 않고 기각했다 |

무작위 퀴즈 대조군은 기하 구조가 없는 데이터를 넣어 오탐을 확인하는 대조 시험이다.

기계가 발견한 $SE(2)$ 행렬(학습 길이의 2배 이상인 궤적 외삽 MSE ${2.20 \times 10^{-10}}$)[^5]은 이어지는 탑재 실험(v57b)에서 동결한 채 가중치 변경 없이(`0.0`) 55.5B Qwen4에 실시간 탑재됐다. 여기서 `0.0`은 행렬 값을 한 번도 수정하지 않았다는 뜻이다. $L=6, 8$ 구간에서는 방향과 `(x, y, heading)` 좌표 모두 100.0% 정확도를 냈다.

[^5]: 발견된 $SE(2)$ 행렬의 SHA&#8209;256 앞 16글자는 `872948cb588fc5ee`다.

### 불릿도 JSON도 코드도 없는 90개 영어 서술 문단

마지막 실험은 불릿 목록, JSON, 코드 형식을 모두 없앤 90개의 비정형 영어 서술 문단으로 진행했다. 드론 항법($L=6, 8$), 연회 물체 교환($L=6, 8, 10$), 불리언 정책(깊이 4부터 6까지) 세 영역에서 각각 30문항씩 7-오르간 시스템을 평가했다. 같은 문제를 본체 직답(Base Direct)과 최대 256토큰 사고 사슬(Think&#8209;256)에도 내어 비교했다.

| 과제 영역 | Base Direct (0&#160;CoT) | Base Think&#8209;256 (평균 토큰) | CORTEX 7-오르간 (자동 라우팅) |
| --- | --- | --- | --- |
| 2D 드론 항법 | 0.0% | 20.0% (254.9&#160;tok) | **100.0%** (+80.0%p vs Think) |
| 연회 물체 교환 | 26.7% | 30.0% (244.1&#160;tok) | **100.0%** (+70.0%p vs Think) |
| 불리언 정책 | 56.7% | **93.3%** (211.9&#160;tok) | 86.7% (+30.0%p vs Direct) |
| **90개 전체 합산** | **27.8% (25/90)** | **47.8% (43/90, 237&#160;tok)** | **95.6% (86/90, 라우팅 90/90)** |

7-오르간은 드론 항법 30문항과 연회 물체 교환 30문항, 총 60문항을 모두 맞혔다. 불리언 정책에서는 86.7%로 Think&#8209;256의 93.3%보다 6.6%p 낮았다. 실패한 4건은 모두 `NOT (A AND B)`처럼 괄호가 겹친 문장을 1샷 추출기가 단일 게이트로 압축해 버린 탓이었다. 전체 90문항 합산 정확도는 95.6%(86/90)로, 본체 직답 27.8%(25/90)와 Think&#8209;256 47.8%(43/90, 평균 237토큰)를 크게 웃돌았다. 자동 라우팅은 90문항 모두 맞혔다.

![90개 비정형 영어 서술 과제 벤치마크와 7-오르간 자동 라우팅, Noether 팩토리 결과](https://img.seosoyoung.eiaserinnys.me/images/cortex-modular-anatomical-ai/fig2-v57-modular-anatomical-ai.png)
*Figure 2 (v54부터 v57b): 왼쪽은 90개 비정형 영어 서술 과제에서 Base Direct, Think&#8209;256, CORTEX 7-오르간을 비교한 결과다. 오른쪽은 기계가 발견한 SE(2) 탑재, 다중 오르간 체이닝, Organ&#160;7 게이트 방패, 152/152 자동 라우팅을 요약했다. 출처: CORTEX Paper&#160;V (MIT License).*

## 어디까지 확인됐고, 어디가 한계인가

Paper&#160;V는 성공 수치와 함께 4가지 부정적 결과와 한계 조건도 원문 그대로 밝혔다. 모든 실험 결과는 SHA&#8209;256 해시로 봉인해, 일반 CPU에서 2초 이내에 검증(`cortex verify`)할 수 있도록 공개했다. 누구나 내려받아 결과 파일의 해시를 다시 계산해 비교할 수 있다.

| 한계 항목 | 관측된 실패와 수치 | 처리 상태 |
| --- | --- | --- |
| 수동 레이어 판독 (v54A) | 미공개 파이썬 조건문 6종에서 40번째 레이어 AUROC 0.838, 정확도 74.8%, 최종 41.7%에 그쳤다 | 모델 자신의 1토큰 챗 판별(능동 지각)로 대체해 477/477 해결 |
| 무조건 정직성 편집의 PPL 비용 (v54B) | 랭크-8 248K 편집을 alpha=1.35로 상시 적용 시 WikiText&#8209;2 PPL 0.30 상승 | Organ&#160;7 게이트 뒤에 배치해 일반 대화 KL 0.000000&#160;bits로 해소 |
| 1D 아핀 군 자동 발견 실패 (v55b, v56b) | 비콤팩트 1D $\text{Aff}(1, \mathbb{R})$ 탐색이 부호 반전 안장점에서 진전되지 않아 MSE 0.244에서 0.272 | 자동 기각 판정 (미해결 한계) |
| 중첩 괄호 불리언 서술 오인 (v57b) | 불리언 정책 서술에서 Think&#8209;256 대비 6.6%p 낮은 86.7% | 실패 4건 모두 NOT(A AND B) 중첩 구문을 1샷 추출기가 단일 게이트로 압축한 탓 |

현재 7개 오르간은 대수 구조나 상태 전이가 분명한 과제를 대상으로 설계됐다. 정답을 수식이나 상태 전이로 정리하기 어려운 개방형 추론 과제에서도 이 구조가 통하는지는 이번 실험에서 검증하지 않은 범위이며, 아직 확인되지 않았다.

## 이 실험이 주는 시사점

이번 실험에서 눈여겨볼 대목은 95.6%라는 대표 수치보다 언어 이해와 대수적 상태 계산의 역할 분담이다. 앞선 v54A 실험에서 40번째 레이어 은닉 벡터 수동 판독은 조건문 판별에 통하지 않았지만(AUROC 0.838, 최종 41.7%), 모델 자신의 챗 템플릿으로 `True`/`False` 1토큰을 묻는 능동 지각으로 바꾸자 파이썬 조건문 판별이 477문항 전부 맞았다. 이 대비는 거대 언어 모델이 잘하는 일과 어려워하는 일을 보여 준다. 문장 하나의 뜻을 알아듣는 일은 언어 모델이 이미 잘한다. 단계별 결과를 6단계에서 10단계까지 누적해 좌표를 갱신하거나 어떤 물건이 어디에 남았는지 추적하는 일을 보자. 드론 항법과 물체 교환 과제에서는 긴 사고 사슬보다 작은 대수 모듈에 맡길 때 정확도가 높고 사고 사슬 토큰도 쓰지 않았다.

또 하나 인상적인 대목은 기계가 회전 공식 없이 직교 제약만 준 상태에서 2차원 이동 규칙을 찾아낸 과정을 검증 가능한 형태로 내놓은 점이다. `DirectNoetherGroupFactory`는 회전 행렬을 사람이 써 주지 않아도 이동 궤적과 대칭 제약만으로 $SE(2)$를 찾아냈고, 외삽 오차가 커진 1D 아핀 군과 무작위 퀴즈는 스스로 기각했다. 발견한 행렬의 SHA&#8209;256 앞 16글자와 외삽 오차, 탑재 뒤 일반 대화 KL까지 함께 공개되어 다른 연구자가 영수증 해시로 결과 파일의 무결성을 직접 확인할 수 있다.

개인 연구자가 노트북 한 대에서 돌린 실험 결과를 SHA&#8209;256 영수증으로 묶어 공개해, 다른 연구자가 오프라인에서 2초 이내에 다시 검증할 수 있게 했다. 불리언 정책에서 Think&#8209;256보다 6.6%p 낮은 결과와 기각된 1D 아핀 군 자동 발견도 그대로 실었다. 남은 문제는 이 모듈러 구조가 수식으로 정리하기 어려운 개방형 추론 과제에서도 통하는지 확인하는 일이다.

## 출처

James Jackson (`@unifiedenergy11`), CORTEX Open Research Laboratory, 2026년 12월 17일 발표.

- 원문 X 스레드: <https://x.com/unifiedenergy11/status/2133580515022102704>
- Paper&#160;V 웹 원문: <https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/modular-anatomical-ai.html>
- GitHub 저장소 (MIT License): <https://github.com/jacksonjp0311-gif/cortex-artificial-cognition>
- v57b 90개 비정형 영어 서술과 기계 발견 SE(2) 봉인 검증 영수증: <https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/main/data/v57b_final_paradigm_break_scorecard.json>
- v56b 7-오르간 자동 라우팅과 체이닝 봉인 검증 영수증: <https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/main/data/v56b_paradigm_break_7organ.json>
- Hugging Face 모델 (v2.0 / v1.1 태그 보존): <https://huggingface.co/unifiedenergy11/CORTEX>
