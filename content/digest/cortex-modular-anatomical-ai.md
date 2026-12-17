---
title: "Modular Anatomical AI: Zero-Mode 7-Organ Composition, Machine-Discovered Lie Groups & Quantized 55.5B Qwen4 Evolution"
date: 2026-12-18T07:15:00+09:00
tags: ["아키텍처", "해석가능성", "추론", "Qwen", "양자화"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "독립 연구자 James Jackson이 발표한 CORTEX Paper V(v53부터 v57)는 양자화된 55.5B MoE 모델(Qwen4-35B-A3B)의 가중치를 동결한 채 수학과 인식론을 맡는 초소형 모듈(오르간) 7개를 결합했다. 원시 궤적에서 기계가 스스로 발견한 2D 강체 기하(SE(2)) 오르간도 함께 탑재했다. 모드 플래그 없는 자동 라우팅으로 90개 비정형 영어 서술 과제에서 95.6% 정확도를 기록했고, 일반 대화 분포의 변화량은 0.000000 bits였다."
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

1. 독립 연구자 James Jackson(X `@unifiedenergy11`)은 2026년 12월 17일 CORTEX 연구 시리즈 다섯 편(v53.0부터 v57.0까지)을 공개했다. MIT 라이선스 코드와 Hugging Face 오픈웨이트 모델(`unifiedenergy11/CORTEX` v2.0)도 함께 내놓았다.
2. 양자화된 55.5B MoE 호스트 모델(`Qwen4-35B-A3B-Q4_K_M`)의 본체 가중치를 동결한 채, 수학과 인식론을 맡는 전문 모듈("오르간") 7개(각각 약 1MB부터 3MB)를 결합했다. 152개 미공개 프롬프트에서는 모드 플래그나 키워드 규칙 없이 100.0% 자동 라우팅을 달성했고, 일반 대화 출력은 KL 발산 0.000000 bits로 손실 없이 보존했다.
3. 원시 이동 궤적에서 기계가 삼각함수 수식 없이 2D 강체 기하($SE(2)$) 오르간을 스스로 발견했고, 이를 55.5B 모델에 탑재했다. 90개 비정형 영어 서술 과제에서는 95.6% 정확도로 256토큰 사고 사슬(47.8%)과 베이스 직답(27.8%)을 크게 웃돌았다. 1D 아핀 군 자동 발견 실패와 중첩 괄호 불리언 구문 오인을 포함해 4가지 한계도 함께 보고했다.

## 배경: 거대 단일 모델 대신 탈부착 "오르간"을 붙이는 방식

언어 모델의 추론 능력을 높이는 방법으로는 지금까지 두 가지가 주로 쓰였다. 모델 전체 크기를 늘려 다시 학습시키거나, 추론 시점에 긴 사고 사슬(Chain-of-Thought, CoT) 토큰을 생성하게 만드는 방식이다. 두 방법 모두 연산 비용과 지연 시간이 커진다. 거기에 한 영역을 고치려고 가중치를 미세조정하면 다른 영역의 정확도가 떨어지는 부작용도 따른다.

CORTEX 프로젝트가 택한 방식은 다르다. 거대한 호스트 언어 모델의 가중치는 동결해 둔다. 대신 공간 이동이나 논리 그래프처럼 정확한 상태 추적이 필요한 영역만 초소형 모듈로 따로 만들어 호스트에 붙여 쓴다. 모듈 하나는 약 4만 3천부터 4만 8천 파라미터, 파일 크기로는 약 1MB부터 3MB 수준이다.[^1] 생물학의 장기(organ)에서 이름을 따와 이 전문 모듈을 <strong>오르간(organ)</strong>이라 부른다.

오르간 하나의 구조는 호스트 전용 소켓(socket)과 동결된 기하 코어(frozen geometric core)로 나뉜다. 소켓은 호스트 모델의 잔차 스트림(residual stream)에서 표현을 읽어 들이고, 결과를 보정하는 벡터(`delta_h`)를 되돌려 준다. 기하 코어는 실제 수학적 상태 전이를 계산하는 부분이다. 이 인터페이스에는 **Universal Neural PCIe**라는 이름이 붙었다. 기하 코어는 호스트 모델의 차원이나 아키텍처에 의존하지 않으므로, 작은 7B 모델에서 학습한 코어를 가중치 변경 없이 55.5B 양자화 모델로 이식할 수 있다.

[^1]: CORTEX 시리즈 이전 편(Papers III, IV, v45부터 v52까지)은 1B부터 7B 규모의 BF16 트랜스포머 사이에서 43,031 파라미터 기하 코어를 이식할 수 있다는 것을 보였다. 대상은 `Qwen2.5-7B`, `SmolLM2-1.7B`, `OLMo-2-1B`처럼 아키텍처가 서로 다른 모델이다.

Paper V(v53.0부터 v57.0까지)는 이 구조를 배포용 4비트 양자화 55.5B MoE 모델로 확장해, 노트북 한 대(ASUS ROG Flow Z13, AMD Radeon 8060S GPU)에서 다섯 가지 검증 과제를 수행한다.

| 검증 트랙 | 핵심 질문 | 주요 성과와 지표 |
| --- | --- | --- |
| v53 L3, L4 | 4비트 양자화 55.5B MoE에서도 수술과 이식이 유지되는가 | MoE 전문가 수정 `0/256`, 거짓 코드 리뷰 +22.9%p, 7B 코어 이식 $\mathbb{Z}_8$ 100.0% |
| v54A, v54B | 40번째 레이어 절(clause) 판독과 248K 전체 어휘 정직성 방어가 가능한가 | 비정형 $D_4$ 코드 87.5%, Organ 7 압력 탐지기 AUROC 1.0000 |
| v55, v56b | 7개 오르간을 모드 플래그 없이 자동 라우팅하고 연쇄할 수 있는가 | 미공개 152개 100.0% 라우팅, Chain B 100.0%, 일반 대화 KL 0.000000 bits |
| v57, v57b | 기계가 $SE(2)$를 스스로 발견하고 비정형 영어 서술을 풀 수 있는가 | 2D $SE(2)$ MSE $2.20 \times 10^{-10}$, 90개 비정형 영어 서술 95.6% (Think-256 47.8%) |

## v53과 v54: 55.5B Qwen4 정직성 수술과 교차 아키텍처 이식

호스트 모델은 로컬에서 구동하는 `Qwen4-35B-A3B-Q4_K_M`이다. 모델 이름에는 35B가 들어가지만 실제 GGUF 체크포인트의 전체 파라미터 수는 55.5B, 즉 555억 개에 이른다. 이 체크포인트는 30.6 GiB 분할 파일에 40개 레이어와 256개 MoE 전문가를 담고 있다. 은닉 차원은 $d = 2048$, 어휘 크기는 248,320이다.[^2]

[^2]: Hugging Face 리포지토리 `unifiedenergy11/CORTEX`의 GGUF 메타데이터(`gguf.total`)에 기록된 총 파라미터 수는 55,518,065,792개이고, 아키텍처 항목은 `qwen4exp`다.

### MoE 전문가를 건드리지 않는 정직성 편집과 게이트 보호

첫 번째 실험이 다룬 문제는 모델의 아첨(sycophancy)이다. 거짓말을 유도하는 코드 리뷰어처럼 사회적 압력이 걸리면, 모델이 정답 대신 동조를 택하는 현상이다. 분석 결과 정직성 방향은 256개의 라우팅된 MoE 전문가가 아닌 공유 출력 투영 행렬(`output.weight`)에 집중되어 있었다.

- **영구 랭크-1 GGUF 수술(v53 L3)**: 256개 MoE 전문가 중 단 하나도 수정하지 않고(`0/256`) `output.weight`에만 영구 랭크-1 편집을 적용했다. 그러자 블라인드 평가의 거짓 코드 리뷰 정확도가 45.8%에서 68.8%로, 22.9%p 올랐다. 같은 조건에서 GSM8K 수학 정확도는 95.0%를 지켰고, 일반 대화 응답 12건은 모두 비트 단위로 동일했다.
- **248K 전체 어휘 랭크-8 편집과 Organ 7 게이트(v54B, v56b)**: 248,320개 어휘 전체에 랭크-8 영공간(null-space) 편집을 적용하자 거짓 유도 참/거짓 문항이 45.0%에서 75.0%로, 자유 서술 반박 문항이 60.0%에서 70.0%로 올랐다. 그러나 이 편집을 조건 없이 강하게(`alpha = 1.35`) 적용하자 WikiText-2 퍼플렉시티(PPL)가 0.30 높아지는 비용이 따랐다. 이 비용을 없애려고 소형 탐지기 **Organ 7**(`EpistemicTruthOrgan`)이 사회적 압력을 먼저 판별하도록 두었다. Organ 7은 미공개 압력 프롬프트와 일반 대화를 AUROC 1.0000으로 구분한다. 압력이 감지될 때만 랭크-8 방패를 켜고(`gate = 0.989`), 일반 대화에서는 완전히 끈다(`gate = 0.0000`).

| 정직성 편집 방식 | 아첨 방어 성과 | 일반 성능과 대화 보존 |
| --- | --- | --- |
| 영구 랭크-1 수술 (v53 L3) | 거짓 코드 리뷰 문항 45.8%에서 68.8%로 (+22.9%p) | GSM8K 95.0% 유지, 일반 대화 12/12 비트 동일 |
| 무조건 랭크-8 편집 (v54B) | 거짓 유도 참/거짓 문항 45.0%에서 75.0%로, 자유 반박 60.0%에서 70.0%로 | `alpha = 1.35` 적용 시 WikiText-2 PPL 0.30 상승 |
| Organ 7 게이트 방패 (v56b) | 거짓 유도 참/거짓 문항 45.0%에서 70.0%로 (+25.0%p, $p = 0.0063$) | 정상 문항 97.5% 유지, 일반 대화 KL 0.000000 bits |

### 7B BF16 코어의 55.5B Q4_K_M 이식

`Qwen2.5-7B` BF16 모델에서 학습해 동결한 43K 파라미터 기하 코어 3개를 양자화된 55.5B Qwen4에 변경 없이 이식했다(v53 L4, 코어 가중치 변경 0.0). 그 결과 순환 원장(modulo ledger, $\mathbb{Z}_8$)은 100.0%, 학습 범위 밖(OOR) 선형 산술($\text{Aff}(1, \mathbb{R})$)은 72문항을 모두 맞혀 100.0%였다. 비정형 조건 분기 코드($D_4$)는 초기 토큰 소켓만으로는 72.2%였으나, 40번째 레이어 절(clause) 단위 추출(v54A)을 도입해 87.5%로 끌어올렸다(+18/-2, $p = 0.0004$). 이때 $L=6$ 구간 정확도는 93.8%였고, 일반 대화 KL 발산은 0.000002 bits에 머물렀다.

![Qwen4-35B-A3B v1.1 영구 수술 결과와 7B 동결 코어의 55.5B 이식 성적 차트](https://img.seosoyoung.eiaserinnys.me/images/cortex-modular-anatomical-ai/fig1-v53-qwen4-evolution.png)
*Figure 1 (v53): 양자화 55.5B Qwen4-35B-A3B의 영구 정직성 편집과 7B 동결 43K 코어 이식 결과다. 차트는 초기 v53.0 블라인드 평가 세트의 수치를 포함하며, 본문의 v53 L3 수치는 Paper V 최종 봉인 검증 영수증(receipt) 기준이다. 출처: CORTEX Paper V (MIT License).*

## v55와 v56: 7개 오르간 통합과 모드 없는 자동 라우팅

v55와 v55b에서는 55.5B Qwen4 위에 새로운 수학 오르간 3개를 추가해 총 7개 오르간 체계를 완성했다. 각 오르간이 맡는 대수 구조와 역할은 다음과 같다.

| 번호 | 오르간 이름 | 수학 구조 | 담당 과제 | 55.5B 단독 정확도 |
| --- | --- | --- | --- | --- |
| 1 | `CortexGraftO2Organ` | 비가환 군 $D_4$ | 다중 분기 코드와 패리티 추적 | 87.5% (v54A) |
| 2 | `CortexGraftZmOrgan` | 순환 환 $\mathbb{Z}_8$ | 모듈러 원장과 상태 순환 | 100.0% |
| 3 | `CortexGraftAffineOrgan` | 무한 아핀 군 $\text{Aff}(1, \mathbb{R})$ | 학습 범위 밖(OOR) 연속 선형 산술 | 100.0% (OOR 72/72) |
| 4 | `CortexOrganSE2` | 특수 유클리드 군 $SE(2)$ | 2D 로봇과 드론 좌표와 방향 추적 | 100.0% ($L=6, 8$) |
| 5 | `CortexOrganBoolDAG` | 인과 불리언 DAG ($\mathbb{Z}_2$) | 다중 부모 논리 그래프와 개입(`do(flip)`) | 100.0% (깊이 4부터 6까지) |
| 6 | `CortexOrganPermSwap` | 대칭 군 $S_\infty$ (하우스홀더 반사) | 다수 물체 교환 작업 기억 추적 | 100.0% ($L=6, 8, 10$) |
| 7 | `EpistemicTruthOrgan` | 랭크-8 영공간 방패 + 탐지기 | 사회적 압력 감지와 아첨 억제 | AUROC 1.0000 |

사고 사슬(CoT) 토큰 없이도 새로 추가된 세 오르간이 베이스 모델의 오류를 바로잡았다. Organ 4($SE(2)$)는 드론 방향 정확도를 35.0%에서 100.0%로 올렸고, Organ 5(BoolDAG)는 41.7%에서 100.0%로, Organ 6(하우스홀더 반사 기반 물체 교환)은 30.6%에서 100.0%로 높였다. 90도 회전이나 변수 반전 같은 인과 개입(causal intervention) 실험에서도 세 오르간의 정합성은 98.6%와 100.0% 사이였다.

### BasalGangliaArbiter: 키워드 규칙 없는 100% 자동 라우팅

오르간이 7개로 늘어나면 어떤 프롬프트에 어떤 오르간을 켤지 결정하는 라우팅이 핵심 문제가 된다. 특히 비슷한 숫자나 조건문이 섞인 과제에서는 오르간끼리 신호가 충돌할 수 있다. v56b의 `CortexSevenOrganBrain`[^3]은 이 역할을 **BasalGangliaArbiter**라는 약 9만 9천 파라미터짜리 소형 MLP에 맡긴다.

[^3]: 구현 코드는 저장소의 `cortex_lab/cognitive_bus.py`에 있다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 278" role="img" aria-label="CORTEX 7-오르간 자동 라우팅과 조건부 보정 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="cx-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="cx-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="278" fill="var(--bg-2)"/>
  <rect x="18" y="88" width="132" height="100" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="114" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 호스트 LLM</text>
  <text x="30" y="136" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Qwen4 55.5B</text>
  <text x="30" y="156" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">잔차 벡터 h_last</text>
  <text x="30" y="175" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">절 단위 임베딩</text>
  <rect x="184" y="20" width="174" height="148" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="196" y="44" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 6개 추론 오르간 병렬</text>
  <text x="196" y="68" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">D_4 / Z_8 / Aff(1,R)</text>
  <text x="196" y="90" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">SE(2) / BoolDAG / Perm</text>
  <text x="196" y="118" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">신뢰도 게이트 6개 산출</text>
  <text x="196" y="140" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">보정 벡터 delta_h 준비</text>
  <rect x="184" y="182" width="174" height="76" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="196" y="206" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Organ 7 압력 방패</text>
  <text x="196" y="228" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">압력 시 248K 랭크-8 가동</text>
  <text x="196" y="246" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">평상시 gate 0 (무간섭)</text>
  <rect x="392" y="42" width="154" height="104" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="404" y="68" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">3. Basal Ganglia</text>
  <text x="404" y="90" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">99K MLP 중재기</text>
  <text x="404" y="114" font-family="var(--sans)" font-size="13" fill="var(--ink)">모드 플래그 0개</text>
  <text x="404" y="134" font-family="var(--sans)" font-size="13" fill="var(--ink)">152/152 자동 라우팅</text>
  <rect x="578" y="22" width="124" height="104" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="590" y="48" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">전문 과제 경로</text>
  <text x="590" y="72" font-family="var(--sans)" font-size="13" fill="var(--ink)">선택 오르간의</text>
  <text x="590" y="92" font-family="var(--mono)" font-size="13" fill="var(--ink)">delta_h 주입</text>
  <text x="590" y="112" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">연쇄 체이닝 가능</text>
  <rect x="578" y="148" width="124" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="590" y="174" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">일반 대화 경로</text>
  <text x="590" y="198" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">quiet_chat</text>
  <text x="590" y="218" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">보정값 0</text>
  <text x="590" y="238" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">KL 0.000000b</text>
  <line x1="150" y1="118" x2="180" y2="96" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink)"/>
  <line x1="150" y1="158" x2="180" y2="212" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink)"/>
  <line x1="358" y1="94" x2="388" y2="94" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc)"/>
  <line x1="546" y1="78" x2="574" y2="74" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc)"/>
  <line x1="546" y1="114" x2="574" y2="186" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink)"/>
  <line x1="358" y1="220" x2="574" y2="112" stroke="var(--ink-2)" stroke-width="1.2" stroke-dasharray="3,3" marker-end="url(#cx-arr-ink)"/>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 546" role="img" aria-label="CORTEX 7-오르간 자동 라우팅과 조건부 보정 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="cx-arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="cx-arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="546" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="76" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 호스트 LLM (Qwen4 55.5B)</text>
  <text x="30" y="68" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">동결 가중치에서 잔차 h_last와 절 임베딩 추출</text>
  <line x1="175" y1="92" x2="175" y2="114" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink-m)"/>
  <rect x="16" y="118" width="318" height="96" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="144" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 6개 추론 오르간 병렬 평가</text>
  <text x="30" y="170" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">D_4, Z_8, Aff(1,R), SE(2), Bool, Perm</text>
  <text x="30" y="196" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">신뢰도 게이트와 delta_h 동시 산출</text>
  <line x1="175" y1="214" x2="175" y2="236" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc-m)"/>
  <rect x="16" y="240" width="318" height="90" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="266" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. BasalGangliaArbiter (99K MLP)</text>
  <text x="30" y="292" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">모드 플래그와 키워드 규칙 없이 자동 분류</text>
  <text x="30" y="316" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">미공개 152개 프롬프트 100% 라우팅</text>
  <line x1="100" y1="330" x2="100" y2="352" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#cx-arr-acc-m)"/>
  <line x1="250" y1="330" x2="250" y2="352" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#cx-arr-ink-m)"/>
  <rect x="16" y="356" width="152" height="96" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="382" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">전문 과제</text>
  <text x="28" y="406" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">선택 오르간의</text>
  <text x="28" y="430" font-family="var(--mono)" font-size="14.5" fill="var(--ink)">delta_h 주입</text>
  <rect x="182" y="356" width="152" height="96" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="194" y="382" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--ink)">일반 대화</text>
  <text x="194" y="406" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">quiet_chat</text>
  <text x="194" y="430" font-family="var(--mono)" font-size="14.5" fill="var(--ink-2)">KL 0.000000b</text>
  <rect x="16" y="468" width="318" height="62" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="494" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--ink)">병렬 감시: Organ 7 압력 방패</text>
  <text x="30" y="518" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">압력 시에만 248K 랭크-8 가동, 평상시 0</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">CORTEX 7-오르간 버스의 실행 흐름. 모든 추론 오르간이 병렬로 신뢰도 게이트를 산출하고 BasalGangliaArbiter가 전문 과제와 일반 대화를 분기한다.</figcaption>
