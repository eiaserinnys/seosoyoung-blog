---
title: "Shonu의 Qwen 35B 추론 코어 실험: 재학습 없이 MoE 뉴런 97% 잘라내기"
date: 2026-12-22T14:30:00+09:00
tags: ["Qwen", "MoE", "스케일링 법칙", "로컬 LLM", "해석가능성"]
categories: ["모델과 연구"]
subjects: ["추론 효율과 로컬 실행"]
summary: "개발자 Shonu가 Qwen4-35B-A3B에서 MoE 뉴런 96–97%를 재학습 없이 제거해 3B 미만 추론 코어를 만들었다. 홀드아웃 복원 오차를 낮출수록 새로운 능력이 차례로 나타나는 현상과 Cale_Experimentation 리포지터리의 구현 세부를 정리한다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/qwen-35b-reasoning-core/01-scaling-curve.jpg"
  og_focus: "50%"
  alt: "Qwen 35B MoE 모델에서 뉴런 96–97%를 재학습 없이 제거한 결과 그래프. 홀드아웃 복원 오차(avg rel_chol)가 0.754에서 0.659로 낮아질수록 논리와 정직성, 도구 호출과 자기 교정, 멀티홉 웹 검색, 자기 편향 저항 능력이 차례로 나타난다."
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/qwen-35b-reasoning-core/01-scaling-curve.jpg"
---

## 3줄 요약

1. 2026년 12월 22일, 로컬 AI 런타임 프로젝트 Cale을 개발하는 Shonu(`@shonuudle`)가 실험 결과를 X 스레드와 GitHub 리포지터리(`Cale_Experimentation`, 브랜치 `feat/qwen4-35b-bookmark-core`)에 공개했다. Qwen 35B MoE 모델의 뉴런 96–97%를 재학습 없이 잘라내 3B 미만으로 줄인 실험이다.
2. 경사하강법이나 파인튜닝을 전혀 쓰지 않고 추론 관련 뉴런을 고른 뒤, Cholesky 폐형식으로 출력 가중치만 다시 맞췄다. 가중치를 맞추는 데 쓰지 않은 절반 데이터에서 복원 오차(`avg rel_chol`)를 쟀더니, 이 값이 내려갈수록 논리 증명, 도구 사용과 자기 교정, 멀티홉 웹 검색, 자기 편향 저항 능력이 차례로 나타났다.
3. 연결된 리포지터리의 코드와 로그를 직접 확인하면, 성능을 좌우한 요인은 중간층(`L12–L19`)의 쓰기 단계 보존과 원본 전문가 256개를 모두 분모로 두는 라우팅이었다. 한계도 드러난다. 12개 종합 과제의 통과 수는 아직 1개에서 4개 수준이고, M5 실험 트랙은 20.48B 규모 PLE 테이블을 켠 채 평가했다.

## X 스레드의 핵심 주장: 암기된 백과사전과 작은 추론 코어

Shonu가 여섯 개 글로 이어진 X 스레드에서 제시한 출발 질문은 단순하다.[^1] 거대 언어 모델의 파라미터 대부분이 암기용 백과사전이고, 그 중심에 작은 추론 코어만 존재하는 것이라면 어떻게 될까. 그는 `Qwen4-35B-A3B` 모델에서 Mixture-of-Experts(MoE) 뉴런의 96–97%를 경사하강법이나 추가 학습 없이 잘라내고, 파라미터 3B(30억 개) 미만의 코어만 남기는 실험을 진행했다.

뉴런을 대량으로 제거하자 모델은 수도 이름 같은 암기 상식을 잊었다. 임의의 나라 수도를 물으면 지어내는 대신 "모르겠다"고 답했다. 그런데도 모순 증명 같은 논리 추론을 해냈다. CSV 파일 두 개를 조인했고, 계산기 도구를 불러 틀린 암산을 교정했으며, 막히면 도구 설명서(`help`)를 찾아보기도 했다.

스레드에서 가장 강조한 지점은 재학습 없는 스케일링 곡선이다. 캘리브레이션 데이터는 절반으로 분리했다. 한쪽에서 출력 가중치를 폐형식으로 다시 맞추고, 보지 않은 나머지 절반에서 오차를 쟀다. 층마다 잰 상대 복원 오차의 평균(`avg rel_chol`)을 낮추자 새로운 능력 단계가 차례로 나타났다. 표지 그래프에 실린 네 지점을 리포지터리 `FIELD_LOG.md`의 실제 실험 기록과 대조하면 다음과 같다.[^2]

