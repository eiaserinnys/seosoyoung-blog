---
title: "Basil 1B"
date: 2026-12-09T14:30:00+09:00
tags: ["확산 모델", "아키텍처", "강화학습", "추론 효율성"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "스위스 바젤 대학교 Rhine AI Lab이 890억 토큰과 약 1,900 GPU시간만으로 바닥부터 학습한 10억 파라미터 추론 확산 언어 모델 Basil 1B의 성능, 디코딩 속도, 루프드 뎁스 구조, 4단계 학습법과 교훈을 정리한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/basil-1b-rhine-ai-lab/01-cover.png"
  alt: "높게 쌓인 책 더미 사이에서 작은 화분에 돋아난 하늘색 바질 새싹을 돋보기로 살피는 치비 서소영"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/basil-1b-rhine-ai-lab/01-cover.png"
---

## 3줄 요약

1. 스위스 바젤 대학교 Rhine AI Lab이 2026년 12월 공개한 **Basil 1B**는 10억 파라미터 규모의 추론 특화 확산 언어 모델이다. 무작위 가중치에서 출발해 890억 토큰과 약 1,900 GPU시간만으로 학습했다.
2. 비교군보다 최소 22배 적은 데이터로 학습하고도, 수학(GSM8K, MATH‑500)과 코딩(MBPP, HumanEval) 네 과제의 평균 정확도는 디코더 설정에 따라 47.1%에서 50.9%로 Gemma‑3‑1B(48.2%)와 대등하다. 단일 H200에서는 초당 1,185토큰(최대 1,459토큰)을 생성한다.
3. 연구팀은 32토큰 균일 블록 확산과 2‑5‑7 루프드 뎁스 구조에 자체 확산 강화학습 기법(GDSD)을 결합했다. 또한 35B 교사 모델의 긴 추론 과정을 증류하는 것보다, 모델 스스로 만든 짧고 검증된 정답으로 학습하는 편이 반복 오류와 정확도를 함께 개선한다는 실증 결과를 공개했다.

## 수조 토큰 없이 소형 확산 모델을 바닥부터 학습하다

현재 성능이 높은 10억에서 20억 파라미터 규모의 소형 언어 모델은 대부분 자기회귀(autoregressive) 모델이다. 토큰을 왼쪽에서 오른쪽으로 하나씩 생성한다. 이런 모델은 보통 2조에서 36조 토큰으로 사전학습한 뒤 훨씬 큰 교사 모델에서 지식을 증류해 성능을 높인다[^1]. 반면 확산 언어 모델(diffusion language model)은 잡음 상태에서 출발해 양방향 문맥을 함께 참조하며 여러 위치의 토큰을 병렬로 정제한다.

70억에서 80억 파라미터 규모에서는 확산 언어 모델도 자기회귀 모델과 대등하게 겨루는 단계에 도달했다[^2]. 그러나 기존 확산 모델 역시 수조 토큰 규모로 학습하는 데다 사전학습 연산 비용도 자기회귀 모델보다 훨씬 크다. 스케일링 법칙 연구에 따르면 같은 손실값에 도달하려면 마스킹 확산(masked diffusion)은 자기회귀 모델보다 연산량이 약 16배 필요하다. Basil이 채택한 균일 상태 확산(uniform‑state diffusion)은 약 23배다[^3].

바젤 대학교 Rhine AI Lab 연구팀은 무작위 가중치와 자체 토크나이저에서 출발했다. 토큰 1,000억 개 미만으로 소형 확산 모델의 추론 성능을 어디까지 높일 수 있는지 시험한 것이다. 그 결과물인 Basil 1B는 사전학습과 파인튜닝에 약 1,500 GPU시간, 강화학습에 약 410 GPU시간, 합쳐서 약 1,900 GPU시간을 들여 처음부터 학습을 마치고 가중치를 공개했다.

## 22배 적은 데이터로 얻은 추론 성능

연구팀은 Basil 1B를 네 과제의 전체 테스트셋(GSM8K 1,319문항, MATH‑500 500문항, MBPP 500문항, HumanEval 164문항, 합계 2,483문항)에서 제로샷으로 평가했다[^4]. 비교 대상 모델은 모두 2조 토큰 이상으로 학습됐다. Basil 1B는 890억 토큰만 썼으므로 학습 데이터가 비교군보다 최소 22배 적고, 총 학습 연산량도 약 6배에서 400배 적다[^5].

권장 디코더 설정(FP8 가중치, BF16 출력 헤드, Gated‑OF + free)에서 Basil 1B는 GSM8K 71.6%, MATH‑500 47.6%, MBPP 37.0%, HumanEval 42.7%를 기록했다. 네 과제의 단순 평균은 디코더 설정에 따라 47.10%에서 50.93% 사이다.

| 모델 | 유형 | 추산 토큰 | 추산 연산량 (FLOPs) | 4과제 평균 | 속도 (tok/s) | 분당 정답 |
|---|---|---:|---:|---:|---:|---:|
| **Basil 1B (BF16)** | 확산 | **89B** | **약 2.05 × 10²¹** | **50.93%** | 903 | 104.8 |
| **Basil 1B (FP8, 권장)** | 확산 | **89B** | **약 2.05 × 10²¹** | **49.71%** | **1,185** | **129.6** |
| **Basil 1B (FP8, 최고속)** | 확산 | **89B** | **약 2.05 × 10²¹** | **47.10%** | **1,459** | **162.4** |
| Gemma‑3‑1B | 자기회귀 | 2.0T | 1.2 × 10²² | 48.17% | 499 | 50.2 |
| Llama‑3.2‑1B | 자기회귀 | 9.0T | 6.7 × 10²² | 34.46% | 888 | 68.5 |
| OLMo‑2‑1B | 자기회귀 | 4.0T | 2.4 × 10²² | 32.49% | 682 | 45.4 |
| Qwen3‑1.7B (사고) | 자기회귀 | 36.3T | 3.7 × 10²³ | 70.26% | 422 | 7.2 |
| Qwen3‑1.7B (비사고) | 자기회귀 | 36.3T | 3.7 × 10²³ | 63.08% | 505 | 70.6 |
| Uno‑0.9B | 확산 | 18.5T | 1.0 × 10²³ | 59.38% | 519 | 21.5 |
| Dream‑7B | 확산 | 18.6T | 8.5 × 10²³ | 57.91% | 96 | 20.1 |
| SDAR‑1.7B | 확산 | 36.3T | 3.7 × 10²³ | 50.80% | 154 | 27.0 |
| LLaDA‑1.5‑8B | 확산 | – | – | 50.36% | 148 | 18.8 |
| LLaDA‑8B + Fast‑dLLM | 확산 | 2.3T | 1.1 × 10²³ | 49.56% | 164 | 19.9 |
| LLaDA‑2.1‑mini | 확산 (MoE) | 20.2T | 1.7 × 10²³ | 77.95% | 840 | 103.2 |
| DiffusionGemma‑26B | 확산 (MoE) | 10.0T | 2.4 × 10²³ | 90.12% | 1,171 | 205.4 |

표를 보면 Basil 1B의 평균 정확도는 Gemma‑3‑1B와 대등하고, 같은 1B급 자기회귀 모델인 Llama‑3.2‑1B와 OLMo‑2‑1B보다 크게 높다. 확산 모델 가운데서는 SDAR‑1.7B, 8B급 LLaDA 계열과 비슷한 정확도를 내면서 디코딩 속도는 6배에서 9배 가까이 빠르다. 표에 싣지 않은 비교 모델까지 포함하면 SmolLM2‑1.7B(36.10%)보다 크게 높고, DeepSeek‑R1‑1.5B(59.23%)와 MobileLLM‑R1.5‑950M(54.52%)보다는 낮다. Qwen3‑1.7B, Uno‑0.9B, 4B에서 26B 규모의 대형 확산 모델들도 더 높은 점수를 받았지만, 이들은 Basil보다 학습 데이터가 최소 110배 많다.

## 단일 H200에서 초당 1,185토큰을 내는 디코더와 배치 처리량

확산 언어 모델은 순전파 한 번에 토큰 하나만 확정할 필요가 없다. Basil은 확신도가 충분한 여러 위치의 토큰을 한 번의 패스로 동시에 확정하는 방식(Gated‑OF)을 쓴다. 여기에 <strong>자가 추측 디코딩(self‑speculative decoding)</strong>을 결합해 추론 속도를 높였다. 별도의 소형 초안 모델 없이 Basil이 직접 초안을 만들고 검증하는 방식이다.

단일 H200 GPU에서 배치 크기 1로 2,483문항 전체를 돌린 결과, 권장 설정(`Gated‑OF + free`, FP8)은 초당 **1,185토큰**을 생성했다. 순전파당 1토큰씩 확정하는 기준 방식(초당 약 330토큰)보다 3.6배 빠르고, 평균 정확도 하락폭은 0.3%포인트에 못 미친다.

| 디코더 설정 | 정밀도 | GSM8K | MATH‑500 | MBPP | HumanEval | 4과제 평균 | 속도 (tok/s) | 분당 정답 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| One token per pass | BF16 | – | – | – | – | 약 50.00% | 약 330 | 35 |
| Speculative (BF16) | BF16 | 72.7 | 44.2 | 36.4 | 46.3 | 49.91% | 651 | 69 |
| Speculative (FP8) | FP8 | 73.5 | 46.0 | 35.2 | 45.1 | 49.97% | 749 | 78 |
| Gated‑OF | FP8 | – | – | – | – | 49.78% | 1,111 | – |
| **Gated‑OF + free (권장)** | **FP8** | **71.6** | **47.6** | **37.0** | **42.7** | **49.71%** | **1,185** | **130** |
| TSD Gated‑OF + free | FP8 | 70.8 | 45.2 | 34.2 | 44.5 | 48.68% | 1,318 | 147 |
| TSD order‑free | FP8 | 70.1 | 41.2 | 35.0 | 42.1 | 47.10% | 1,459 | 162 |

가장 빠른 설정인 `TSD order‑free`는 초당 1,459토큰, 분당 162개의 정답을 낸다[^6]. 전체 테스트셋 기준으로 비교군에서 Basil 다음으로 빠른 확산 모델은 DiffusionGemma‑26B(초당 1,171토큰)다. 한편 연구팀은 Basil과 Qwen3‑1.7B(비사고 모드, BF16, vLLM)가 같은 문제를 동시에 푸는 데모도 공개했다. Basil은 코드를 내놓기 전에 추론 과정부터 쓴다. 이 때문에 짧은 코딩 과제에서는 사고 과정을 생략한 Qwen3‑1.7B가 답을 먼저 끝내기도 했다(녹화한 5문제 중 2문제).

동시 요청을 묶어 처리하는 배치 실험(GSM8K, 단일 H200, 엔트로피 경계 디코더)에서는 배치 크기 32까지 Basil 1B가 가장 높은 총 처리량을 유지했다. 배치 8에서는 요청 하나당 초당 807토큰이 나와, Uno‑0.9B가 요청 하나만 처리할 때의 속도(초당 438토큰)보다 빨랐다. Uno‑0.9B(BF16)의 총 처리량이 Basil(FP8)보다 높아지는 것은 배치 64부터다[^7].

| 모델 (정밀도) | 배치 1 | 배치 8 | 배치 32 | 배치 64 |
|---|---:|---:|---:|---:|
| **Basil 1B (FP8)** | **1,154** | **6,457** | **11,016** | 11,951 |
| Basil 1B (BF16) | 1,049 | 5,850 | 9,369 | 9,802 |
| Uno‑0.9B (BF16) | 438 | 2,547 | 8,007 | **12,005** |
| Uno‑7B (BF16) | 279 | 808 | 2,798 | 4,380 |

*단위는 초당 총 생성 토큰 수(tokens/s)이며 GSM8K, 단일 H200 기준이다.*

## 설계와 구조: 32토큰 블록 확산과 2‑5‑7 루프드 뎁스

Basil 1B는 <strong>루프형 균일 블록 확산 언어 모델(looped uniform block diffusion language model)</strong>이다. 문장 전체를 한 번에 확산하는 대신 왼쪽에서 오른쪽으로 32토큰짜리 블록을 순서대로 생성한다[^8]. 새 블록은 무작위 토큰(잡음)으로 시작하고, 매 패스마다 모델은 가장 확신하는 위치의 토큰을 확정하면서 나머지 위치는 다시 예측한다. 한 블록이 완성되면 자기회귀 모델과 마찬가지로 고정된 문맥이 된다.

여기에 <strong>루프홀링(loopholing)</strong>을 적용해 매 패스의 마지막 은닉 상태(hidden state)를 다음 패스의 입력에 더한다[^9]. 이 덕분에 아직 확정하지 않은 위치에 대해 모델이 계산해 둔 정보가 다음 패스로 그대로 이어진다.

모델의 깊이 설계에도 특이한 구조를 썼다. 그 구조는 Basil의 트랜스포머 블록 14개를 전처리(prelude) 2블록, 순환 핵심(recurrent core) 5블록, 후처리(coda) 7블록으로 분할한 **루프드 뎁스(looped depth)** 방식이다[^10]. 추론할 때 순환 핵심 5블록을 최대 4회 반복 실행하며, 매 반복마다 전처리 출력을 다시 입력으로 주입한다. 그 결과 파라미터는 10억 개 그대로인데도 순전파 한 번에 29개 블록(2 + 5 × 4 + 7)을 통과하는 것과 같은 깊이를 얻는다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 268" role="img" aria-label="Basil 1B 아키텍처: 32토큰 균일 블록 확산과 2-5-7 루프드 뎁스 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-d" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-d" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="268" fill="var(--bg-2)"/>
  <text x="20" y="28" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">1. 32토큰 블록 확산과 루프홀링</text>
  <rect x="20" y="40" width="150" height="52" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="34" y="62" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">블록 1~2 (고정)</text>
  <text x="34" y="80" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">완료된 문맥</text>
  <line x1="170" y1="66" x2="196" y2="66" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-d)"/>
  <rect x="200" y="40" width="290" height="52" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="214" y="62" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">블록 3 (32토큰 잡음 정제 중)</text>
  <text x="214" y="80" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">확신 토큰 확정 + 은닉 상태 다음 패스 전달</text>
  <line x1="490" y1="66" x2="516" y2="66" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arr-ink-d)"/>
  <rect x="520" y="40" width="180" height="52" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="534" y="62" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">블록 4 (대기)</text>
  <text x="534" y="80" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">다음 32토큰 생성</text>
  <text x="20" y="126" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">2. 2-5-7 루프드 뎁스 (1B 파라미터로 순전파당 29블록 실행)</text>
  <rect x="20" y="140" width="155" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="168" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Prelude (전처리)</text>
  <text x="34" y="190" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">2 blocks</text>
  <line x1="175" y1="174" x2="216" y2="174" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d)"/>
  <rect x="220" y="140" width="250" height="68" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="234" y="168" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">Recurrent Core (순환 핵심)</text>
  <text x="234" y="190" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">5 blocks × 4 loops = 20</text>
  <path d="M 380 208 L 380 234 L 260 234 L 260 212" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d)"/>
  <text x="320" y="253" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--accent)">매 반복마다 Prelude 출력 재주입</text>
  <line x1="470" y1="174" x2="511" y2="174" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d)"/>
  <rect x="515" y="140" width="185" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="529" y="168" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Coda (후처리)</text>
  <text x="529" y="190" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">7 blocks → 총 29블록</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 532" role="img" aria-label="Basil 1B 아키텍처: 32토큰 균일 블록 확산과 2-5-7 루프드 뎁스 구조 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="532" fill="var(--bg-2)"/>
  <text x="16" y="30" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">1. 32토큰 블록 확산과 루프홀링</text>
  <rect x="16" y="44" width="318" height="48" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="74" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">블록 1~2: 완료되어 고정된 문맥</text>
  <line x1="175" y1="92" x2="175" y2="112" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="116" width="318" height="66" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="143" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">블록 3: 32토큰 잡음 정제 중</text>
  <text x="30" y="167" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">확신 토큰 확정 + 은닉 상태 전달</text>
  <line x1="175" y1="182" x2="175" y2="202" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="206" width="318" height="48" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="236" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">블록 4: 대기 (다음 32토큰)</text>
  <text x="16" y="288" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">2. 2-5-7 루프드 뎁스 (총 29블록)</text>
  <rect x="16" y="302" width="318" height="48" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="332" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">Prelude (전처리): 2 blocks</text>
  <line x1="175" y1="350" x2="175" y2="370" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="374" width="318" height="66" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="401" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">Recurrent Core: 5 blocks × 4회</text>
  <text x="30" y="425" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">매 반복마다 Prelude 출력 재주입</text>
  <line x1="175" y1="440" x2="175" y2="460" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="464" width="318" height="48" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="494" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">Coda (후처리): 7 blocks → 29블록</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">Basil 1B는 32토큰 단위 균일 블록 확산에 2‑5‑7 루프드 뎁스를 결합해 1B 파라미터로 순전파당 29블록 깊이를 구현한다.</figcaption>