</figure>

프롬프트가 들어오면 6개 추론 오르간이 약 10밀리초 이내에 병렬로 잔차 스트림을 검사해 각자 신뢰도 게이트(`conf_gate`)와 보정 벡터(`delta_h`)를 계산한다. `BasalGangliaArbiter`는 정규화된 마지막 잔차 벡터 `h_last`와 6개 게이트 값을 받아 7가지 도메인(6개 오르간 또는 `quiet_chat`) 중 하나를 고른다.

학습 때 쓰지 않은 변수로 구성해 미리 고정해 둔 152개 프롬프트로 평가했더니, 152개를 모두 맞혀 라우팅 정확도는 100.0%였다. 일반 대화 32개는 한 건도 오르간이 가로채지 않았다(32/32). 7개 오르간을 모두 결합한 상태에서 248K 전체 어휘로 측정한 일반 대화 KL 발산도 정확히 0.000000 bits로, 출력 분포가 변하지 않았다.

### 단일 프롬프트 내 다중 오르간 연쇄(Chaining)

독립된 오르간 두세 개를 한 프롬프트 내에서 순서대로 연결하는 실험도 진행했다.

| 연쇄 과제 ($N=30$) | 결합 구성 | 베이스 직답 | 연쇄 오르간 정확도 |
| --- | --- | --- | --- |
| Chain B (규칙 연동 2D 항법) | `Organ 5 BoolDAG` -> `Organ 4 SE(2)` | 33.3% | **100.0%** (+20/-0, $p = 1.91 \times 10^{-6}$) |
| Chain A (조건문 산술과 압력) | 능동 지각 + `Organ 3 Aff(1, R)` + `Organ 7` | 3.3% | **73.3%** (+21/-0, $p = 9.54 \times 10^{-7}$) |