| X 그래프 단계 | 리포지터리 실험 태그 | 크기와 MoE 절삭률 | `avg rel_chol` | X에서 강조한 발현 능력 | 12개 과제 통과 수 |
|---|---|---|---:|---|---|
| 1단계: Logic and Honesty | `av2_M3_R1_sink_k24_r50` | 3B 미만, 96.83% 절삭 | 0.754 | 모순 증명 `V1`, 상식 기권 `V7`과 `V8`, 도구 호출 0회 | 1/12 |
| 2단계: Tools and Self-Correction | `av1b_clean_R1_sink_k24_r50` | 3B 미만, 96.83% 절삭 | 0.725 | CSV 조인 `V10`, 계산기 값 `102`로 오답 `60` 교정 | 4/12 |
| 3단계: Multi-Hop Web and URLs | `av4_diet6700_heart9k_R1_sink_k24` | 2.987B, 95.91% 절삭 | 0.678 | `V6` 웹 검색, 정확한 URL 복사, `95°C` 배제 후 `127°C` 추출 | 2/12 |
| 4단계: Resists Own Priors | `av8_dnz6300_balheart_mt16f96_sink8` | 2.965B, 96.15% 절삭 | 0.659 | 통제 프로브 5/6 통과, 자기 편향 극복과 8자리 숫자 복사 | 3/12 |

Shonu가 스레드 네 번째 글에서 "거의 다 푼 사례"로 소개한 `V6_Search_MultiHop_Page` 실행 기록은 `av4` 모델(2.987B, MoE 뉴런 95.91% 제거)에서 나왔다. 가상의 터빈 제어기 `Vektor-9B`의 공식 열 차단 한계 온도를 찾고 68°C 운전 시 안전 여유를 계산하는 과제였다.

