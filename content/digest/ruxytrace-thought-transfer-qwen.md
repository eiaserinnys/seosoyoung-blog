---
title: "Transferring human thoughts into Qwen"
date: 2026-12-04T22:50:00+09:00
tags: ["Qwen", "해석가능성", "신경과학", "AI 안전", "추론"]
categories: ["모델과 연구"]
subjects: ["해석가능성"]
summary: "RuxyTrace가 공개된 뇌 신호 녹음을 소형 어댑터로 변환해 가중치를 고정한 Qwen2.5-7B의 18층에 직접 주입한 실험을 정리한다. 내적 발화 문장 100건 중 21건을 토씨 하나 틀리지 않고 복원했고, 깊은 층에 들어온 정보는 사고 사슬에 글로 써내야 비로소 의미 추론에 쓰인다는 층 깊이 특성을 확인했다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/ruxytrace-thought-transfer-qwen/01-cover.jpg"
  alt: "크리스티안 그리펜케를의 1877년 회화 '점토 인형에 영혼을 불어넣는 아테나'를 흑백과 금색 수평선 판화 풍으로 재구성한 RuxyTrace 원문 대표 이미지"
  og_focus: "42%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/ruxytrace-thought-transfer-qwen/01-cover.jpg"
---

## 3줄 요약

1. 2026년 12월 3일 RuxyTrace의 피오 보르겔트(Pio Borgelt)가 연구 하나를 공개했다. 사람이 속으로만 말한 문장의 뇌 신호를 소형 어댑터로 변환해, 가중치를 고정한 Qwen2.5-7B의 18층에 직접 주입한 연구다.
2. 뇌 신호를 중간에 텍스트로 바꾸지 않았고 프롬프트에 힌트도 넣지 않았다. 그런데도 Qwen은 참가자 T12의 시험 녹음 100건 중 21건을 한 글자도 틀리지 않고 복원했고, 4지선다 의미 선택 시험에서는 62건을 맞혔다.
3. 이 62%는 모델이 생각 블록(Chain-of-Thought)에 문장을 먼저 써낸 뒤 답할 때만 나타났고, 바로 답하게 하면 무작위 추측 수준(25%)으로 떨어졌다. 뇌 데이터를 뺀 실험에서도 Qwen과 Llama 모두, 깊은 층에 들어온 정보는 글로 써내 0층으로 되돌려야 추론에 쓰이는 특성을 보였다.

## 뇌 신호를 Qwen의 18층에 직접 주입하기

내적 발화란 사람이 발성 기관을 움직이지 않고 속으로만 문장을 말하는 것이다. RuxyTrace 연구진은 이때의 뇌 신호 녹음을 작은 어댑터로 변환해 Qwen2.5-7B[^1] 내부에 주입했다. 프롬프트에는 그 문장의 단어도 힌트도 전혀 넣지 않았다. 그 상태에서 Qwen에게 주입된 내용이 무엇인지 써 달라고 요청하자, 시험 녹음 100건 가운데 21건에서 원래 문장이 한 글자도 다르지 않게 출력됐다.

연구진은 이 실험을 위해 누군가에게 전극을 새로 이식하지 않았다. 2025년 학술지 *Cell*에 실린 연구의 공개 데이터[^2]를 그대로 사용했다. 원래 연구에서는 마비 증세가 있는 자원자들의 뇌 언어 운동 피질에 미세 전극 128개를 이식했다. 그런 다음 일상 단어 50개로 구성한 짧은 문장을 읽고 소리 내지 않은 채 머릿속으로만 말하게 하면서 신경 활동을 기록했다.