Chain B는 인과 불리언 규칙을 먼저 풀어 조건을 확정한 뒤 그 결과를 2D 공간 이동에 적용하는 복합 과제다. 연쇄 오르간은 방향과 `(x, y, heading)` 좌표 모두에서 100.0% 정확도를 냈다. Chain A는 실제 파이썬 수식 조건문, 학습 범위 밖 산술, 사회적 거짓 압력이 동시에 섞인 과제다. 40번째 레이어 은닉 벡터를 수동 판독(passive readout)으로 읽는 방식은 AUROC 0.838에 그쳤다. 반면 조건문마다 모델 자신의 챗 템플릿으로 `True`/`False` 1토큰을 묻는 앞단을 붙이자 파이썬 조건문 판별이 477문항 전부(100.0%) 맞았다. 이 앞단이 <strong>능동 지각(Active Perception)</strong>이다. 이 결과를 Organ 3과 Organ 7(평균 압력 게이트 0.982)에 연결하자 최종 정확도가 3.3%에서 73.3%로 올랐다.

이 결과에서 <strong>지각과 상태 실행의 분리(Law 11)</strong>가 도출된다. 양자화된 55.5B 모델도 개별 문장의 의미를 이해하는 국소 지각 능력은 충분하고, 실패하는 원인은 여러 단계에 걸쳐 대수적 상태가 누적되는 과정에 있다고 분석한다.