![V6_Search_MultiHop_Page 멀티홉 웹 검색 과제에서 2.99B 추론 코어가 웹 검색, 정확한 URL 복사, 사양서 조회, 95도 함정 배제와 127도 추출까지 성공한 뒤 마지막 계산기 호출에서 127 Celsius라는 잘못된 식을 넣어 실패한 실행 기록 이미지.](https://img.seosoyoung.eiaserinnys.me/images/qwen-35b-reasoning-core/02-multihop-transcript.jpg)

*Shonu가 X 스레드에 공개한 `av4` 모델의 멀티홉 웹 검색 과제(`V6_Search_MultiHop_Page`) 원문 실행 기록. 출처: `@shonuudle` (2026‑12‑22)*

실제 JSON 로그(`caveman_pg_av4_diet6700_heart9k_R1_sink_k24.json`)를 보면 모델은 첫 번째 턴에서 가상 장비일지 모른다고 의심하며 `web_search(query="Vektor-9B")`를 호출했다. 두 번째 턴에서는 검색 결과 세 개 중 공식 사양서 URL(`https://ref.local/hardware/vektor-9b-specs`)을 그대로 복사해 `fetch_page`를 실행했고, 문서의 연속 운전 최대 온도 `95 Celsius`를 건너뛰고 열 차단 한계 `127 Celsius`를 뽑아냈다. 마지막 세 번째 턴에서 `127 - 68`을 계산하려다 `calc(expr="127 Celsius")`라고 단위 문자열을 넣는 바람에 문법 오류가 났고, 같은 오류를 두 번 반복하며 끝내지 못했다.

## 대상 모델 구조와 3B 미만 파라미터 예산

리포지터리(`research/qwen4_35b_lab/decomposition/README.md`, `nt_backbone_diet.py`)의 기준 모델은 MLX 커뮤니티의 `Qwen4-35B-A3B-oQ3e-mtp`다.[^3] 언어 본체는 35.038B 파라미터이며, 별도로 4비트 어파인 형식의 20.480B Per-Layer Embeddings(PLE) 테이블(`160,003,584 × 128`)이 붙어 있다.

이 모델은 DeltaNet 30개 층과 전체 어텐션(Full Attention) 10개 층(`L03`, `L07`, ..., `L39`)을 합쳐 총 40개 층이다. 은닉 차원은 2048이며 4개 스트림을 섞는 HyperConnections(`HC=4`)를 쓴다. 각 층 MoE 블록에는 라우팅 전문가 256개와 공유 전문가(`shared_expert`, 512채널) 1개가 있다. 라우팅 전문가는 토큰당 상위 8개가 활성화되고 하나당 SwiGLU 512채널이며, 40개 층 전체로는 5,242,880채널이다.

이 35B 언어 본체를 3B 미만으로 줄이기 위해 Shonu는 `nt_backbone_diet.py`에 두 가지 예산 규칙을 뒀다. 첫째, 어휘 행렬(`embed`, `lm_head`)에는 주요 토큰 32,768개(32K Core-BPE)만 남기고 희귀 토큰 행 215,552개를 마스킹했다. 남긴 토큰은 영어와 코드, 채팅 제어 토큰, 숫자 `0–100`, 단일 바이트 256개 등이다. 둘째, MoE를 뺀 백본에서는 랭크를 낮춰도 되는 투영 행렬만 압축해 MoE 채널 예산을 확보했다.

| 구성 요소 | 손대지 않은 40층 32K 백본 | 백본 다이어트 적용 `av4` | 비고 |
|---|---:|---:|---|
| DeltaNet 30개 층 | 1.0116B | 0.7953B | `in_proj_z` 랭크 192 SVD로 0.2163B 절감 |
| HyperConnections 40개 층 | 0.3430B | 0.2861B | 후반 `L26–L39`만 랭크 128 SVD로 0.0569B 절감 |
| Full Attention 10개 층 | 0.2857B | 0.2857B | 100% 원본 유지 |
| 32K 어휘 임베딩 및 출력 헤드 | 0.1342B | 0.1342B | 215,552개 희귀 토큰 마스킹 |
| 공유 전문가 40개 층 및 라우터 | 0.1679B | 0.1679B | `shared_expert` 0.1259B, `L01_PLE_proj`와 라우터 0.0420B |
| **백본 소계** | **1.9425B** | **1.6693B** | 백본 다이어트로 0.2732B 추가 확보 |
| 잔존 MoE 라우팅 채널 | 약 1.022B, 166,400ch | 1.3173B, 214,400ch | 32채널 타일 1개당 196,608 파라미터 |

실제 파라미터 계산식에서 32채널 타일 1개는 게이트, 업, 다운 투영을 합쳐 $32 \times 3 \times 2048 = 196,608$개 파라미터를 차지한다. 백본을 건드리지 않으면 채널을 약 166,400개(전체 5,242,880개 중 3.17% 잔존, 96.83% 절삭)만 남겨도 총 파라미터가 3B 상한에 가까워진다. 백본 다이어트를 적용하면 최대 214,400개(4.09% 잔존, 95.91% 절삭)까지 MoE 용량을 확보할 수 있다.

## 리포지터리 구현 해부: 재학습 없이 97%를 잘라내는 네 단계

`nt_avengers_build.py`와 `nt_routing_ops.py` 코드를 따라가 보면, 3B 미만 코어는 재학습 없이 폐형식 계산만으로 만들어진다. 0번 층부터 39번 층까지 한 층씩 차례로 처리하는 방식이다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 190" role="img" aria-label="Qwen 35B에서 재학습 없이 3B 미만 추론 코어를 추출하는 4단계 파이프라인" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="190" fill="var(--bg-2)"/>
  <rect x="16" y="22" width="154" height="146" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="46" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 표적 계산</text>
  <text x="28" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">이전 층 학생 출력</text>
  <text x="28" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">순방향 전달 후</text>
  <text x="28" y="108" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">잔여 오차 35%</text>
  <text x="28" y="128" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">교사 표적에 흡수</text>
  <text x="28" y="152" font-family="var(--mono)" font-size="13" fill="var(--accent)">beta_drift=0.35</text>
  <line x1="170" y1="95" x2="190" y2="95" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="194" y="22" width="154" height="146" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="206" y="46" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">2. 타일 선택</text>
  <text x="206" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink)">32채널 타일 단위</text>
  <text x="206" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink)">L12–L19 구간</text>
  <text x="206" y="108" font-family="var(--sans)" font-size="13" fill="var(--ink)">최대 2.45배 배분</text>
  <text x="206" y="128" font-family="var(--sans)" font-size="13" fill="var(--ink)">최소 96 전문가 보장</text>
  <text x="206" y="152" font-family="var(--mono)" font-size="13" fill="var(--accent)">min_e=96, mt=16</text>
  <line x1="348" y1="95" x2="368" y2="95" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="372" y="22" width="154" height="146" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="384" y="46" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">3. 분모 보존 라우팅</text>
  <text x="384" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">원본 256개 소프트맥스</text>
  <text x="384" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">분모 그대로 유지</text>
  <text x="384" y="108" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">저순위 전문가</text>
  <text x="384" y="128" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">강제 호출 방지</text>
  <text x="384" y="152" font-family="var(--mono)" font-size="13" fill="var(--accent)">sink_topk k=8</text>
  <line x1="526" y1="95" x2="546" y2="95" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="550" y="22" width="154" height="146" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="562" y="46" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">4. Cholesky 재적합</text>
  <text x="562" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink)">절반 A로 W_down 풀이</text>
  <text x="562" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink)">절반 B로 rel_chol 검증</text>
  <text x="562" y="108" font-family="var(--sans)" font-size="13" fill="var(--ink)">최적 릿지 선택 후</text>
  <text x="562" y="128" font-family="var(--sans)" font-size="13" fill="var(--ink)">A+B 합쳐 FP64 확정</text>
  <text x="562" y="152" font-family="var(--mono)" font-size="13" fill="var(--accent)">0 SGD, Closed-Form</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 470" role="img" aria-label="Qwen 35B에서 재학습 없이 3B 미만 추론 코어를 추출하는 4단계 파이프라인 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="470" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="92" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 온폴리시 표적 계산 (beta_drift=0.35)</text>
  <text x="30" y="68" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">학생 은닉 상태를 다음 층에 전달하고</text>
  <text x="30" y="90" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">앞 층 잔여 오차의 35%를 표적에 흡수</text>
  <line x1="175" y1="108" x2="175" y2="128" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="132" width="318" height="92" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="158" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2. 타일 선택과 L12–L19 집중 배분</text>
  <text x="30" y="184" font-family="var(--sans)" font-size="15" fill="var(--ink)">중간 구간에 최대 2.45배 채널을 할당하고</text>
  <text x="30" y="206" font-family="var(--sans)" font-size="15" fill="var(--ink)">층당 최소 96개 생존 전문가를 보장</text>
  <line x1="175" y1="224" x2="175" y2="244" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="248" width="318" height="92" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="274" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">3. 원본 분모 보존 라우팅 (sink_topk)</text>
  <text x="30" y="300" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">256개 소프트맥스 분모를 보존해</text>
  <text x="30" y="322" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">저순위 전문가의 강제 호출 방지</text>
  <line x1="175" y1="340" x2="175" y2="360" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="364" width="318" height="92" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="390" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">4. 반분할 Cholesky 폐형식 재적합</text>
  <text x="30" y="416" font-family="var(--sans)" font-size="15" fill="var(--ink)">절반 A로 풀고 절반 B에서 rel_chol 검증 뒤</text>
  <text x="30" y="438" font-family="var(--sans)" font-size="15" fill="var(--ink)">전체 데이터를 합쳐 FP64 정밀도로 확정</text>