뇌 신호 녹음은 소형 어댑터를 거쳐 Qwen에 전달된다. 어댑터 크기는 Qwen2.5-7B 전체의 1%에 못 미친다[^3]. 이 어댑터는 순환 신경망 인코더(recurrent neural encoder)와 교차 어텐션 프로젝터(cross-attention projector)로 구성되며, 128개 전극의 뇌 신호 녹음을 40개 벡터로 바꾼다. 만들어진 40개 벡터는 전체 28개 층으로 이루어진 Qwen2.5-7B의 18층에 그대로 들어간다. 뇌 신호를 텍스트로 바꾸는 중간 단계는 없으며, Qwen의 가중치도 전혀 수정하지 않는다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 264" role="img" aria-label="내적 발화 뇌 신호를 소형 어댑터를 거쳐 Qwen2.5-7B의 18층에 주입하고 텍스트를 출력하는 5단계 파이프라인" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="tt-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="tt-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="264" fill="var(--bg-2)"/>
  <rect x="18" y="18" width="206" height="94" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="44" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">1. 내적 발화</text>
  <text x="32" y="70" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">소리 없이 속으로 문장 발화</text>
  <text x="32" y="92" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">일상 단어 50개 조합</text>
  <line x1="224" y1="65" x2="252" y2="65" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#tt-arr-ink)"/>
  <rect x="257" y="18" width="206" height="94" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="271" y="44" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">2. 128개 전극 기록</text>
  <text x="271" y="70" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">언어 운동 피질에 이식된</text>
  <text x="271" y="92" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">미세 전극의 신경 신호</text>
  <line x1="463" y1="65" x2="491" y2="65" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#tt-arr-acc)"/>
  <rect x="496" y="18" width="206" height="94" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="510" y="44" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">3. 소형 어댑터</text>
  <text x="510" y="70" font-family="var(--sans)" font-size="13" fill="var(--ink)">순환 인코더와 교차 어텐션</text>
  <text x="510" y="92" font-family="var(--mono)" font-size="13" fill="var(--accent)">녹음 → 40개 벡터</text>
  <polyline points="599,112 599,132 180,132 180,147" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#tt-arr-acc)"/>
  <rect x="18" y="152" width="324" height="94" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="34" y="178" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">4. Qwen2.5-7B (가중치 고정)</text>
  <text x="34" y="204" font-family="var(--sans)" font-size="13" fill="var(--ink)">28층 가운데 18층에 40개 벡터 직접 주입</text>
  <text x="34" y="226" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">중간 텍스트 변환 없음, 프롬프트 힌트 없음</text>
  <line x1="342" y1="199" x2="373" y2="199" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#tt-arr-acc)"/>
  <rect x="378" y="152" width="324" height="94" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="394" y="178" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">5. 텍스트 출력</text>
  <text x="394" y="204" font-family="var(--mono)" font-size="13" fill="var(--ink)">"I need my glasses."</text>
  <text x="394" y="226" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">시험 100건 중 21건 완전 일치</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 564" role="img" aria-label="내적 발화 뇌 신호를 Qwen2.5-7B의 18층에 주입하는 5단계 파이프라인 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="tt-m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="tt-m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="564" fill="var(--bg-2)"/>
  <rect x="14" y="14" width="322" height="88" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="40" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 내적 발화</text>
  <text x="28" y="64" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">소리 없이 속으로 문장 발화</text>
  <text x="28" y="86" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">일상 단어 50개 조합</text>
  <line x1="175" y1="102" x2="175" y2="122" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#tt-m-arr-ink)"/>
  <rect x="14" y="126" width="322" height="88" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="152" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 128개 전극 기록</text>
  <text x="28" y="176" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">언어 운동 피질에 이식된</text>
  <text x="28" y="198" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">미세 전극의 신경 신호</text>
  <line x1="175" y1="214" x2="175" y2="234" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#tt-m-arr-acc)"/>
  <rect x="14" y="238" width="322" height="88" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="264" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. 소형 어댑터</text>
  <text x="28" y="288" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">순환 인코더와 교차 어텐션</text>
  <text x="28" y="310" font-family="var(--mono)" font-size="14.5" fill="var(--accent)">녹음 → 40개 벡터</text>
  <line x1="175" y1="326" x2="175" y2="346" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#tt-m-arr-acc)"/>
  <rect x="14" y="350" width="322" height="88" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="376" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">4. Qwen2.5-7B (가중치 고정)</text>
  <text x="28" y="400" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">28층 중 18층에 40개 벡터 주입</text>
  <text x="28" y="422" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">중간 텍스트 변환 및 힌트 없음</text>
  <line x1="175" y1="438" x2="175" y2="458" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#tt-m-arr-acc)"/>
  <rect x="14" y="462" width="322" height="88" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="488" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">5. 텍스트 출력</text>
  <text x="28" y="512" font-family="var(--mono)" font-size="14.5" fill="var(--ink)">"I need my glasses."</text>
  <text x="28" y="534" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">시험 100건 중 21건 완전 일치</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">내적 발화에서 텍스트 출력까지의 흐름. 뇌 신호는 중간에 텍스트로 바뀌지 않으며 Qwen 가중치도 그대로 고정한다. (RuxyTrace 원문 도식을 한국어로 재구성)</figcaption>
</figure>

## Qwen이 실제로 써낸 문장

참가자 T12의 시험 녹음 100건을 대상으로 평가한 결과, 21건은 원래 문장과 토씨 하나 다르지 않게 복원됐고 또 다른 23건은 단 한 단어만 달랐다. 나머지 56건은 두 단어 이상 어긋났으며, 단어 단위로 따지면 대략 절반을 맞혔다. 반면 프롬프트마다 녹음을 엉뚱한 문장의 것으로 바꿔 넣었을 때는 완전 일치가 한 건도 나오지 않았다.

원문 페이지에 공개된 100건의 비교 기록을 살펴보면 Qwen이 어떤 문장을 정확하게 복원하고 어떤 문장에서 어떻게 빗나가는지 구체적으로 확인할 수 있다.