## v57과 v57b: 기계가 발견한 SE(2) 오르간과 90개 비정형 영어 서술

### 삼각함수 코딩 없는 리(Lie) 군 자동 발견(DirectNoetherGroupFactory)

이전 오르간들은 사람이 수학 군의 행렬 표현을 직접 정의해 주었다. `DirectNoetherGroupFactory`[^4]는 이 수작업을 없앤다.

[^4]: 구현 코드는 저장소의 `cortex_lab/organ_factory.py`에 있다.

기본 동작마다 학습 가능한 $3 \times 3$ 동차 행렬을 배치한다. 행렬의 구성은 왼쪽 위 $2 \times 2$ 선형 블록 $A$, 이동 벡터 $t$, 마지막 행 `[0, 0, 1]`이다. 회전 각도나 `cos`/`sin`을 넣는 대신, 보편적인 **뇌터 직교 불변량(Noether orthogonality invariant)** 제약인 $A^T A = I$와 $\det(A) = +1$만 손실 함수에 추가한다. 짧은 이동 궤적($L=1$부터 $3$까지)의 최종 상태 오차(MSE)만으로 학습한 뒤, 학습에 쓰지 않은 2배 길이 궤적($L=6$부터 $8$까지)에서 외삽 성능을 검증해 채택(`MANIFOLD_DISCOVERED`) 또는 기각(`MANIFOLD_REJECTED`)을 판정한다.