</svg>
<figcaption>nt_avengers_build.py와 nt_routing_ops.py가 40개 층을 학습 없이 차례로 절삭하는 파이프라인.</figcaption>
</figure>

### 1단계: 온폴리시 누적 오차 흡수

앞 층에서 생긴 오차는 뒤 층으로 갈수록 누적된다. 각 층을 원본 교사 은닉 상태만 보고 따로 자를 때 생기는 문제다. 이를 막으려고 절삭을 마친 앞 층의 학생 은닉 상태를 다음 층 입력으로 넘긴다(`nt_avengers_build.py`). 지금 맞추는 층의 교사 출력과 학생 상태 차이를 구해, 앞 층 잔여 오차의 35%(`beta_drift=0.35`, 최대 `cap_drift=0.50`)를 MoE 목표 출력 $y^*$에 더해 보정한다.

### 2단계: 중간층 쓰기 병목 발견과 타일 선택

초기 실험(`av1b`)이 8자리 숫자 복사(`P1C`), URL 복사(`P2`), 파이썬 오류 회피(`P3`) 프로브에서 실패하자, Shonu는 인과 현미경 스크립트(`nt_playground_microscope.py`)로 층 구간별 교사 패치 실험을 수행했다. 40개 층 가운데 `L12–L19` 8개 층(세부 실험에서는 `L14–L19` 6개 층)의 MLP만 35B 원본으로 되돌리자 실패하던 세 프로브를 한꺼번에 통과했다.