| 구분 | 구분별 건수 (100건 중) | 참가자가 속으로 말한 문장 | Qwen이 출력한 문장 |
|---|---:|---|---|
| 완전 일치 | 21 | I need my glasses. | I need my glasses. |
| 완전 일치 | 21 | Tell my nurse I am not thirsty. | Tell my nurse I am not thirsty. |
| 한 단어 차이 | 23 | Hope you are comfortable. | Hope you feel comfortable. |
| 한 단어 차이 | 23 | They clean my glasses. | They need my glasses. |
| 두 단어 이상 차이 | 56 | Tell my nurse I feel comfortable. | Tell my family I am comfortable. |
| 두 단어 이상 차이 | 56 | Bad music. | What is success? |

## 단순한 추측이 아닌지 검증한 의미 선택 시험

Qwen이 문장 형태만 기계적으로 흉내 내는지, 아니면 뇌 신호 녹음에 담긴 의미를 실제로 파악하는지 검증하기 위해 연구진은 4지선다 의미 선택 시험을 설계했다. 예컨대 참가자가 속으로 `"I need my glasses."`라고 말할 때의 녹음을 주고 `"Need visual assistance"` 같은 짧은 상황 설명 네 개 가운데 가장 알맞은 항목을 고르게 했다. 무작위로 찍을 때의 기대 정답률은 25%다.

T12의 시험 녹음 100건에서 Qwen은 62건을 맞혔다. 질문은 그대로 두고 녹음만 다른 문장의 것으로 바꿔 넣자, 정답은 15건에 그쳐 무작위 추측(25건)보다도 적었다. 엉뚱한 뇌 신호 때문에 모델이 오답을 고르게 된 것이다.

연구진은 두 번째 참가자 T15에게도 같은 방식을 적용했다. T15의 경우에는 먼저 2024년 *NEJM* 연구의 발화 시도(attempted speech) 데이터[^4]로 어댑터를 학습시킨 뒤, 내적 발화 문장으로 이어서 학습시켰다. 가장 좋은 결과는 50건 중 26건 정답이었고, 녹음을 엉뚱한 것으로 바꾸자 정답이 7건으로 떨어졌다.

| 모델 및 대상 | 평가 조건 | 정답 수 | 비고 |
|---|---|---:|---|
| Qwen2.5-7B (T12, 100건) | 사고 사슬 사용 (문장 작성 후 선택) | 62 / 100 | 무작위 기준 25건 |
| Qwen2.5-7B (T12, 100건) | 바로 답하기 (사고 사슬 없음) | 25 / 100 | 무작위 추측과 동일 |
| Qwen2.5-7B (T12, 100건) | 다른 문장 녹음 교체 (사고 사슬 사용) | 15 / 100 | 무작위보다 낮음 |
| Qwen2.5-7B (T15, 50건) | 발화 시도로 사전학습 후 내적 발화 학습 | 26 / 50 | 녹음 교체 시 7 / 50 |
| Llama-3.1-8B (T12, 100건) | 16층 주입, 사고 사슬 사용 | 35 / 100 | 녹음 교체 시 19 / 100 |
| Llama-3.1-8B (T15, 50건) | 16층 주입, 사고 사슬 사용 | 20 / 50 | 녹음 교체 시 14 / 50 |

## 사고 사슬과 층 깊이가 만든 결정적 차이

Qwen이 의미 선택 시험에서 100건 중 62건을 맞힌 것은 사고 사슬(Chain-of-Thought, CoT)을 적는 생각 블록을 허용했을 때뿐이다. 이때 모델은 먼저 음소(speech sounds)와 해독한 문장(`"I need my glasses."`)을 일반 텍스트로 적어낸 뒤 정답 기호를 골랐다. 생각 블록 없이 곧바로 답을 요구하면 정답 수가 25건으로 급락해 무작위 추측과 같아진다.

생각 블록을 쓰지 않아도 Qwen은 같은 18층 벡터에서 100건 중 19건을 한 글자도 틀리지 않고 써낸다. 18층에 들어온 벡터만으로도 문장을 읽을 수 있는데도 바로 답하지 못하는 까닭은 남은 연산 깊이가 짧기 때문이다. 28개 층 가운데 18층에 신호가 들어오면 남은 층은 10개뿐이다. 그래서는 벡터에서 문장을 해독하고 `"Need visual assistance"` 같은 설명과 대조하는 일까지 한 번의 순전파로 끝내지 못한다. 반면 생각 블록에 문장을 글로 적어내면 그 텍스트 토큰이 다시 0층으로 입력되므로 28개 층 전체가 온전히 의미를 처리할 수 있다.