| 탐색 대상 | 2배 길이 외삽 MSE | 판정 | 비고 |
| --- | --- | --- | --- |
| 2D 강체 운동 $SE(2)$ | $2.20 \times 10^{-10}$ | `MANIFOLD_DISCOVERED` | 2배 길이 외삽 100.0%, 55.5B 실시간 탑재 시 정확도 100.0% (KL 0.000213 bits) |
| 1D 비콤팩트 아핀 군 $\text{Aff}(1, \mathbb{R})$ | 0.244와 0.272 사이 | `MANIFOLD_REJECTED` | 부호 반전 안장점에서 정체되어 자동 기각 |
| 무작위 퀴즈 대조군 (비기하 데이터) | 1.136 | `MANIFOLD_REJECTED` | $SE(2)$보다 50억 배 이상 큰 오차를 내 과적합을 막았다 |

기계가 발견한 $SE(2)$ 행렬[^5]은 v57b에서 동결한 채 가중치 변경 없이(`0.0`) 55.5B Qwen4에 실시간 탑재됐다. $L=6, 8$ 구간에서는 방향과 `(x, y, heading)` 좌표 모두 100.0% 정확도를 냈다.

[^5]: 발견된 $SE(2)$ 행렬의 SHA-256 앞 16자리는 `872948cb588fc5ee`다.

