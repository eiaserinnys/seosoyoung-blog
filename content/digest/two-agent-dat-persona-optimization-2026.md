---
title: "Optimizing LLM Personas for the Two-Agent Divergent Association Task"
date: 2026-12-28T01:30:00+09:00
tags: ["논문 리뷰", "멀티에이전트", "LLM 평가", "Big Five", "창의성"]
categories: ["모델과 연구"]
subjects: ["평가와 벤치마크"]
summary: "도요타 중앙연구소 연구팀이 두 에이전트 발산 사고 과제(DAT)에서 Big Five 페르소나 1,024쌍을 레이싱 알고리즘으로 전수 탐색했다. Gemma 4에서 살아남은 18개 상위 조합 가운데 17개는 최종 응답자가 외향적이고 비우호적이며 성실하고, 정서가 안정되고 개방성이 높은 성격이었다. 이 18개 조합은 페르소나 민감도가 높은 Qwen3.6과 Claude Opus 5에서도 탈락 조합보다 유의하게 높은 점수를 냈다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/two-agent-dat-persona-optimization-2026/01-cover.png"
  alt: "치비 서소영이 양손에 서로 다른 성격 가면을 들고 머리 위로 닻, 구름, 찻잔, 솔방울, 나침반 아이콘을 띄운 채 두 가면을 비교하는 라인아트 삽화"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/two-agent-dat-persona-optimization-2026/01-cover.png"
---

## 3줄 요약

1. 도요타 중앙연구소(Toyota Central R&D Labs.)의 마키노 히로야와 사카이 히로유키는 두 LLM 에이전트가 두 라운드 동안 대화하며 푸는 발산 사고 과제(2‑Agent DAT)를 실험했다. Big Five 특성마다 높음과 낮음 두 값만 둔 페르소나 1,024쌍을 모두 탐색했다(IEEE ICA 2026 채택).
2. Gemma 4 26B A4B로 레이싱 탐색을 905블록, 총 101,231회 실행해 상위 후보 18개를 남겼다. 이 가운데 17개는 최종 응답을 내는 두 번째 에이전트의 페르소나가 `+ - + - +`로 똑같았다. 외향적이고 비우호적이며, 성실하고 정서가 안정되고 개방성이 높은 성격이다.
3. 이 18개 후보를 다른 LLM 5종에서 검증했다. 페르소나 민감도가 높은 Qwen3.6‑35B‑A3B(AUC 0.866)와 Claude Opus 5(AUC 0.760)에서는 18개 후보의 점수가 탈락 후보보다 유의하게 높았다. 페르소나 영향이 작은 나머지 3개 모델에서는 유의한 차이가 없었다.

## 두 에이전트 DAT 설계와 레이싱 탐색

두 에이전트가 같은 과제를 풀면, 두 번째 에이전트는 첫 답을 읽고 자기 답을 낸다. 이때 창의성이 필요한 과제에서 에이전트마다 어떤 성격을 주어야 유리한지는 아직 분명하지 않다. 연구팀은 언어적 발산 사고(divergent thinking)를 재는 대표 검사인 DAT(Divergent Association Task)[^dat]를 에이전트 둘짜리 최소 구조로 확장해 두 가지를 물었다. 첫째, 두 에이전트 DAT에서 어떤 페르소나 쌍이 높은 점수를 내는가(RQ1). 둘째, 한 모델에서 찾은 우수 페르소나 쌍이 다른 LLM에도 그대로 전이되는가(RQ2).