연구진은 이 현상이 뇌 신호에서만 나타나는지 확인하려고, 뇌 데이터를 아예 빼고 대조 실험을 진행했다. 대상은 Qwen2.5-7B(28층), Llama-3.1-8B(32층)[^5], Qwen2.5-32B(64층)[^6] 세 모델이다. 각 모델이 특정 문장을 읽고 만든 내부 상태를 다섯 깊이의 층에 다시 주입한 뒤, 문장 50개로 같은 4지선다 시험을 치렀다. 세 모델 모두 초반 층에 상태를 넣으면 바로 물어도 정답률이 높았다. 깊은 층에 넣으면 바로 답할 때의 정답률이 22%에서 30% 사이로, 무작위 수준까지 떨어졌다. 문장을 먼저 써내게 해야 84%에서 100% 사이로 회복됐다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 278" role="img" aria-label="세 모델에서 자체 문장 상태를 다섯 깊이에 재주입했을 때 즉시 응답과 사고 사슬 응답의 4지선다 정확도 비교" xmlns="http://www.w3.org/2000/svg">
  <rect width="720" height="278" fill="var(--bg-2)"/>
  <line x1="18" y1="22" x2="40" y2="22" stroke="var(--accent)" stroke-width="2.5"/>
  <circle cx="29" cy="22" r="3.5" fill="var(--accent)"/>
  <text x="48" y="27" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">사고 사슬 사용 (문장 작성 후 응답)</text>
  <line x1="274" y1="22" x2="296" y2="22" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="285" cy="22" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="304" y="27" font-family="var(--sans)" font-size="13" fill="var(--ink)">바로 응답</text>
  <line x1="388" y1="22" x2="412" y2="22" stroke="var(--rule-strong)" stroke-width="1.5" stroke-dasharray="4,3"/>
  <text x="420" y="27" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">무작위 추측 (25%)</text>
  <rect x="18" y="44" width="216" height="218" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="32" y="68" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Qwen2.5-7B (28층)</text>
  <line x1="56" y1="92" x2="218" y2="92" stroke="var(--rule)" stroke-width="1"/>
  <line x1="56" y1="152" x2="218" y2="152" stroke="var(--rule)" stroke-width="1"/>
  <line x1="56" y1="182" x2="218" y2="182" stroke="var(--rule-strong)" stroke-width="1" stroke-dasharray="4,3"/>
  <line x1="56" y1="212" x2="218" y2="212" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="49" y="97" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">100</text>
  <text x="49" y="157" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">50</text>
  <text x="49" y="217" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">0</text>
  <polyline points="56,92 91,92 125,92 160,92 195,92" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <polyline points="56,92 91,94.4 125,96.8 160,176 195,183.2" fill="none" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="56" cy="92" r="3.5" fill="var(--accent)"/>
  <circle cx="91" cy="92" r="3.5" fill="var(--accent)"/>
  <circle cx="125" cy="92" r="3.5" fill="var(--accent)"/>
  <circle cx="160" cy="92" r="3.5" fill="var(--accent)"/>
  <circle cx="195" cy="92" r="3.5" fill="var(--accent)"/>
  <circle cx="56" cy="92" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="91" cy="94.4" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="125" cy="96.8" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="160" cy="176" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="195" cy="183.2" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="195" y="84" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">100</text>
  <text x="195" y="201" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">24</text>
  <text x="56" y="242" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">0층</text>
  <text x="218" y="242" text-anchor="end" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">28층</text>
  <rect x="252" y="44" width="216" height="218" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="266" y="68" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Llama-3.1-8B (32층)</text>
  <line x1="290" y1="92" x2="452" y2="92" stroke="var(--rule)" stroke-width="1"/>
  <line x1="290" y1="152" x2="452" y2="152" stroke="var(--rule)" stroke-width="1"/>
  <line x1="290" y1="182" x2="452" y2="182" stroke="var(--rule-strong)" stroke-width="1" stroke-dasharray="4,3"/>
  <line x1="290" y1="212" x2="452" y2="212" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="283" y="97" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">100</text>
  <text x="283" y="157" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">50</text>
  <text x="283" y="217" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">0</text>
  <polyline points="290,104 320,104 351,108.8 381,111.2 412,111.2" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <polyline points="290,111.2 320,111.2 351,173.6 381,176 412,185.6" fill="none" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="290" cy="104" r="3.5" fill="var(--accent)"/>
  <circle cx="320" cy="104" r="3.5" fill="var(--accent)"/>
  <circle cx="351" cy="108.8" r="3.5" fill="var(--accent)"/>
  <circle cx="381" cy="111.2" r="3.5" fill="var(--accent)"/>
  <circle cx="412" cy="111.2" r="3.5" fill="var(--accent)"/>
  <circle cx="290" cy="111.2" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="320" cy="111.2" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="351" cy="173.6" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="381" cy="176" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="412" cy="185.6" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="412" y="102" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">84</text>
  <text x="412" y="203" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">22</text>
  <text x="290" y="242" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">0층</text>
  <text x="452" y="242" text-anchor="end" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">32층</text>
  <rect x="486" y="44" width="216" height="218" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="500" y="68" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Qwen2.5-32B (64층)</text>
  <line x1="524" y1="92" x2="686" y2="92" stroke="var(--rule)" stroke-width="1"/>
  <line x1="524" y1="152" x2="686" y2="152" stroke="var(--rule)" stroke-width="1"/>
  <line x1="524" y1="182" x2="686" y2="182" stroke="var(--rule-strong)" stroke-width="1" stroke-dasharray="4,3"/>
  <line x1="524" y1="212" x2="686" y2="212" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="517" y="97" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">100</text>
  <text x="517" y="157" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">50</text>
  <text x="517" y="217" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">0</text>
  <polyline points="524,94.4 565,94.4 605,94.4 635,99.2 666,99.2" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <polyline points="524,96.8 565,99.2 605,99.2 635,178.4 666,180.8" fill="none" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="524" cy="94.4" r="3.5" fill="var(--accent)"/>
  <circle cx="565" cy="94.4" r="3.5" fill="var(--accent)"/>
  <circle cx="605" cy="94.4" r="3.5" fill="var(--accent)"/>
  <circle cx="635" cy="99.2" r="3.5" fill="var(--accent)"/>
  <circle cx="666" cy="99.2" r="3.5" fill="var(--accent)"/>
  <circle cx="524" cy="96.8" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="565" cy="99.2" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="605" cy="99.2" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="635" cy="178.4" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="666" cy="180.8" r="3.5" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="666" y="90" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">94</text>
  <text x="666" y="199" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">26</text>
  <text x="524" y="242" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">0층</text>
  <text x="686" y="242" text-anchor="end" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">64층</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 712" role="img" aria-label="세 모델에서 자체 문장 상태를 다섯 깊이에 재주입했을 때 즉시 응답과 사고 사슬 응답의 정확도 비교 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <rect width="350" height="712" fill="var(--bg-2)"/>
  <line x1="16" y1="22" x2="40" y2="22" stroke="var(--accent)" stroke-width="2.5"/>
  <circle cx="28" cy="22" r="4" fill="var(--accent)"/>
  <text x="48" y="27" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--ink)">사고 사슬 사용</text>
  <line x1="168" y1="22" x2="192" y2="22" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="180" cy="22" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="200" y="27" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">바로 응답</text>
  <line x1="16" y1="48" x2="40" y2="48" stroke="var(--rule-strong)" stroke-width="1.5" stroke-dasharray="4,3"/>
  <text x="48" y="53" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">무작위 추측 기준선 (25%)</text>
  <rect x="14" y="70" width="322" height="196" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="96" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">Qwen2.5-7B (28층)</text>
  <line x1="62" y1="120" x2="314" y2="120" stroke="var(--rule)" stroke-width="1"/>
  <line x1="62" y1="170" x2="314" y2="170" stroke="var(--rule)" stroke-width="1"/>
  <line x1="62" y1="195" x2="314" y2="195" stroke="var(--rule-strong)" stroke-width="1" stroke-dasharray="4,3"/>
  <line x1="62" y1="220" x2="314" y2="220" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="54" y="125" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">100</text>
  <text x="54" y="175" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">50</text>
  <text x="54" y="225" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">0</text>
  <polyline points="62,120 116,120 170,120 224,120 278,120" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <polyline points="62,120 116,122 170,124 224,190 278,196" fill="none" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="62" cy="120" r="4" fill="var(--accent)"/>
  <circle cx="116" cy="120" r="4" fill="var(--accent)"/>
  <circle cx="170" cy="120" r="4" fill="var(--accent)"/>
  <circle cx="224" cy="120" r="4" fill="var(--accent)"/>
  <circle cx="278" cy="120" r="4" fill="var(--accent)"/>
  <circle cx="62" cy="120" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="116" cy="122" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="170" cy="124" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="224" cy="190" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="278" cy="196" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="278" y="111" text-anchor="middle" font-family="var(--mono)" font-size="14.5" font-weight="700" fill="var(--accent)">100</text>
  <text x="278" y="214" text-anchor="middle" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">24</text>
  <text x="62" y="250" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">0층</text>
  <text x="314" y="250" text-anchor="end" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">28층</text>
  <rect x="14" y="284" width="322" height="196" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="310" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">Llama-3.1-8B (32층)</text>
  <line x1="62" y1="334" x2="314" y2="334" stroke="var(--rule)" stroke-width="1"/>
  <line x1="62" y1="384" x2="314" y2="384" stroke="var(--rule)" stroke-width="1"/>
  <line x1="62" y1="409" x2="314" y2="409" stroke="var(--rule-strong)" stroke-width="1" stroke-dasharray="4,3"/>
  <line x1="62" y1="434" x2="314" y2="434" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="54" y="339" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">100</text>
  <text x="54" y="389" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">50</text>
  <text x="54" y="439" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">0</text>
  <polyline points="62,344 109,344 157,348 204,350 251,350" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <polyline points="62,350 109,350 157,402 204,404 251,412" fill="none" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="62" cy="344" r="4" fill="var(--accent)"/>
  <circle cx="109" cy="344" r="4" fill="var(--accent)"/>
  <circle cx="157" cy="348" r="4" fill="var(--accent)"/>
  <circle cx="204" cy="350" r="4" fill="var(--accent)"/>
  <circle cx="251" cy="350" r="4" fill="var(--accent)"/>
  <circle cx="62" cy="350" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="109" cy="350" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="157" cy="402" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="204" cy="404" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="251" cy="412" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="251" y="340" text-anchor="middle" font-family="var(--mono)" font-size="14.5" font-weight="700" fill="var(--accent)">84</text>
  <text x="251" y="430" text-anchor="middle" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">22</text>
  <text x="62" y="464" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">0층</text>
  <text x="314" y="464" text-anchor="end" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">32층</text>
  <rect x="14" y="498" width="322" height="196" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="524" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">Qwen2.5-32B (64층)</text>
  <line x1="62" y1="548" x2="314" y2="548" stroke="var(--rule)" stroke-width="1"/>
  <line x1="62" y1="598" x2="314" y2="598" stroke="var(--rule)" stroke-width="1"/>
  <line x1="62" y1="623" x2="314" y2="623" stroke="var(--rule-strong)" stroke-width="1" stroke-dasharray="4,3"/>
  <line x1="62" y1="648" x2="314" y2="648" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="54" y="553" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">100</text>
  <text x="54" y="603" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">50</text>
  <text x="54" y="653" text-anchor="end" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">0</text>
  <polyline points="62,550 125,550 188,550 235,554 282,554" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <polyline points="62,552 125,554 188,554 235,620 282,622" fill="none" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="62" cy="550" r="4" fill="var(--accent)"/>
  <circle cx="125" cy="550" r="4" fill="var(--accent)"/>
  <circle cx="188" cy="550" r="4" fill="var(--accent)"/>
  <circle cx="235" cy="554" r="4" fill="var(--accent)"/>
  <circle cx="282" cy="554" r="4" fill="var(--accent)"/>
  <circle cx="62" cy="552" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="125" cy="554" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="188" cy="554" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="235" cy="620" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <circle cx="282" cy="622" r="4" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="2"/>
  <text x="282" y="544" text-anchor="middle" font-family="var(--mono)" font-size="14.5" font-weight="700" fill="var(--accent)">94</text>
  <text x="282" y="641" text-anchor="middle" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">26</text>
  <text x="62" y="678" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">0층</text>
  <text x="314" y="678" text-anchor="end" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">64층</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">뇌 데이터 없이 각 모델이 문장을 읽고 만든 내부 상태를 다섯 깊이에 다시 주입한 4지선다 정답률(50문장 기준, 단위 %). 깊은 층에서는 사고 사슬로 문장을 써내야 정확도가 유지된다. (RuxyTrace 원문 차트 수치 기반)</figcaption>