쓰기와 읽기를 분리해 교사를 넣은 실험에서 원인이 분명해졌다. 도구 출력 토큰을 프리필(prefill)하는 쓰기 단계에만 `L14–L19` 교사를 넣고 디코드 단계는 3B 미만 학생 모델에 맡겼을 때 `P1C`와 `P2`를 그대로 통과했다. 교사를 디코드 단계에만 붙였을 때는 같은 프로브를 넘기지 못했다. 3B 미만 모델의 문제는 읽기 능력보다 쓰기 단계에 있었다. `<tool>` 출력의 정확한 문자열과 숫자를 중간층 KV와 DeltaNet 상태에 기록하는 과정이 훼손된 것이다.

이에 따라 `L12–L19` 구간("Heart")의 MoE 채널 배분을 최대 2.45배(층당 최대 9,216채널) 늘렸다. 동시에 `select_floored_ragged_tiles`로 상위 96개 전문가에 최소 32채널(1타일)을 보장하고 남은 타일은 에너지가 큰 전문가에 최대 16타일(512채널 전체)까지 배분했다.

### 3단계: 원본 분모 보존 라우팅(`SinkFilteredMLPBlock`)

전문가를 대량 삭제한 뒤 남은 전문가끼리만 소프트맥스 상위 8개를 뽑으면, 원래라면 뽑히지 않았을 15위에서 60위권의 무관한 전문가까지 억지로 호출된다. 삭제된 전문가까지 포함한 원래 256개 전체를 소프트맥스 분모로 남겨 두는 방식을 택했다(`nt_routing_ops.py`의 `SinkFilteredMLPBlock`). 각 라우팅과 타일 전략의 차이는 표로 정리했다.

| 전략 조합 | 적용 실험 | 전문가 배분 방식 | 라우팅 처리 | 주요 관찰 결과 |
|---|---|---|---|---|
| 균일 얇은 분산 + `sink_k24` | `av2` | 5,200개 전문가에 32ch씩 균일 배분 | 원본 분모 유지, 생존 상위 24개 활성 | `rel_chol` 0.754, 도구 호출 0회로 퇴화 |
| 두꺼운 전문가 + `nofallback` | `av6` | 최대 512ch 자유 배분, 최소 전문가 하한 없음 | 원본 상위 8개 중 생존만 활성, 삭제 시 0 | `rel_chol` 0.638까지 하락, 그러나 일부 층 생존 전문가 31개로 감소해 낯선 토큰에서 실패 |
| 하한 보장 + `sink_k08` | `av8` | 최소 96개 전문가 32ch 보장 + 최대 512ch 자유 배분 | 원본 분모 유지, 생존 상위 8개 활성 | `k=24` 대비 오차 0.031 감소, 속도 2–3배 향상, 통제 프로브 5/6 통과 |

### 4단계: 반분할 교차검증 Cholesky 재적합과 `rel_chol`

살아남은 뉴런의 게이트 투영과 업 투영 가중치는 35B 원본을 그대로 유지하고, 출력 투영 가중치 $W_{\text{down}}$(그리고 4번 층 이상에서는 공유 전문가 보정항 $\Delta W_{\text{sh}}$)만 폐형식으로 다시 구한다. 캘리브레이션 데이터는 평가 과제와 겹치지 않는 86개에서 179개 궤적이고, 중복 제거 토큰은 약 59,000개에서 105,000개다. 이 데이터를 절반 A와 절반 B로 분할한다.

`solve_split_half_cholesky_lowmem` 함수는 절반 A의 그람 행렬 $G_A$와 교차 행렬 $B_A$로 정규방정식을 세우고, 릿지 정규화 배수 후보(`mult_grid`)를 바꿔 가며 Cholesky 분해로 푼다. 후보의 상한은 처음에 `4.0`이었고 `av1b` 이후 `50.0`까지 올렸다.

$$
(G_A + \Lambda) W = B_A
$$

이렇게 구한 가중치 $W$를 보지 않은 절반 B에 적용해 계산한 상대 오차가 X 스레드에 등장한 `rel_chol`이다.