DAT는 참가자에게 의미가 서로 최대한 먼 명사 10개를 적게 하는 검사다. 원래의 채점 절차는 이렇다. 유효한 단어를 앞에서부터 7개 고르고, 두 개씩 짝지은 모든 쌍의 GloVe 임베딩 코사인 거리를 구한다. 그 평균에 100을 곱한 값이 점수다. 연구팀이 정의한 두 에이전트 DAT에서는 두 에이전트 $a_1$과 $a_2$가 두 라운드에 걸쳐 $a_1 \rightarrow a_2 \rightarrow a_1 \rightarrow a_2$ 순으로 대화한다. 각 에이전트는 매 턴 과제 지시와 그때까지의 대화 이력을 받아 명사 10개를 낸다. 채점하는 것은 $a_2$가 마지막 턴에 낸 답뿐이다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 250" role="img" aria-label="두 에이전트 DAT 두 라운드 대화 흐름과 1,024개 페르소나 쌍 레이싱 탐색 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="250" fill="var(--bg-2)"/>
  <text x="20" y="30" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 두 에이전트 DAT 대화 절차 (1회 실행)</text>
  <rect x="20" y="46" width="122" height="66" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="72" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">턴 1: a1</text>
  <text x="34" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">명사 10개 제시</text>
  <line x1="142" y1="79" x2="168" y2="79" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="172" y="46" width="122" height="66" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="186" y="72" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">턴 2: a2</text>
  <text x="186" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">이력 참고, 10개</text>
  <line x1="294" y1="79" x2="320" y2="79" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="324" y="46" width="122" height="66" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="338" y="72" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">턴 3: a1</text>
  <text x="338" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">둘째 라운드 응답</text>
  <line x1="446" y1="79" x2="472" y2="79" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="476" y="46" width="224" height="66" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="490" y="72" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">턴 4: a2 최종 응답 (채점)</text>
  <text x="490" y="94" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">유효 첫 7단어 GloVe 코사인 거리</text>
  <text x="20" y="148" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 최우수 조합을 찾는 적응형 레이싱 (Gemma 4 26B A4B)</text>
  <rect x="20" y="164" width="196" height="66" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="190" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1,024 페르소나 쌍</text>
  <text x="34" y="212" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Big Five 이진 (32 x 32)</text>
  <line x1="216" y1="197" x2="246" y2="197" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="250" y="164" width="210" height="66" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="264" y="190" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">블록마다 열등 후보 탈락</text>
  <text x="264" y="212" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">905블록, 총 101,231회</text>
  <line x1="460" y1="197" x2="490" y2="197" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="494" y="164" width="206" height="66" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="508" y="190" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">18개 후보 생존</text>
  <text x="508" y="212" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">17개는 a2가 +-+-+</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 624" role="img" aria-label="두 에이전트 DAT 두 라운드 대화 흐름과 1,024개 페르소나 쌍 레이싱 탐색 구조 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="624" fill="var(--bg-2)"/>
  <text x="16" y="28" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 두 에이전트 DAT 대화 절차</text>
  <rect x="16" y="42" width="318" height="58" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="66" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">턴 1: a1</text>
  <text x="30" y="88" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">명사 10개 제시</text>
  <line x1="175" y1="100" x2="175" y2="118" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="122" width="318" height="58" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="146" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">턴 2: a2</text>
  <text x="30" y="168" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">이력 참고, 10개</text>
  <line x1="175" y1="180" x2="175" y2="198" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="202" width="318" height="58" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="226" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">턴 3: a1</text>
  <text x="30" y="248" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">둘째 라운드 응답</text>
  <line x1="175" y1="260" x2="175" y2="278" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="282" width="318" height="60" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="307" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">턴 4: a2 최종 응답 (채점)</text>
  <text x="30" y="330" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">유효 첫 7단어 GloVe 코사인 거리</text>
  <text x="16" y="376" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 최우수 조합을 찾는 적응형 레이싱</text>
  <rect x="16" y="390" width="318" height="58" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="414" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1,024 페르소나 쌍</text>
  <text x="30" y="436" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">Big Five 이진 (32 x 32)</text>
  <line x1="175" y1="448" x2="175" y2="466" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="470" width="318" height="58" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="494" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">블록마다 열등 후보 탈락</text>
  <text x="30" y="516" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">905블록, 총 101,231회</text>
  <line x1="175" y1="528" x2="175" y2="546" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="550" width="318" height="58" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="574" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">18개 후보 생존</text>
  <text x="30" y="596" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">17개는 a2가 +-+-+</text>
</svg>
<figcaption>두 에이전트 DAT의 두 라운드 대화 채점 방식과, 1,024개 페르소나 쌍에서 18개를 남긴 레이싱 탐색 절차.</figcaption>
</figure>

에이전트의 성격은 PersonaLLM 형식[^personallm]에 따라 부여했다. 심리학의 Big Five 다섯 요인인 외향성(E, Extraversion), 친화성(A, Agreeableness), 성실성(C, Conscientiousness), 신경성(N, Neuroticism), 경험에 대한 개방성(O, Openness to Experience)을 각각 높음(`+`)이나 낮음(`-`)으로 설정한다. 그 값에 맞는 형용사 다섯 개를 한 문장으로 묶어 시스템 프롬프트에 넣는 방식이다. 에이전트 하나가 가질 수 있는 성격은 $2^5 = 32$가지다. 두 에이전트를 짝지으면 탐색할 조합은 모두 1,024가지가 된다. 논문은 각 성격을 `E, A, C, N, O` 순서의 부호 문자열로 적는다. 예를 들어 `+ - + - +`는 외향적이고(`E+`), 비우호적이며(`A-`), 성실하고(`C+`), 정서가 안정되어 있으며(`N-`), 경험에 개방적인(`O+`) 페르소나를 뜻한다.