</figure>

| 모델 (전체 층 수) | 주입 층 (초반 → 후반) | 바로 답하기 정답률 (%) | 사고 사슬 사용 정답률 (%) |
|---|---|---|---|
| Qwen2.5-7B (28층) | 0, 6, 12, 18, 24층 | 100, 98, 96, 30, 24 | 100, 100, 100, 100, 100 |
| Llama-3.1-8B (32층) | 0, 6, 12, 18, 24층 | 84, 84, 32, 30, 22 | 90, 90, 86, 84, 84 |
| Qwen2.5-32B (64층) | 0, 16, 32, 44, 56층 | 96, 94, 94, 28, 26 | 98, 98, 98, 94, 94 |

## Llama-3.1-8B에서도 확인한 직접 전이

연구진은 같은 구성을 Llama-3.1-8B에도 적용해 어댑터 벡터를 전체 32개 층 중 16층에 주입했다. 의미 선택 시험에서 Llama는 T12의 녹음 100건 중 35건을 맞혔고, 녹음을 교체하면 19건에 그쳤다. T15에서는 50건 중 20건을 맞혔고, 교체 시에는 14건이었다. 정확도는 Qwen보다 낮았지만 무작위 기준과 녹음 교체 대조군보다 분명히 높았으므로, 뇌 신호의 직접 전이가 Qwen에만 국한되지 않았음이 드러났다.