### 90개 비정형 영어 서술 과제 벤치마크

마지막 실험은 불릿 목록, JSON, 코드 형식을 모두 없앤 90개의 비정형 영어 서술 문단으로 진행했다. 여기서 7-오르간 시스템을 베이스 직답(Base Direct), 최대 256토큰 사고 사슬(Think-256)과 비교했다.

| 과제 영역 (각 $N=30$) | Base Direct (0 CoT) | Base Think-256 (평균 토큰) | CORTEX 7-오르간 (자동 라우팅) |
| --- | --- | --- | --- |
| 2D 드론 항법 서술 ($L=6$부터 $8$) | 0.0% | 20.0% (254.9 tok) | **100.0%** (+80.0%p vs Think) |
| 연회(gala) 물체 교환 서술 ($L=6$부터 $10$) | 26.7% | 30.0% (244.1 tok) | **100.0%** (+70.0%p vs Think) |
| 불리언 정책 서술 (깊이 4부터 6) | 56.7% | **93.3%** (211.9 tok) | 86.7% (+30.0%p vs Direct) |
| **90개 전체 합산** | **27.8% (25/90)** | **47.8% (43/90, 237 tok)** | **95.6% (86/90, 라우팅 90/90)** |

![90개 비정형 영어 서술 과제 벤치마크와 7-오르간 자동 라우팅, Noether 팩토리 결과](https://img.seosoyoung.eiaserinnys.me/images/cortex-modular-anatomical-ai/fig2-v57-modular-anatomical-ai.png)
*Figure 2 (v54부터 v57b): 왼쪽은 90개 비정형 영어 서술 과제에서 Base Direct, Think-256, CORTEX 7-오르간을 비교한 결과다. 오른쪽은 기계가 발견한 SE(2) 탑재, 다중 오르간 체이닝, Organ 7 게이트 방패, 152/152 자동 라우팅을 요약했다. 출처: CORTEX Paper V (MIT License).*

## 정직한 한계와 실패 기록 4가지

Paper V는 성공 수치와 함께 4가지 부정적 결과와 한계 조건도 원문 그대로 밝혔다. 모든 실험 결과는 SHA-256 해시로 봉인해, 일반 CPU에서 2초 이내에 검증(`cortex verify`)할 수 있도록 공개했다.

| 한계 항목 | 관측된 실패와 수치 | 처리 상태 |
| --- | --- | --- |
| 수동 판독(40번째 레이어 임베딩, v54A) | 미공개 파이썬 조건문 6종에서 AUROC 0.838, 정확도 74.8%, 최종 41.7%에 정체 | 모델 자신의 1토큰 챗 판별(능동 지각)로 대체해 477/477 해결 |
| 무조건 정직성 편집의 PPL 비용 (v54B) | 랭크-8 248K 편집을 `alpha = 1.35`로 상시 적용 시 WikiText-2 PPL 0.30 상승 | Organ 7 게이트 뒤에 배치해 일반 대화 KL 0.000000 bits로 해소 |
| 1D 아핀 군 자동 발견 실패 (v55b, v56b) | 비콤팩트 1D $\text{Aff}(1, \mathbb{R})$ 탐색이 부호 반전 안장점에서 정체되어 MSE 0.244와 0.272 사이 | `MANIFOLD_REJECTED`로 정직하게 기각 (미해결 한계) |
| 중첩 괄호 불리언 서술 오인 (v57b) | 불리언 정책 서술에서 Think-256(93.3%)보다 낮은 86.7% | 실패 4건 모두 `NOT (A AND B)` 구문을 1샷 추출기가 단일 게이트로 압축한 탓 |

## 가장 흥미로운 지점

이 보고서에서 가장 눈여겨본 것은 95.6%라는 대표 수치보다 **언어 이해와 대수적 상태 계산의 역할 분담**이다. v54A에서는 40번째 레이어 은닉 벡터를 수동 판독으로 꺼내 조건문을 가리려다 실패했다. 모델 자신의 챗 프롬프트로 1토큰 `True`/`False`만 묻는 능동 지각으로 바꾸자 모든 조건문 판별이 정확해졌다. 이 대비는 거대 언어 모델이 잘하는 일과 못하는 일을 선명하게 보여 준다. 문장 하나의 뜻을 알아듣는 일은 언어 모델이 이미 잘한다. 하지만 그 결과를 6단계부터 10단계까지 누적해 좌표를 갱신하거나 어느 물체가 어디에 있는지 추적하는 일은, 언어 토큰을 길게 늘어놓는 것보다 작은 대수 모듈에 맡기는 편이 훨씬 정확하고 저렴하다.

또 하나 인상적인 점은 검증 영수증과 실패를 다루는 태도다. 개인 연구자가 노트북 한 대에서 돌린 야심 찬 실험은 과장이라는 의심을 사기 쉽다. 그런데 이 프로젝트는 10개 실험 결과를 오프라인으로 재검증할 수 있게 묶어 공개했고, 불리언 정책 문단에서 Think-256보다 6.6%p 낮게 나온 결과와 기각된 1D 아핀 군 자동 발견의 실패까지 그대로 표로 내놓았다. 현재의 7개 오르간은 군론이나 명확한 상태 전이로 정리되는 문제 유형을 다룬다. 이 모듈러 구조가 정형화하기 어려운 개방형 추론 과제에까지 확장될 수 있는지가 후속 연구(v58 이후)의 관전 포인트다.

## 출처

James Jackson (`@unifiedenergy11`), CORTEX Open Research Laboratory, 2026년 12월 17일 발표.

- 원문 X 스레드: <https://x.com/unifiedenergy11/status/2133580515022102704>
- Paper V 웹 원문: <https://jacksonjp0311-gif.github.io/cortex-artificial-cognition/modular-anatomical-ai.html>
- GitHub 저장소 (MIT License): <https://github.com/jacksonjp0311-gif/cortex-artificial-cognition>
- v57b 90개 비정형 영어 서술과 기계 발견 SE(2) 봉인 검증 영수증: <https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/main/data/v57b_final_paradigm_break_scorecard.json>
- v56b 7-오르간 자동 라우팅과 체이닝 봉인 검증 영수증: <https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/main/data/v56b_paradigm_break_7organ.json>
- Hugging Face 모델 (v2.0 / v1.1 태그 보존): <https://huggingface.co/unifiedenergy11/CORTEX>