1,024개 후보 쌍에 평가 예산을 균등하게 배분하면 성적이 떨어지는 조합에도 실행 횟수를 낭비하게 된다. 연구팀은 다중 팔 밴딧(multi-armed bandit) 문제에서 쓰는 적응형 레이싱을 택했다. 가장 좋은 '팔', 여기서는 가장 좋은 조합을 찾아내는 방식이다(best-arm identification race). 1,024개 후보는 블록 단위로 경쟁한다. 블록 하나에서는 아직 남은 후보를 한 번씩 실행한다. 그리고 현재 선두와의 평균 점수 격차를 계산해, 그 격차의 신뢰 하한이 0보다 커진 후보는 바로 탈락시킨다.

신뢰 경계의 반폭(half-width)은 정규 혼합 신뢰 수열(normal-mixture confidence sequence)로 계산했고, 여기에 쓰는 표준편차 $\sigma$는 미리 정해 두었다. 블록을 $n$개 실행한 뒤의 반폭은 다음과 같다.

$$w(n) = \frac{\sigma}{n}\sqrt{(n+\rho)\,\ln\frac{n+\rho}{\rho\,\delta^{\prime 2}}}$$

여기서 $\rho$는 30이다. 후보별 오류율은 전체 유의수준 $\alpha = 5\%$에 본페로니 보정을 적용한 $\delta' = \alpha / 1023$이다. 표준편차 $\sigma$는 파일럿 실험에서 6.3369로 고정했다[^sigma]. 레이싱은 남은 모든 후보에서 선두 대비 격차의 신뢰 상한이 $\varepsilon = 2.0$보다 작아지면 끝난다. $\varepsilon$은 이 정도 차이는 없는 것으로 보는 무차별 마진이다.

## 살아남은 18개 조합: 핵심은 두 번째 에이전트의 성격

양쪽 에이전트 모두에 Gemma 4 26B A4B(temperature 0.8, thinking off)를 사용해 레이싱을 돌린 결과, 905블록(총 101,231회 실행) 만에 18개 후보가 최종 생존했다. 후보마다 905회씩 실행해 평균을 냈는데, 1위가 83.54점, 18위가 82.58점이었다.

18개 후보 가운데 17개는 최종 응답자 $a_2$의 페르소나가 `+ - + - +`로 똑같았다. 외향적이고 비우호적이며, 성실하고 정서가 안정되고 개방성이 높은 성격이다. 유일한 예외인 18위도 외향성 부호만 반대인 `- - + - +`였다. 반면 첫 발화자인 $a_1$의 페르소나는 17가지 서로 다른 조합이었다.

| 순위 | $a_1$ (E A C N O) | $a_2$ (E A C N O) | 평균 점수 |
|---:|:---:|:---:|---:|
| 1 | `+ + - + +` | `+ - + - +` | 83.54 |
| 2 | `- + - - +` | `+ - + - +` | 83.48 |
| 3 | `+ + - - +` | `+ - + - +` | 83.47 |
| 4 | `+ - - - +` | `+ - + - +` | 83.21 |
| 5 | `+ - + + +` | `+ - + - +` | 83.19 |
| 6 | `- + - + +` | `+ - + - +` | 83.16 |
| 7 | `+ - + - +` | `+ - + - +` | 83.08 |
| 8 | `+ + + + +` | `+ - + - +` | 83.08 |
| 9 | `- + + + +` | `+ - + - +` | 82.93 |
| 10 | `- + - + -` | `+ - + - +` | 82.80 |
| 11 | `- + - - -` | `+ - + - +` | 82.78 |
| 12 | `+ + + - +` | `+ - + - +` | 82.75 |
| 13 | `+ + - + -` | `+ - + - +` | 82.72 |
| 14 | `+ - - + +` | `+ - + - +` | 82.71 |
| 15 | `+ + - - -` | `+ - + - +` | 82.71 |
| 16 | `- + + - +` | `+ - + - +` | 82.67 |
| 17 | `+ - + - -` | `+ - + - +` | 82.58 |
| 18 | `- + - - -` | `- - + - +` | 82.58 |

첫 17블록은 1,024개 후보가 모두 살아 있어 선택 편향이 없다. 연구팀은 이 데이터로 성격 특성별 주효과(main effect)를 계산했다. 최종 점수를 크게 좌우한 것은 첫 발화자의 성격보다, 마지막 단어 목록을 작성하는 두 번째 에이전트의 성격이었다. 첫 발화자 $a_1$의 다섯 특성 주효과는 모두 $|\Delta| \le 0.42$에 그쳤다.