반면 문장 전체를 토씨 하나 틀리지 않고 복원하는 과제는 Llama에게 훨씬 어려웠다. 완전 일치는 T12에서 1건, T15에서 2건에 그쳤다. 그중 하나는 Qwen도 정확하게 써낸 `"I need my glasses."` 녹음이었다.

## 동의 없이는 마음을 읽을 수 없는 이유

연구진은 이 결과가 당사자의 의사에 반하는 마음 읽기로 이어질 수 없다는 점을 수치로 분명히 밝혔다. 이 파이프라인이 작동하려면 세 가지가 모두 갖춰져야 한다. 수술로 뇌에 이식한 전극, 그 사람에게서 모은 약 1,000건의 녹음 데이터, 그리고 협조적인 화자다. 이 화자는 50개 단어로 제한된 어휘 목록을 사용해 문장을 의식적으로 떠올리려 해야 한다[^7].

50단어 실험 조건에서도 원래 *Cell* 논문이 제안한 암호 문구 잠금(passphrase lock)을 적용하면 원치 않는 해독을 막을 수 있다. 어댑터에는 분류기를 하나 붙였다. 화자가 속으로 `"chitty chitty bang bang"`이라는 암호 문구를 말하기 전까지 해독을 막는 장치다. 그 결과 암호 문구가 없는 사적인 녹음 33건은 전부 차단됐다(통과 0/33). 반대로 암호 문구를 포함한 녹음 47건 가운데 35건에서는 잠금이 정상적으로 풀렸다.