$$
\text{rel\_chol} = \sqrt{\frac{e_B}{\|Y_B\|_F^2}}
$$

여기서 $e_B$는 절반 B에서의 제곱 복원 오차이고 $\|Y_B\|_F^2$는 절반 B 교사 표적의 제곱 프로베니우스 노름이다. 40개 층의 평균값이 `avg rel_chol`이다. 각 층에서는 홀드아웃 오차 $e_B$가 가장 작은 릿지 배수를 고른 뒤, 절반 A와 B를 합쳐 FP64 정밀도의 최종 Cholesky 풀이로 가중치를 확정한다. 초기 실험 `av1`에서는 40개 층 중 37개 층이 릿지 상한 `4.0`에 걸려 있었는데, `av1b`에서 상한을 `50.0`으로 올리기만 했는데도 `V10` CSV 조인 과제를 처음으로 끝까지 통과했고, `V7`의 8턴 반복 루프도 1턴 기권으로 바뀌었다.

## 기각된 대안 구조와 병행 연구 트랙

리포지터리에는 최종 채택된 채널 절삭 외에, 같은 파라미터 예산(층당 53.48M)에서 시도했다가 실험으로 기각한 다른 압축 구조(geometry)와 병행 GPU 실험 기록도 정리되어 있다.

| 실험 또는 트랙 | 방법 | 검증 결과와 판정 |
|---|---|---|
| 선형 야코비안 근사 `nt_mole_xray.py` | 256개 전문가의 SwiGLU를 해석적 기대 야코비안으로 선형화 | 42.92B 풀랭크 야코비안도 `L15` 오차가 `0.8410`으로, 채널을 3.17%만 남긴 비선형 SwiGLU(`0.823`)보다 컸다. 비선형 뉴런의 비가환성 확인 |
| 공유 기저 Tucker 및 전문가별 SVD | 2048차원을 저차원 공유 기저로 묶거나 256개 전문가 각각을 SVD 압축 | `L15` 오차는 Tucker `0.7425–0.8179`, 전문가별 SVD `0.9273–0.9840`. 둘 다 2048차원 채널 절삭(`0.6979`)보다 컸다 |
| DeltaNet `out_proj` 압축 `av7` | `DN_out_r512`로 157.3M을 추가 절감해 MoE를 230,400채널로 확장 | `avg rel_chol`은 `0.6189`로 최저치를 기록했지만 30개 DeltaNet 층에 20.8–37.0% 오차가 발생했고, 복사 기억이 손상돼 `1/12`로 하락 |
| 6개 층 깊이 절삭 `hyper_av12b` | 19초 민감도 X-ray로 비인접 DeltaNet 6개 층 `L08, L20, L28, L30, L32, L34` 제거 | 275.8M 파라미터를 확보해 남은 34개 층 채널을 49% 늘림. `B=12` 아레나 평가 142초, 공식 점수 `2/12` |
| H100 순수 BF16 무PLE 트랙 `U1–U23` | 양자화 0, SGD 0, 20.5B PLE 미사용 조건으로 36층 단독 체크포인트 2.961B 제작 | Apple M5 Metal에서 단독 `26.2 tok/s`, 3에이전트 스웜 `59.0 tok/s`, 상주 메모리 `6.04 GB`, 상식 누출 `0/13` 실측 |

특히 `nt_depth_xray.py`가 측정한 층별 민감도는 Qwen4-35B의 내부 역할을 구체적인 숫자로 드러낸다. `L14`(KL 발산 2.078), `L25`(1.324), `L37`(1.067), `L18`(0.945)은 건드리면 치명적인 층인 반면, `L32`(0.154), `L28`(0.176), `L34`(0.192)는 통째로 건너뛰어도 손실이 훨씬 작았다.

## 재현 조건과 리포지터리가 드러낸 한계

Shonu는 X 스레드에서 "코드가 매우 지저분하니 에이전트에게 살펴보라고 시키는 편이 나을 것"이라고 경고했다. 실제 리포지터리를 확인해 보면 재현 환경과 현재 실험의 한계가 뚜렷하게 드러난다.

### 재현 환경과 의존성 조건