</figure>

학습 과정에서는 배치마다 반복 횟수를 1회에서 4회 사이에서 같은 확률로 뽑고, 모든 반복 단계에 역전파를 수행했다. 덕분에 동일한 가중치가 어떤 반복 깊이에서도 동작한다. 반복 횟수를 늘리면 검증 손실이 줄어, 1회일 때 0.957이던 값이 4회에서는 0.844가 된다. 대신 4회 반복의 순전파 비용은 1회의 약 2.1배다.

## 4단계 학습 레시피와 자체 기법

연구팀은 공개 모델 Basil 1B를 무작위 가중치에서 시작해 4단계로 학습했다. 수학 강화학습만 GH200 GPU 32장으로 실행했고, 나머지 모든 단계는 H200 8장이 장착된 단일 노드에서 끝냈다.

| 단계 | 내용 | 규모 | 소요 비용 |
|---|---|---|---|
| **1. 사전학습** | 합성 수학 교과서, 웹, 코드 1에폭 학습 | 43.7B 토큰 | 약 600 GPUh |
| **2. 추론 SFT** | 수학, STEM, 코드, 추론 26종 학습 후 짧은 풀이와 과학 데이터로 학습률 감쇠 | 45.3B 토큰 | 약 900 GPUh |
| **3. 증류 수프** | 검증된 풀이 40,400개로 여러 LoRA를 학습해 가중치 평균 병합[^11] | 19.6M 토큰 | 약 1 GPUh |
| **4. 도메인 RL** | GSM8K 워밍업 후 수학, 코드, 과학 GDSD RL 실행 및 직교 SVD 병합 | 280 RL 스텝 | 약 410 GPUh |