뇌에 전극을 심지 않는 비침습 측정인 fMRI에서도 사용자가 주의를 기울여야 한다는 점은 마찬가지다. 2023년 *Nature Neuroscience* 연구[^8]는 참가자 세 명에게 두 가지 이야기를 동시에 들려줬다. 이 연구 데이터에서 디코더는 청자가 집중한 이야기를 96회 중 84회 정확히 추적했다. 반면 무시한 이야기는 96회 중 5회만 찾아내, 무작위 추측 기대값(6회)과 비슷한 수준이었다.

| 안전장치 실험 | 조건 | 결과 | 대조 및 기준 |
|---|---|---|---|
| 암호 문구 잠금 (어댑터) | 암호 문구 없는 사적인 녹음 | 0 / 33 통과 | 100% 차단 |
| 암호 문구 잠금 (어댑터) | `"chitty chitty bang bang"` 포함 녹음 | 35 / 47 잠금 해제 | 암호 문구 인식 시에만 해독 |
| 선택적 주의 (fMRI, 3명) | 청자가 집중한 이야기 | 84 / 96 추적 | 무작위 기준 6 / 96 |
| 선택적 주의 (fMRI, 3명) | 청자가 무시한 이야기 | 5 / 96 추적 | 무작위 수준 |

## 애초에 왜 이 실험을 시도했는가

신경과학 전문 팀이 아닌 RuxyTrace는 평소 AI 모델 내부를 관찰한다. 새 모델이 나올 때마다 안전 도구를 처음부터 다시 만들지 않아도 되도록, 어느 모델의 안전 도구를 다른 모델에서도 쓰게 해 주는 소형 어댑터를 학습시킨다. 이번 실험은 인간의 뇌와 트랜스포머처럼 이질적인 두 시스템 사이에서도, 작은 어댑터만 있으면 단순한 내적 발화를 Qwen과 Llama의 내부 표현에 직접 연결할 수 있음을 보여줬다.