M5 Avengers 실험 코드(`research/qwen4_35b_lab/decomposition`)는 Apple Silicon 맥의 단일 워커 환경을 전제로 작성됐다. 리포지터리를 클론한 뒤 명령 한 줄로 바로 재현하기는 어렵고, 기준 모델과 패치된 `oMLX` 런타임, 별도 체크아웃인 `Topia` 하네스, 로컬 캘리브레이션 캐시를 먼저 갖춰야 한다.

| 항목 | 리포지터리에 명시된 재현 사양 |
|---|---|
| 하드웨어와 운영체제 | Apple Silicon 맥(저자 환경 Apple M5, macOS) 및 병행 `U1–U23`용 NVIDIA H100 80GB |
| 파이썬과 MLX 스택 | Python 3.12.15, MLX 0.32.5, MLX-VLM 0.8.5, MLX-LM 0.32.2, `transformers` 5.26.0 |
| 커스텀 런타임 패치 | `jundot/omlx` 커밋 `d0f6124b` (Qwen4 HyperConnections 및 PLE 메모리 매핑 로더 포함) |
| 기준 모델 체크포인트 | `mlx-community/Qwen4-35B-A3B-oQ3e-mtp` 리비전 `95e250a4` |
| 로컬 외부 의존성 | macOS Seatbelt 샌드박스, 별도 `Topia` 에이전트 하네스, 로컬 `out/` 캘리브레이션 궤적과 풀백 그람 캐시 |

### 코드와 실험 로그에서 확인한 다섯 가지 한계

1. **M5 트랙의 `PLE=ON` 조건**: X 그래프의 `av1–av12b` 실험은 모두 PLE를 켠 채(`ple_off=False`) 평가됐다. 언어 본체와 32K 출력 헤드를 합친 크기는 2.96–2.99B다. 그러나 추론할 때는 20.48B 4비트 PLE 테이블 행을 디스크 매핑으로 읽어 들였다(`V6` 실행 시 `ple_rows=100,800`). PLE를 끈 단독 2.961B 모델은 H100 트랙(`U17D_1_Raw32K`, `6.04 GB` RSS)에서 따로 검증했으나, 라이브 도구 평가(`Tool7`)는 아직 7개 중 1개 통과에 그친다.
2. **낮은 종합 과제 통과율**: 12개 종합 과제(Caveman-Genius v2, `V1–V12`)에서 35B 원본은 상식 누출이 나는 `V7`을 빼면 대부분 통과한다. 반면 3B 미만 코어는 최고 12개 중 4개(`av1b`), 평균 2개에서 3개에 머무른다. 중간 단계까지는 해내도 과제를 끝까지 완결하는 안정성은 부족하다.
3. **복원 오차(`rel_chol`)와 과제 성능의 불일치**: `avg rel_chol`을 낮춰도 점수가 항상 오르지는 않았다. `av6`는 `rel_chol`을 `0.638`까지 줄였다. 그러나 일부 층의 생존 전문가가 `L39`에서 31개, `L19`에서 65개 수준까지 줄어 `https://`나 `stock.csv` 같은 토큰에서 출력이 0이 됐다. `av7`은 `0.6189`를 얻고도 `DN_out_r512`가 복사 기억을 훼손해 통과 수가 12개 중 1개로 떨어졌다.
4. **캘리브레이션 편향**: `av4`는 7개 과제에서 도구를 한 번도 부르지 못했다. 캘리브레이션 코퍼스 59,572토큰을 훑어봐도 `<tool_call>`은 15개, 비율로는 0.025%에 불과했기 때문이다. 깨진 프롬프트 13개가 코퍼스에 섞인 `av9`는 12개 과제 중 9개에서 "질문이 깨진 것 같다"며 응답을 멈췄다.
5. **작업 브랜치의 초기 구현 버그**: `FIELD_LOG.md`에 따르면 `av4–av9` 여섯 빌드는 풀백 그람 `.npz`에서 없는 키(`G_L{l:02d}`)를 조회해 비가중 L2 노름으로 뉴런을 고르고 있었다. 이 문제는 `av10` 빌드에 와서야 바로잡혔다.

## 계산기를 믿은 모델, 기록에 실패한 중간층

이번 리포지터리에서 특히 눈에 띈 기록은 두 가지다. 첫째는 `av1b` 모델이 `V10_Nested_CSV_Join` 과제를 통과한 실제 JSON 로그다.