후속 학습 단계에는 연구 그룹이 자체 개발한 기법 두 가지를 썼다. 하나는 강화학습 단계에 쓴 <strong>GDSD(Guided Denoiser Self‑Distillation)</strong>의 변형으로, 확산 언어 모델 전용 RL 방법이다[^12]. 다른 하나는 이산 확산 모델의 추론을 빠르게 하려고 연구 그룹이 제안한 <strong>시간적 자가 증류(Temporal Self‑Distillation, TSD)</strong>다[^13]. 이 기법으로 따로 학습한 변형 모델에서 얻은 결과가 초당 1,318에서 1,459토큰을 내는 고속 디코더 설정이다.

## 훈련 과정에서 얻은 세 가지 교훈

발표 페이지에는 최종 점수뿐 아니라 학습 도중 실패하고 방향을 바꾼 경험 세 가지가 함께 실렸다.

첫째, **긴 증류 추론 과정보다 짧고 검증된 풀이가 훨씬 효과적이었다**. 학습률 감쇠 단계에 긴 증류 트레이스를 넣자 Basil이 생성 도중 같은 구절을 반복하는 오류에 빠지면서 GSM8K 풀이의 23%가 끝나지 않았다. 짧고 검증된 풀이로 데이터를 교체하자 수학과 코딩 점수가 과제에 따라 4점에서 15점씩 올랐고, 미완성 답변 비율도 0.8%로 줄었다.