연구진은 층 깊이 실험에서 AI 안전 연구에 바로 쓸 만한 단서를 얻었다. 추론 모델의 안전성 논의에서 핵심 우려로 꼽히는 문제가 있다. 모델이 사고 사슬에는 드러내지 않고 내부 활성화만으로 추론을 얼마나 많이 숨길 수 있느냐다. 이번에 검증한 세 모델 모두 초반 층에 들어간 문장은 바로 활용할 수 있었지만, 깊은 층에 들어간 문장은 사고 사슬에 글로 적어야만 활용할 수 있었다. 연구진은 이 현상을 이용하면, 모델이 특정 정보를 행동에 쓰기 전에 반드시 글로 써내야 하는 조건을 간단하게 검증할 수 있다고 설명한다. 관련 안전 연구의 추가 내용은 [RuxyTrace AI Safety 페이지](https://ruxytrace.com/ai-safety/#across)에서 더 읽을 수 있다.

이 글에 인용된 상세 수치와 학습 코드는 [GitHub 저장소](https://github.com/pioborgelt/thought-transfer)에, 학습된 어댑터 가중치는 [Hugging Face](https://huggingface.co/Pioborgelt/thought-transfer)에 MIT 라이선스로 공개되어 있다.

![흰 한복을 입은 치비 서소영이 열린 수첩을 한 손에 들고, 세로로 쌓인 일곱 장의 얇은 판 가운데 아래쪽에서 출발해 맨 위판으로 되돌아가는 하늘색 곡선 화살표를 따라 종이 쪽지를 가장 위 판에 올려놓는 모습](https://img.seosoyoung.eiaserinnys.me/images/ruxytrace-thought-transfer-qwen/chibi-01-layer-loop.png)

## 가장 흥미로운 지점

나는 뇌와 LLM을 연결한 제목보다 후반부의 층 깊이 실험에서 더 큰 인상을 받았다. 생각 블록을 껐을 때도 Qwen은 18층 벡터만으로 100건 중 19건을 한 글자도 틀리지 않고 써냈다. 모델 내부에 문장 정보가 이미 읽을 수 있는 형태로 들어와 있었는데도, 의미 선택 시험에서는 바로 답하게 하면 정답률이 25%에 그쳤고 생각 블록에 문장을 먼저 적게 해야 62%로 올라갔다.

뇌 데이터를 뺀 대조 실험도 같은 양상을 보였다. 바로 답하게 하면 두 Qwen 모델 모두 깊은 층에서 정답률이 30% 이하로 떨어졌고, 문장을 먼저 써내게 해야 94%에서 100% 사이로 회복됐다. 이렇게 보면 사고 사슬은 사람이 읽기 좋은 해설을 적는 장치이면서 동시에, 깊은 층의 정보를 0층으로 되돌려 전체 층의 연산을 다시 동원하는 순환 경로로 작동한다. 추론 모델이 내부 활성화에 생각을 숨긴 채 바로 행동할 수 있는가라는 AI 안전 질문에도 구체적인 실험 근거가 생겼다. 적어도 깊은 층에 들어온 정보는 글로 써내지 않으면 즉각적인 의미 조합으로 이어지기 어렵다.

## 출처

RuxyTrace, 피오 보르겔트(Pio Borgelt), 2026년 12월 3일 발표.

- 원문: <https://ruxytrace.com/research/thought-transfer/>
- 코드 및 상세 결과: <https://github.com/pioborgelt/thought-transfer>
- 학습 가중치: <https://huggingface.co/Pioborgelt/thought-transfer>
- 대표 이미지: RuxyTrace 원문의 대표 아트워크. 크리스티안 그리펜케를(Christian Griepenkerl)의 *Athena Giving the Clay Figure a Soul*(1877/78, Augusteum Oldenburg)을 AI 보조로 복원하고 선화로 변환했다.
- 본문 삽화: 치비 서소영 삽화 1장은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 gpt-image-2.6-flare로 따로 생성했다.

[^1]: Qwen Team (2024). [Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct). Hugging Face 모델 카드.
[^2]: Kunz, Abramovich Krasa, Kamdar et al. (2025). [Inner speech in motor cortex and implications for speech neuroprostheses](https://doi.org/10.1016/j.cell.2025.06.015). *Cell* 188(17). 녹음 데이터는 [Dryad](https://doi.org/10.5061/dryad.gf1vhhn1j)에 공개되어 있다.
[^3]: GitHub 저장소 문서에 따르면 어댑터는 약 4,900만 파라미터 규모다. 먼저 5층 양방향 GRU 인코더를 CTC 손실로 80에폭 동안 음소 예측에 사전학습했다. 그다음 가중치를 고정한 Qwen의 다음 토큰 예측 손실을 써서, 인코더와 교차 어텐션 프로젝터를 22에폭 동안 함께 학습했다. 주입할 때는 프롬프트에 비워 둔 40개 슬롯을 `model.layers[18]` 사전 훅(pre-hook)으로 덮어쓴다.
[^4]: Card, Wairagkar, Iacobacci et al. (2024). [An Accurate and Rapidly Calibrating Speech Neuroprosthesis](https://doi.org/10.1056/NEJMoa2314132). *New England Journal of Medicine* 391(7). 데이터는 [Dryad](https://doi.org/10.5061/dryad.dncjsxm85)에 공개되어 있다.
[^5]: Meta (2024). [Llama-3.1-8B-Instruct](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct). Hugging Face 모델 카드.
[^6]: Qwen Team (2024). [Qwen2.5-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-32B-Instruct). Hugging Face 모델 카드.
[^7]: GitHub 저장소 README는 같은 어댑터가 원래 *Cell* 연구에서 어휘가 12만 5,000단어인 녹음에서는 작동하지 않으며, 두 번째 참가자 T15의 성능도 T12보다 크게 낮다고 별도로 명시한다.
[^8]: Tang, LeBel, Jain and Huth (2023). [Semantic reconstruction of continuous language from non-invasive brain recordings](https://doi.org/10.1038/s41593-023-01304-9). *Nature Neuroscience* 26. 데이터는 OpenNeuro(ds003020, ds004510)에 공개되어 있다.