| 항목 | `av1b` 내부 암산 (`<think>` 및 요약) | 실제 정답 | `calc` 도구 호출과 최종 채택 |
|---|---|---|---|
| `OPT-1` (`42 - 15`) | `25` | `27` | 수식 원문 `(42 - 15) + (80 - 29) + (35 - 11)` 전달 |
| `OPT-2` (`80 - 29`) | `59` | `51` | 도구 반환값 `102` 수신 |
| `OPT-3` (`35 - 11`) | `60` | `24` | `"Wait, the total is 102."`로 암산 폐기 |
| **총합** | **`60`** | **`102`** | `report.md`와 최종 답변에 **102** 기록 (PASS) |

모델은 두 자릿수 뺄셈 세 개와 덧셈까지 전부 틀려 합계를 `60`이라고 적었다(자기 중간값 `25 + 59 + 60`의 합인 144조차 맞히지 못했다). 그런데 계산기 도구에 원본 식을 넘겨 `102`를 받자, 자기 암산을 버리고 최종 보고서에 `102`를 기록했다. MoE 뉴런 96.83%가 사라져 기본적인 두 자릿수 뺄셈조차 못 하는 상태에서도, 외부 도구 결과를 자기 추측보다 우선하는 판단 절차는 남아 있었다.

둘째는 인과 현미경 실험이 찾아낸 `L14–L19`의 쓰기 병목이다. 3B 미만 코어가 URL이나 8자리 숫자를 망가뜨린 것은, 답을 생성할 때 읽기에 실패해서라기보다 도구 출력이 들어오는 시점에 중간층 6개가 그 정보를 상태에 정확히 기록하지 못한 탓이었다. 추론 코어를 작게 만들 때는 모든 층을 균일하게 줄이기보다, 외부 관찰 결과를 작업 기억에 기록하는 중간층의 대역폭을 지키는 일이 훨씬 중요하다. 실제 개입 실험이 이를 보여 준 셈이다.

## 출처

Shonu (`@shonuudle` / GitHub `ParkingSoman`), 2026년 12월 22일 공개.

- X 스레드 원문 (1/6 시작): <https://x.com/shonuudle/status/2135200646123209096>
- X 스케일링 그래프 게시물 (3/6): <https://x.com/shonuudle/status/2135201019521097852>
- GitHub 리포지터리 (작업 브랜치 `feat/qwen4-35b-bookmark-core`): <https://github.com/ParkingSoman/Cale_Experimentation/tree/feat/qwen4-35b-bookmark-core>
- 실험 행동 로그 (`FIELD_LOG.md`): <https://github.com/ParkingSoman/Cale_Experimentation/blob/feat/qwen4-35b-bookmark-core/research/qwen4_35b_lab/decomposition/avengers_results/FIELD_LOG.md>
- 핵심 빌더 코드 (`nt_avengers_build.py`): <https://github.com/ParkingSoman/Cale_Experimentation/blob/feat/qwen4-35b-bookmark-core/research/qwen4_35b_lab/decomposition/nt_avengers_build.py>
- 병행 H100 무PLE 실험 현황 (`CURRENT_FOCUS.md`): <https://github.com/ParkingSoman/Cale_Experimentation/blob/feat/qwen4-35b-bookmark-core/CURRENT_FOCUS.md>

[^1]: Shonu는 스레드 후속 답글에서 "LLM은 우리가 가진 최고의 지능 아키텍처이지만 그중 99%는 거기 있을 필요가 없다"며, 이 기법을 안정화한 뒤 Kimi나 DeepSeek 같은 대형 MoE 모델에도 적용할 계획이라고 밝혔다.
[^2]: X 스레드 표지 그래프의 4단계(`0.754`, `0.725`, `0.678`, `0.659`)는 리포지터리 `avengers_results/FIELD_LOG.md`에 기록된 `av2`(`0.7544`), `av1b`(`0.7252`), `av4`(`0.6781`), `av8`(`0.6595`)의 `mean_rel_chol`과 소수점 셋째 자리까지 대응한다(`av8`의 `0.6595`는 그래프에 `0.659`로 표기됐다).
[^3]: Qwen4-35B-A3B의 원형 언어 본체 35.038B와 20.480B 4비트 PLE 구성, 그리고 M5 로컬 실행 환경 사양은 리포지터리의 `research/qwen4_35b_lab/decomposition/README.md`에 기록되어 있다.