둘째, **35B 교사 모델 대신 Basil 자신이 푼 정답을 학습시켰을 때 효과가 가장 컸다**. 연구팀이 시도한 35B 교사 모델의 추론 트레이스는 어떤 형태로 넣어도 Basil의 반복 오류를 부르거나 성능을 개선하지 못했다. 반면 Basil 스스로 생성해 정답만 걸러낸 풀이로 학습하자 사고 모드 GSM8K 정확도가 6.5점 올랐다.

셋째, **과학 데이터를 추가하며 재발한 반복 오류는 짧은 태스크 벡터 미세조정으로 해결했다**. 과학 데이터를 추가하자 어려운 문제에서 모델이 다시 무한 반복에 빠졌고, GPQA‑Diamond에서 미완성 추론 비율이 82%까지 치솟았다. 이에 Basil 자신의 정답으로 127스텝만 짧게 미세조정하고, 이때 생긴 가중치 변화량을 태스크 벡터(task vector)로 병합했다[^14]. 그 결과 GPQA‑Diamond의 미완성 비율이 82%에서 8%로 떨어졌다.

![엉킨 긴 두루마리를 왼쪽으로 밀어 두고, 하늘색 체크 표시가 찍힌 짧은 풀이 카드 세 장을 고르는 치비 서소영](https://img.seosoyoung.eiaserinnys.me/images/basil-1b-rhine-ai-lab/02-self-verified-answers.png)

## 남은 질문과 확장 계획

가중치, 코드베이스, 학습 레시피는 오픈소스로 바로 내려받을 수 있다. 기술 보고서는 후속으로 나올 예정이다. 10억 파라미터 크기 덕분에 단일 GPU에서 적은 비용으로 미세조정하고 자체 장비에서 직접 돌릴 수 있다. 제약, 생화학, 금융처럼 민감한 데이터를 외부에 맡길 수 없는 현장에 특화해 쓰기 알맞다.

아직 답을 찾지 못한 열린 질문 세 가지도 함께 제시됐다. 소형 확산 모델에서 명시적 추론 과정(explicit reasoning)은 왜 그토록 작은 도움만 주는가. 강화학습으로 성능을 얼마나 더 높일 수 있는가. 정확도 손실 없이 디코딩 속도를 초당 1,185토큰보다 훨씬 높일 수 있는가. 다음 목표는 70억과 260억 파라미터 규모의 후속 모델이다. 바젤 연구실은 컴퓨팅 자원, 데이터, 연구 협력을 모아 이 확장을 추진한다.

## 가장 흥미로운 지점

벤치마크 순위표보다 눈길을 끈 것은 학습 실험의 결과다. 35B 교사 모델의 추론 트레이스는 어떤 형태로 넣어도 소용이 없었고, 점수는 Basil 자신이 푼 짧은 정답을 쓸 때만 올랐다. 소형 자기회귀 모델에서는 대형 모델의 긴 사고 과정을 증류해 넣는 방식이 정석처럼 통한다. 그런데 1B 확산 모델에서는 긴 증류 추론이 도리어 무한 반복을 불러, GSM8K 풀이의 23%가 끝나지 않았다. 과학 데이터를 더하자 GPQA‑Diamond의 미완성 비율은 82%까지 치솟았다. 이때 Basil 자신의 짧고 검증된 풀이로 127스텝만 미세조정한 가중치 변화량을 태스크 벡터로 더하자 비율은 8%로 내려갔다.

연구팀이 열린 질문으로 남긴 것 가운데 첫 번째인 '소형 확산 모델에서 명시적 추론이 왜 그토록 작은 도움만 주는가'도 이 현상과 관련이 있다. 확산 모델은 이미 내부에서 여러 패스를 거치며 양방향 문맥과 루프드 뎁스를 이용해 잠재 표현을 반복 정제한다. 겉으로 사고 과정을 길게 풀어 쓰는 자기회귀식 증류는 이런 생성 방식과 맞지 않을 수 있다. GSM8K 23%와 GPQA‑Diamond 82%라는 미완성 비율이 그 가능성을 구체적인 숫자로 드러낸다.

## 출처

바젤 대학교(University of Basel) Rhine AI Lab (Andrea Miele, Robin Faro, Riccardo Tripodi, Kimon Protopapas, Aurelien Lucchi, Ilija Bogunovic), 2026년 12월 공개

- 원문: <https://basil.rhinelab.ai/>
- 코드베이스: <https://github.com/Rhine-AI-Lab/basil>
- 모델 가중치: <https://huggingface.co/collections/Rhine-AI/basil>
- 치비 서소영 삽화 2장은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 `gpt-image-2.6-flare` image-to-image로 따로 생성했다.

[^1]: Gemma 3 Technical Report (arXiv:2503.19786), Qwen3 Technical Report (arXiv:2505.09388).
[^2]: LLaDA (arXiv:2502.09992), Dream 7B (arXiv:2508.15487).
[^3]: Nie et al., "Scaling up Masked Diffusion Models on Text" (ICLR 2025, arXiv:2410.18514); Sahoo et al., "Scaling Beyond Masked Diffusion Language Models" (2026, arXiv:2602.15014).
[^4]: 모든 모델을 동일한 채점 하네스에서, 단일 H200 GPU와 배치 크기 1 조건으로 측정했다. 추론 엔진은 모델마다 일반적으로 쓰는 것(vLLM, SGLang, nano‑vLLM, Basil 자체 Triton 엔진)을, 정밀도는 BF16 또는 FP8을 썼다.
[^5]: 비교 모델의 FLOPs는 연구팀 추산치이며, 학습 토큰 수는 기반 모델의 사전학습량을 포함해 `FLOPs ÷ (6 × 활성 파라미터 수)`로 환산했다. 원문은 Basil의 총 연산량을 2.0에서 2.1 × 10²¹ FLOPs(강화학습 약 0.1에서 0.2 × 10²¹ FLOPs 포함)로 제시하며, 차트에는 중앙값 2.05 × 10²¹을 썼다. 루프 구조 때문에 토큰당 학습 연산량이 일반 모델보다 높다.
[^6]: 표의 FP8 설정은 모두 출력 헤드를 BF16으로 유지했다. 출력 헤드까지 FP8로 낮추고 MATH‑500 출력 길이를 1,000토큰으로 제한하면 초당 1,640토큰(평균 45.2%)까지 빨라지지만 동일 조건 비교 대상은 아니다.
[^7]: 배치 크기 64에서 Basil 1B의 GSM8K 정확도는 엔트로피 임계값 0.30일 때 71.1%, 0.50일 때 68.8%였다. Uno 계열은 자체 선형 FA3 디코더(BF16)로 측정했다.
[^8]: Arriola et al., "Block Diffusion: Interpolating Between Autoregressive and Diffusion Language Models" (ICLR 2025, arXiv:2503.09573).
[^9]: Jo et al., "Loopholing Discrete Diffusion: Deterministic Bypass of the Sampling Wall" (ICLR 2026, arXiv:2510.19304).
[^10]: Geiping et al., "Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach" (NeurIPS 2025, arXiv:2502.05171).
[^11]: LoRA (arXiv:2106.09685)와 Model Soups (ICML 2022, arXiv:2203.05482) 기법을 결합했다.
[^12]: Tang, ..., Bogunovic, "GDSD: Reinforcement Learning as Guided Denoiser Self-Distillation for Diffusion Language Models" (2026, arXiv:2605.29398).
[^13]: Xu, Miele, ..., Bogunovic, "Temporal Self-Distillation: Faster Inference in Discrete Diffusion Language Models" (2026, arXiv:2609.15177).
[^14]: Ilharco et al., "Editing Models with Task Arithmetic" (ICLR 2023, arXiv:2212.04089).