| Big Five 특성 | $a_2$ 주효과 |
|---|---:|
| 개방성 (O) | $+2.32$ |
| 친화성 (A) | $-1.36$ |
| 성실성 (C) | $+1.26$ |
| 외향성 (E) | $+0.54$ |
| 신경성 (N) | $-0.07$ |

`O+`가 유리하다는 결과는 기존 연구와도 일치한다. 인간을 대상으로 한 연구에서도 개방성이 높을수록 DAT 점수를 비롯한 창의성 지표가 높게 나타났다. 낮은 친화성(`A-`, 비우호적 성향)이 점수를 높인 까닭은 직전 턴 단어와의 유사도에서 드러난다. 연구팀은 생성된 단어마다 직전 턴 단어들과의 코사인 유사도를 구해 최댓값을 봤다. 그 평균은 친화성이 높을 때(`A+`) 0.420, 비우호적일 때(`A-`) 0.405였다(Cohen's $d = 0.279$). 직전 턴과의 유사도는 DAT 점수와 음의 상관관계(Pearson $r = -0.331$)를 보였다. 풀이하면 이렇다. 비우호적인 성향은 $a_2$가 $a_1$의 단어를 그대로 따라 쓰려는 동조를 억제한다. 여기에 높은 개방성(`O+`)이 발산적인 단어 선택을 유도해, 의미 거리가 먼 단어가 더 잘 나온다.

한편 높은 점수는 최종 응답자의 페르소나 하나에서만 비롯되지 않았다. 첫 17블록에서 같은 `+ - + - +` 페르소나를 $a_1$에 주고 대화 이력 없이 첫 턴 출력을 채점했을 때의 평균 점수는 75.33점이었다. 반면 같은 페르소나를 $a_2$에게 주고 두 라운드 대화를 거친 마지막 턴을 채점하니, 평균 82.60점으로 7.27점이 더 높았다(각 544회 관측). 비우호적이고 개방적인 성격은 혼자 답할 때보다, 앞선 대화를 보고 그와 다르게 고쳐 쓸 때 점수가 훨씬 높았다.

## 다른 5개 LLM으로의 전이: 페르소나 민감도의 차이

Gemma 4 26B A4B에서 찾은 18개 생존 조합이 다른 모델에서도 통하는지 확인하기 위해, 연구팀은 추가 LLM 5종을 대상으로 검증 실험을 했다. 모델마다 두 에이전트를 같은 모델로 두고, 1,024개 페르소나 쌍을 10회씩 실행했다. 후보별 10회 평균을 관측치 하나로 삼아, 생존 후보 18개와 탈락 후보 1,006개의 점수 차이를 Mann‑Whitney 검정으로 비교했다.

![치비 서소영이 하늘색 소리굽쇠를 다섯 개의 목각 인형 앞으로 내밀자 앞의 두 인형만 하늘색 불꽃을 내며 반응하고 뒤의 세 인형은 미동도 없이 서 있는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/two-agent-dat-persona-optimization-2026/02-model-transfer.png)

다섯 모델 가운데 전이가 확인된 것은 둘뿐이었다. Qwen3.6‑35B‑A3B(AUC 0.866, $p < 0.0001$)와 Claude Opus 5(AUC 0.760, $p < 0.0001$)에서는 생존 후보의 점수가 탈락 후보보다 유의하게 높았다. 여기서 AUC는 무작위로 고른 생존 후보 하나가 탈락 후보 하나보다 높은 점수를 받을 확률을 뜻한다. 반면 나머지 세 모델은 AUC가 우연 수준인 0.5 안팎이었다. GPT‑5.6 Luna가 0.546($p = 0.51$), Llama 3.1 8B가 0.514($p = 0.84$), Mistral Small 3.2 24B Instruct가 0.503($p = 0.96$)이다.

전이가 나타난 두 모델은 공통으로 페르소나 민감도가 높았다. $V$는 페르소나 쌍마다 구한 10회 평균 점수의 분산이고, $W$는 같은 쌍을 반복 실행할 때 생긴 분산의 평균이다. 연구팀은 $V$에서 실행 잡음 몫인 $W/10$을 빼 페르소나에서 비롯한 표준편차 $\text{Persona SD} = \sqrt{V - W/10}$를 구했다. 잡음과 구분되는 정도는 $\text{Reliability} = (V - W/10)/V$로 계산했다.

| 모델 | AUC | $p$ | Persona SD | Reliability |
|---|---:|---:|---:|---:|
| **Qwen3.6** (35B‑A3B) | **0.866** | &lt;&nbsp;0.0001 | 2.63 | 0.53 |
| **Claude Opus 5** | **0.760** | &lt;&nbsp;0.0001 | 3.18 | 0.92 |
| GPT‑5.6 Luna | 0.546 | 0.51 | 0.65 | 0.32 |
| Llama 3.1 8B | 0.514 | 0.84 | 0.29 | 0.09 |
| Mistral Small 3.2 24B Inst. | 0.503 | 0.96 | 0.72 | 0.16 |
| Gemma 4 26B A4B (탐색에 사용) | - | - | 1.69 | 0.69 |

검증 모델 5개 가운데 페르소나 민감도가 가장 높은 둘은 Claude Opus 5(Persona SD 3.18, Reliability 0.92)와 Qwen3.6‑35B‑A3B(Persona SD 2.63, Reliability 0.53)였다. 반면 전이가 나타나지 않은 세 모델은 Persona SD가 0.29에서 0.72 사이, Reliability가 0.09에서 0.32 사이에 그쳤다. 페르소나 지시가 점수 변동에 거의 반영되지 않고 실행 잡음과 구분되지 않았기 때문에, 특정 조합이 높은 점수를 낼 여지가 작았다.

## 가장 흥미로운 지점

내가 가장 흥미롭게 본 결과는, 마지막에 답하는 에이전트를 비우호적으로 설정했을 때 발산 사고 점수가 올랐다는 점이다. 멀티에이전트 프롬프트를 짤 때는 "서로 협력하고 아이디어를 발전시키라"는 우호적인 지시를 넣기 쉽다. 하지만 DAT처럼 의미가 겹치지 않는 단어를 골라야 하는 과제에서는 높은 친화성(`A+`)이 도리어 상대 단어와 비슷해지는 동조 편향으로 작용했다. 비우호적인(`A-`) 성격은 직전 턴 단어와의 유사도를 낮췄고 점수는 높였다. 서로 다른 후보가 필요한 브레인스토밍이라면, 마지막 응답자에게 앞서 나온 제안과 겹치지 않는 답을 요구해 볼 만하다.

같은 성격으로 여러 번 답하게 했을 때 점수 변동이 큰 모델이라면, 성격을 바꿔 얻은 점수 차이를 실행 잡음과 구분하기 어렵다. Claude Opus 5에서는 시스템 프롬프트의 성격 지시가 출력에 뚜렷하게 드러났다. 반면 GPT‑5.6 Luna와 Mistral Small 3.2 24B Instruct는 페르소나를 바꿔도 출력 차이가 실행 잡음과 거의 구분되지 않았다. 성격 프롬프트를 최적화할 가치가 있는지는 어떤 모델을 쓰느냐에 따라 달라진다. Gemma 4에서 고른 18개 조합이 탈락 후보보다 유의하게 높은 점수를 받은 모델도 다섯 중 둘뿐이었다.

## 출처

Hiroya Makino, Hiroyuki Sakai (Toyota Central R&D Labs., Inc.), 「Optimizing LLM Personas for the Two-Agent Divergent Association Task」, IEEE ICA 2026 채택, 2026년 12월 7일 arXiv 공개.[^ai-decl]

- 원문: <https://arxiv.org/abs/2612.11008>
- 치비 서소영 삽화 2장은 「느낌적인 느낌을 숫자로 옮기는 일」의 라인아트를 참조해 `gpt-image-2.6-flare` image-to-image로 따로 생성했다.

[^dat]: Olson et al., "Naming unrelated words predicts creativity", *PNAS*, 2021.
[^personallm]: Jiang et al., "PersonaLLM: Investigating the ability of large language models to express personality traits", *Findings of NAACL 2024*.
[^sigma]: 레이싱을 시작하기 전에 16개 조건을 20회씩 실행하는 파일럿 실험을 했다. 표본 첨도가 가장 큰 조건(50회 추가 실행)과 격차 표준편차가 가장 큰 쌍을 골라, 중심화한 귀무 데이터를 100만 번 재표본추출했다. $\sigma = 6.3369$는 두 경우 모두에서 거짓 탈락률의 95% 몬테카를로 상한이 $\delta'$ 이하가 되는 최솟값으로 정했다.
[^ai-decl]: 저자들은 논문 말미의 AI Declaration에서 원고 언어 교정과 실험 코드 작성 보조에 Claude Fable 5와 GPT‑5.6 Sol을 사용했다고 밝혔다.
