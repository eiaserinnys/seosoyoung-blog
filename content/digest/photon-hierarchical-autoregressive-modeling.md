---
title: "PHOTON: Hierarchical Autoregressive Modeling for Lightspeed and Memory-Efficient Language Generation"
date: 2026-12-07T08:40:00+09:00
tags: ["논문 리뷰", "아키텍처", "KV 캐시", "추론 효율성", "로컬 LLM"]
categories: ["모델과 연구"]
subjects: ["추론 효율과 로컬 실행"]
summary: "후지쯔 리서치의 계층적 자기회귀 모델 PHOTON 논문(arXiv:2512.20687v2)을 정리한다. 신구 키요유키가 PHOTON을 직접 재구축해 기존 GGUF 로컬 모델에 적용하고 RTX 5090에서 실측한 결과도 함께 다룬다. 토큰 단위 수평 스캔을 다중 해상도 수직 스캔으로 바꾸어 KV 캐시 메모리 트래픽을 크게 줄이고, 긴 입력의 처리 효율을 높이는 원리와 한계를 살핀다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/fig1-photon-overview.png"
  alt: "PHOTON의 전체 계층 구조, 상향식 컨텍스트 인코더와 하향식 병렬 지역 디코더 도식"
  og_focus: "16%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/fig1-photon-overview.png"
---

## 3줄 요약

1. 후지쯔 리서치 연구팀의 PHOTON 논문(arXiv:2512.20687v2, 2025년 12월 공개, 2026년 1월 개정)을 정리했다. 신구 키요유키(Kiyoyuki Shingu)가 2026년 12월 PHOTON을 직접 재구축해 기존 로컬 GGUF 모델에 적용하고 실측한 기록도 함께 담았다.
2. PHOTON은 기존 트랜스포머의 토큰 단위 수평 스캔을 다중 해상도 수직 스캔으로 바꿨다. 디코딩 중 최상위 압축 상태만 갱신하는 재귀 생성(RecGen)으로 KV 캐시 읽기 트래픽을 크게 줄여, 메모리 1 GiB당 처리량(TPM)을 1,000배 이상(600M 모델 기준 최대 1,856배) 높였다.
3. 신구 키요유키의 독립 구현에서도 효과가 확인됐다. 20,352토큰 입력에서 첫 토큰 응답 시간(TTFT)은 25.6배, 전체 생성 시간은 6.4배 단축됐고 KV 캐시 할당량은 90% 줄었다. 반면 1,075토큰 입력에서는 고정 버퍼 부담 때문에 이득이 제한된다는 점도 확인됐다.

## 기존 트랜스포머가 긴 입력에서 느려지는 이유

트랜스포머 기반 언어 모델은 문맥이 길어질수록 추론 비용이 가파르게 늘어난다. 이 현상은 추론의 두 단계인 프리필(prefill)과 디코딩(decoding)에서 서로 다른 병목으로 나타난다. 사용자가 프롬프트를 입력하면 모델은 프리필 단계에서 전체 입력 토큰을 병렬로 계산해 각 토큰의 키(Key)와 값(Value) 벡터를 저장하는데, 이렇게 보관해 둔 영역을 KV 캐시라 부른다. 프리필에서는 셀프 어텐션 연산량이 입력 길이 $T$의 제곱에 비례하고 피드포워드 연산까지 더해지므로 계산량이 병목이 된다(compute-bound).

반면 응답을 한 토큰씩 생성하는 디코딩 단계에서는 병목의 성격이 달라진다. 기존 자기회귀 트랜스포머의 토큰 단위 KV 캐시는 평면적으로 계속 늘어난다. 모델은 토큰을 하나 생성할 때마다 이 캐시 전체를 반복해서 읽고 갱신하는데, 논문은 이를 수평 스캔(horizontal token-by-token scanning)이라 부른다. 문맥이 길어지고 동시 요청(배치 크기)이 많아질수록 메모리 병목(memory-bound)이 지배적이 된다. GPU 연산 장치의 계산 속도보다 메모리에서 KV 캐시를 읽어 오는 대역폭이 전체 속도를 제한하기 때문이다.

후지쯔 리서치 연구팀[^affiliations]은 자연어의 계층 구조에서 해법을 찾았다. 서브워드가 모여 단어가 되고, 단어들이 문장과 문서를 구성하는 식으로 자연어는 본래 여러 단계가 겹쳐 이루어진다. 글을 이어 쓸 때도 앞서 나온 모든 토큰의 세밀한 표현을 매번 다시 참조하기보다, 전개 중인 담화 상태를 압축해 유지하다가 실제 단어를 생성할 때만 세부 표현을 복원하는 편이 자연스럽다. 연구팀은 수평 스캔을 이 방식의 다중 해상도 수직 스캔(vertical multi-resolution scanning)으로 바꾼 계층적 자기회귀 모델 PHOTON(Parallel Hierarchical Operation for TOp-down Networks)을 제안했다.

이전에도 Block Transformer처럼 블록 단위 전역 계산과 토큰 단위 지역 디코딩을 분리해 KV 캐시 부담을 줄이려는 시도는 있었다. 그러나 Block Transformer는 단일 계층만 사용하며 추론 도중 다중 추상화 상태를 지속적으로 유지하지 못한다. PHOTON은 여러 단계의 잠재 스트림을 유지하면서 상향식 압축과 하향식 병렬 복원을 결합해 이 한계를 해소한다.

![바닥에 길게 늘어진 토큰 타일 띠 옆에서 치비 서소영이 3단 계층으로 압축된 블록 피라미드 맨 위의 작은 타일 하나를 양손으로 쥐고 살피는 장면](https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/chibi-01-horizontal-vs-vertical.png)

[^affiliations]: 저자는 5명이다. 제1저자는 이치카와 유마(Yuma Ichikawa, Fujitsu Limited, RIKEN Center for AIP)이고, 공동 저자는 Naoya Takagi(Fujitsu), Takumi Nakagawa(Fujitsu, 도쿄과학대학), Yuzi Kanazawa(Fujitsu), Akira Sakai(Fujitsu, 도카이대학)다.

## PHOTON의 아키텍처와 학습 방식

PHOTON은 상향식 계층 인코더(Hierarchical Encoder)와 하향식 계층 디코더(Hierarchical Decoder)로 이루어진다(전체 구조는 글 상단 커버의 논문 Figure 1 참조). 길이가 $T$인 입력 토큰 시퀀스에 $L$개의 계층을 두며, 각 계층 $l$은 하위 계층 표현 $C_l$개를 묶어 하나의 상위 단위로 압축한다. 논문의 기본 설정인 2계층($L=2$)과 청크 길이 $C_1=4, C_2=4$를 쓰면 1계층에서 토큰 4개가 1개 청크로 합쳐진다. 2계층에서는 그 청크 4개가 다시 하나로 합쳐져 최상위 시퀀스 길이가 $M_2 = T/16$으로 줄어든다.

| 구성 요소 | 역할 | 어텐션 범위 |
|---|---|---|
| 청커 ${\mathcal{C}}^{(l)}_{\theta}$ | 하위 $C_l$개 벡터를 1개로 압축 | 없음 |
| 인코더 ${\mathcal{F}}^{(l)}_{\theta}$ | 압축 청크의 전역 문맥 처리 | ${M_l = T / C_{\le l}}$ |
| 변환기 ${\mathcal{U}}^{(l)}_{\theta}$ | 상위 1개를 접두 $R_l$개로 확장 | 없음 |
| 지역 디코더 ${\mathcal{G}}^{(l)}_{\theta}$ | 청크 내 앞선 토큰만 참조해 복원 | ${R_l + C_l}$ |

계층 인코더(${\mathcal{E}}^{(l)}_{\theta} = {\mathcal{F}}^{(l)}_{\theta} \circ {\mathcal{C}}^{(l)}_{\theta}$)는 청커와 컨텍스트 인코더를 차례로 실행한다. 여기서 $C_{\le l}$은 1계층부터 $l$계층까지의 청크 길이를 곱한 값이다. 전역 어텐션 길이가 $T$에서 $M_l = T/C_{\le l}$로 줄어 프리필 계산량은 $\sum_{l=1}^{L}\mathcal{O}((T/C_{\le l})^2)$로 감소한다.

계층 디코더(${\mathcal{D}}^{(l)}_{\theta} = {\mathcal{G}}^{(l)}_{\theta} \circ {\mathcal{U}}^{(l)}_{\theta}$)는 압축된 상위 잠재 벡터에서 하위 표현을 하향식으로 복원한다. 인과성을 지키기 위해 $g$번째 하위 청크를 만들 때는 직전 $(g-1)$번째 상위 잠재 벡터를 입력으로 받는다. 지역 자기회귀 디코더의 어텐션 범위는 전체 문맥 길이 $T$와 무관하게 $R_l + C_l$로 고정된다. 따라서 서로 다른 하위 청크를 병렬로 디코딩할 수 있고, 토큰당 지역 계산량도 $T$에 대해 $\mathcal{O}(1)$로 일정하다. 최하단에서 복원된 $\widehat{X}^{(0)}$는 일반 디코더 전용 언어 모델과 마찬가지로 어휘 로짓으로 투영된다.

학습 손실은 표준 다음 토큰 예측 손실($\mathcal{L}_{\mathrm{token}}$)에 계층 간 일관성을 맞추는 보조 재귀 손실($\mathcal{L}_{\mathrm{rec}}$)을 더한 형태다.

$${\mathcal{L}}_{\mathrm{PHOTON}}(\theta;{\mathcal{D}}) = {\mathcal{L}}_{\mathrm{token}} + \alpha{\mathcal{L}}_{\mathrm{rec}}$$

재귀 손실 $\mathcal{L}_{\mathrm{rec}}$는 상향식 인코더가 만든 상태 $X^{(l-1)}$와 하향식 디코더가 복원한 상태 $\widehat{X}^{(l-1)}$ 사이의 코사인 거리($1 - \mathrm{CosineSimilarity}$)를 모든 계층에 걸쳐 평균한 값이다. 이 항을 함께 최소화하면 하향식 디코더가 상향식 인코더의 압축 표현을 충실하게 재현하도록 훈련된다. 이것이 재귀 생성이 성립하는 이론적 근거다.

## 재귀 생성(RecGen): 상향식 재인코딩 없애기

![PHOTON 재귀 생성 구조](https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/fig2-recursive-generation.png)
*재귀 생성(RecGen) 흐름. 프롬프트 프리필을 한 번 마친 뒤 최상위 KV 캐시만 유지하고, 하향식 디코딩에서 나온 병목 복원 상태로 최상위 스트림을 직접 갱신한다. 출처: Ichikawa et al., arXiv:2512.20687v2 Figure 2*

표준 계층 생성(HierGen)만으로도 토큰 단위 계산은 고정된 지역 창으로 제한된다. 그러나 새로 생성된 토큰을 전역 문맥에 반영하려면, 청크가 끝날 때마다 생성된 토큰을 최하위 계층부터 상향식으로 다시 인코딩해 모든 계층의 인코더 KV 캐시를 갱신해야 한다. 이 과정은 불필요한 전역 어텐션 갱신과 다중 계층 KV 트래픽을 유발한다.

연구팀은 이 상향식 재인코딩 단계를 통째로 제거하는 재귀 생성(Recursive Generation, RecGen)을 도입했다. 프롬프트의 계층 프리필을 한 번 마치고 나면, 하위 인코더(1계층부터 $L-1$계층까지)의 KV 캐시를 모두 버리고 최상위 인코더의 캐시 $\mathrm{KV}^{(L)}$만 유지한다. 이후에는 최상위 1스텝에 해당하는 $C_{\le L}$개 토큰을 한 묶음으로 생성한다. 논문은 이를 메타 컨텍스트라 부르며, 묶음마다 다음 세 단계만 반복한다.

1. 현재 최상위 상태 $X^{(L)}_g$를 조건으로 하향식 디코더 스택을 실행해 다음 메타 컨텍스트의 토큰을 샘플링한다. 동시에 병목 계층($L-1$)의 디코더 복원 상태 $\widehat{X}^{(L-1)}$도 얻는다.
2. 새 토큰을 최하위 계층부터 다시 인코딩하는 대신, 방금 얻은 병목 복원 상태 $\widehat{X}^{(L-1)}$를 최상위 청커 ${\mathcal{C}}^{(L)}_{\theta}$에 그대로 넣어 다음 요약 벡터 $\widehat{A}^{(L)}_{g+1}$를 만든다.
3. 이 요약 벡터로 최상위 인코더 ${\mathcal{F}}^{(L)}_{\theta}$와 캐시 $\mathrm{KV}^{(L)}$만 한 스텝 갱신한다.

| 방식 | 전역 KV 크기 | 전역 KV 읽기 | 지역 창 | 재인코딩 |
|---|---|---|---|---|
| Vanilla | ${\mathcal{O}(T)}$ | ${\mathcal{O}(T^2)}$ | 없음 | 없음 |
| HierGen | ${\sum_{l}\mathcal{O}(T/C_{\le l})}$ | ${\sum_{l}\mathcal{O}((T/C_{\le l})^2)}$ | ${\mathcal{O}(R_l + C_l)}$ | 전체 계층 |
| RecGen | ${\mathcal{O}(T/C_{\le L})}$ | ${\mathcal{O}((T/C_{\le L})^2)}$ | ${\mathcal{O}(R_l + C_l)}$ | 불필요 |

RecGen에서는 디코딩 도중 문맥 길이에 비례해 커지는 전역 KV 캐시가 최상위 $\mathrm{KV}^{(L)}$ 하나뿐이다. 하향식 디코더의 지역 KV 캐시는 청크가 끝날 때마다 즉시 폐기한다. 디코딩 중 GPU에는 계층 디코더와 최상위 인코더만 유지하면 되므로 모델 상주 메모리까지 줄어든다. 논문 부록 A(정리 A.6)의 증명에 따르면, 병목 지점($L \to L-1$)에서 디코더 복원 상태가 인코더 상태와 일치하면($\widehat{X}^{(L-1)} = X^{(L-1)}$) RecGen과 HierGen의 출력 토큰 분포는 수학적으로 완전히 같다. 이 조건이 병목 재귀 일관성이며, 하위 계층에 대한 별도 가정은 필요 없다.

## 논문 실험 결과: 처리량, 메모리, 품질의 균형

연구팀은 LLaMA 아키텍처를 기반으로 600M, 900M, 1.2B 세 가지 규모의 모델을 만들고 일반 트랜스포머(Vanilla), Block Transformer, PHOTON($L=2, C_1=4, C_2=4$)을 비교했다. 모든 모델은 The Pile(134B 토큰)에서 컨텍스트 길이 2,048로 학습했다. 비교 대상의 총 학습 연산량(FLOPs)은 PHOTON 1에포크와 동일하게 맞췄으며, 하드웨어로는 NVIDIA DGX H200 GPU를 사용했다.[^alpha-zero]

추론 효율은 두 가지 서빙 시나리오로 측정했다. 하나는 입력이 길고 출력이 짧은 프리필 중심(PF: 입력 2,048, 출력 128)이고, 다른 하나는 입력이 짧고 출력이 긴 디코딩 중심(DE: 입력 128, 출력 2,048)이다. 핵심 지표는 샘플당 KV 메모리(GiB), 처리량(K tok/s), TPM이다. TPM(Throughput / Memory, 단위 K tok/s/GiB)은 메모리 1 GiB당 처리량으로, 다중 요청 환경의 메모리 효율을 요약한다. 언어 모델링 품질은 WikiText 퍼플렉시티(PPL)와 HellaSwag(HS), SciQ, ARC-Easy(ARCe) 제로샷 정확도로 평가했다.

먼저 추론 효율 비교다. TPM 단위는 K tok/s/GiB, KV 메모리 단위는 GiB, 처리량 단위는 K tok/s다.

| 모델 | TPM PF (↑) | TPM DE (↑) | KV PF (↓) | KV DE (↓) | 처리량 PF (↑) | 처리량 DE (↑) |
|---|---:|---:|---:|---:|---:|---:|
| Vanilla 600M | 3.24 | 7.35 | 0.275 | 0.230 | 0.89 | 1.69 |
| Block 600M | 562.73 | 1,528.71 | 0.044 | 0.031 | 24.76 | 47.39 |
| PHOTON 600M | 1,262.58 | 3,062.17 | 0.031 | 0.023 | 39.14 | 70.43 |
| Vanilla 900M | 3.99 | 6.61 | 0.298 | 0.354 | 1.19 | 2.34 |
| Block 900M | 485.74 | 1,386.05 | 0.054 | 0.038 | 26.23 | 52.67 |
| PHOTON 900M | 1,141.62 | 2,797.04 | 0.037 | 0.027 | 42.24 | 75.52 |
| Vanilla 1.2B | 1.21 | 2.56 | 0.439 | 0.390 | 0.53 | 1.00 |
| Block 1.2B | 205.00 | 540.20 | 0.070 | 0.051 | 14.35 | 27.55 |
| PHOTON 1.2B | 543.86 | 1,216.67 | 0.044 | 0.036 | 23.93 | 43.80 |

다음은 같은 모델들의 언어 모델링 품질 비교다.

| 모델 | WikiText PPL (↓) | HellaSwag (↑) | SciQ (↑) | ARC-Easy (↑) |
|---|---:|---:|---:|---:|
| Vanilla 600M | 22.38 | 41.24 | 72.30 | 43.94 |
| Block 600M | 27.25 | 37.01 | 70.30 | 42.63 |
| PHOTON 600M | 29.91 | 35.49 | 67.70 | 42.97 |
| Vanilla 900M | 20.41 | 44.72 | 76.10 | 47.73 |
| Block 900M | 26.37 | 37.06 | 71.20 | 43.43 |
| PHOTON 900M | 26.23 | 38.24 | 69.00 | 44.32 |
| Vanilla 1.2B | 19.68 | 45.65 | 81.50 | 49.33 |
| Block 1.2B | 22.84 | 41.74 | 74.90 | 45.83 |
| PHOTON 1.2B | 23.79 | 40.70 | 69.30 | 46.25 |

1.2B 모델의 디코딩 중심(DE) 환경에서 PHOTON은 일반 트랜스포머 대비 KV 메모리를 10.8분의 1로 줄이고 처리량을 43.8배로 높였다. 그 결과 TPM은 475배가 됐다. 대신 같은 규모에서 WikiText PPL은 19.68에서 23.79로 다소 높아지고 제로샷 정확도는 낮아진다. Block Transformer와 같은 파라미터 규모끼리 비교하면 개별 품질 지표가 약간 뒤처지는 칸도 있지만, TPM과 품질을 함께 놓고 보는 파레토 프런티어에서는 PHOTON이 모든 시나리오와 지표에서 Block Transformer보다 일관되게 우위다.

![PHOTON TPM과 품질의 파레토 프런티어](https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/fig3-tpm-pareto.png)
*프리필 중심(PF)과 디코딩 중심(DE) 환경에서 TPM 대비 WikiText 퍼플렉시티(상단) 및 제로샷 평균 정확도(하단)의 파레토 프런티어 비교. PHOTON(주황 사각형)이 Vanilla(검은 원)와 Block Transformer(파란 삼각형) 대비 일관되게 우위다. 출처: Ichikawa et al., arXiv:2512.20687v2 Figure 3*

여기에 600M PHOTON 모델의 디코딩 방식을 표준 HierGen에서 RecGen으로 교체하면 효율 격차가 한층 커진다.

| 지표 | 설정 | HierGen | RecGen | 개선 폭 |
|---|---|---:|---:|---:|
| TPM (K tok/s/GiB, ↑) | PF | 1,262.58 | 2,828.06 | 약 2.2배 |
| TPM (K tok/s/GiB, ↑) | DE | 3,062.17 | 13,642.50 | 약 4.5배 |
| KV 메모리 (GiB, ↓) | PF | 0.031 | 0.031 | 동일 |
| KV 메모리 (GiB, ↓) | DE | 0.023 | 0.012 | 약 1.9배 감소 |
| 처리량 (K tok/s, ↑) | PF | 39.14 | 87.67 | 약 2.2배 |
| 처리량 (K tok/s, ↑) | DE | 70.43 | 163.71 | 약 2.3배 |

디코딩 중심 환경에서 600M PHOTON RecGen의 TPM은 같은 600M 일반 트랜스포머(7.35)의 1,856배다.[^recgen-eval]

논문 부록의 요소별 비교 실험(ablation)에서는 두 가지 설정을 바꿔 봤다. 첫째, 청크 길이 $(C_1, C_2)$를 $(4,4)$에서 $(2,2)$로 줄이면 압축률은 낮아지지만 언어 모델링 품질이 뚜렷하게 개선된다.

| 지표 (600M PHOTON) | 청크 (2, 2) | 청크 (4, 4) | 비교 |
|---|---:|---:|---|
| TPM PF (K tok/s/GiB, ↑) | 175.45 | 1,262.58 | (4, 4) 우세 |
| TPM DE (K tok/s/GiB, ↑) | 418.30 | 3,062.17 | (4, 4) 우세 |
| KV 메모리 PF (GiB, ↓) | 0.066 | 0.031 | 절반 이하 |
| KV 메모리 DE (GiB, ↓) | 0.053 | 0.023 | 절반 이하 |
| 처리량 PF (K tok/s, ↑) | 11.58 | 39.14 | 약 3.4배 |
| 처리량 DE (K tok/s, ↑) | 22.17 | 70.43 | 약 3.2배 |
| WikiText PPL (↓) | 24.28 | 29.91 | (2, 2) 개선 |
| 제로샷 평균 (↑) | 52.01% | 48.72% | (2, 2) 우세 |

$(2,2)$ 설정은 품질 격차를 줄이면서도 DE 기준 TPM이 일반 트랜스포머의 57배 수준이다.

두 번째 설정은 재귀 손실 가중치 $\alpha$다. 이를 조절한 실험에서는 $\alpha=0.3$에서 제로샷 평균 정확도가 가장 높았고, $\alpha=0.4$부터는 지나친 정규화로 퍼플렉시티가 악화됐다.

연구팀은 논문 말미에 세 가지 한계를 명시했다. 단일 사전학습 코퍼스(The Pile)와 소수 벤치마크만 사용했고, 검증한 최대 모델 규모도 1.2B까지였다. 청크 크기와 컨텍스트 변환기 폭 같은 주요 하이퍼파라미터에 대한 전면적인 민감도 분석도 이번 논문에는 포함하지 못했다.

[^alpha-zero]: 메인 실험(Table 1)에서는 계층 구조와 병렬 지역 디코딩 자체의 효과를 분리해 관찰하기 위해 재귀 손실 가중치를 $\alpha=0.0$으로 두었다. 부록 B.3에 따르면 $\alpha=0$인 경우에도 학습이 진행되면서 재귀 손실이 자연스럽게 감소했다.
[^recgen-eval]: RecGen은 정답 토큰 대신 모델 자신이 복원한 상태로 전역 문맥을 갱신한다. 이 때문에 표준 teacher-forcing 파이프라인으로는 우도(likelihood) 기반 지표인 PPL을 그대로 계산하기 어렵다. 연구팀은 Table 1의 PPL과 제로샷 정확도를 HierGen 기준으로 측정했고, RecGen의 엄밀한 우도 평가는 후속 과제로 남겼다.

## 독립 재현 실험: 기존 GGUF 모델에 PHOTON을 적용한 RTX 5090 실측

논문 실험은 후지쯔 연구팀의 H200 사전학습이 기준이었다. 일본 개발자 신구 키요유키(Kiyoyuki Shingu)는 논문을 바탕으로 PHOTON을 독자 재구축해 개인용 GPU에서 실측했고, 그 결과를 2026년 12월 6일 note.com에 공개했다. 새로 사전학습하는 과정을 건너뛰고, 기존 오픈 모델(`Inkling-2-Mini-Unlock`)의 GGUF 양자화 파일(`UD-Q4_K_XL`)에 압축 및 복원용 FP32 추가 가중치 GGUF를 함께 불러와 PHOTON을 적용했다.

기존 추론기와 자체 구현 엔진은 출력 조건을 동일하게 맞췄다.

| 항목 | 실험 조건 |
|---|---|
| 하드웨어 | NVIDIA GeForce RTX 5090 1장, VRAM 32 GB |
| 기반 모델 | `Inkling-2-Mini-Unlock` GGUF, `UD-Q4_K_XL` 양자화 |
| 추가 가중치 | 압축 및 복원용 FP32 GGUF 별도 로드 |
| 추론 엔진 | `llama.cpp` 전체 컨텍스트판 대 자체 `PHOTON HierGen v5` |
| 입출력 길이 | 입력 1,075토큰 및 20,352토큰, 출력 128토큰 고정 |
| 측정 방식 | 워밍업 후 각 2회 평균, 측정 간 캐시 미재사용 |

| 측정 항목 | 1,075 Vanilla | 1,075 PHOTON | 20,352 Vanilla | 20,352 PHOTON | 20,352 개선 |
|---|---:|---:|---:|---:|---|
| 128토큰 완료 (초) | 1.487 | 1.342 | 8.705 | 1.365 | 6.4배 빠름 |
| TTFT (초) | 0.385 | 0.257 | 7.240 | 0.283 | 25.6배 빠름 |
| 디코딩 속도 (tok/s) | 116.7 | 117.7 | 88.0 | 118.1 | 34% 향상 |
| KV 캐시 (MiB) | 240 | 384 | 3,840 | 384 | 90% 감소 |

![20,352토큰 입력 시 Transformer와 PHOTON 실측 비교](https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/shingu-20k-benchmark.png)
*RTX 5090에서 20,352토큰 입력과 128토큰 출력을 측정한 비교 결과. 출처: Kiyoyuki Shingu, note.com*

입력 길이가 약 19배(1,075토큰에서 20,352토큰으로) 늘자 두 아키텍처는 다르게 반응했다. 기존 트랜스포머는 TTFT와 총 완료 시간이 급증했고 KV 캐시 할당량도 16배가 됐다. PHOTON 변환판은 TTFT와 총 완료 시간이 거의 변하지 않았고, 디코딩 속도도 118 tok/s 부근을 유지했다.

![1,075토큰과 20,352토큰에서의 KV 캐시 할당량 비교](https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/shingu-kv-comparison.png)
*입력 길이별 KV 캐시 할당량 비교. 출처: Kiyoyuki Shingu, note.com*

1,075토큰짜리 짧은 입력에서는 생성 완료가 약 1.1배(시간 9.8% 감소) 빨라지는 데 그쳤고, 고정 버퍼 확보 때문에 KV 캐시 할당량이 240 MiB에서 384 MiB로 60% 늘었다. 문맥이 길수록 효율 이득이 커진다는 논문의 주장은 짧은 입력과 긴 입력 양쪽의 실측에서 확인됐다.

속도가 빨라진 대가로 답변 품질이 떨어지지 않았는지 확인하는 간단한 점검 두 가지도 함께 진행됐다. 하나는 대화 이력을 이어받아 `hello world!` 출력 코드를 `print("moon cedar")`로 수정하는 과제다. 다른 하나는 20,352토큰 긴 입력 맨 앞에 넣어 둔 암호(`MAPLE-SEVEN`)를 끝에서 다시 묻는 시험이다. 두 시험 모두 기존 모델과 PHOTON 변환판이 동일한 정답을 출력했다.

신구는 이번 실측을 해석할 때 주의할 점 네 가지도 직접 밝혔다.

- **추론 엔진 차이**: 기존 모델은 `llama.cpp`로, PHOTON은 자체 제작 엔진으로 돌렸기 때문에 속도 향상 전부가 PHOTON 알고리즘 단독 효과라고 단정할 수는 없다.
- **출력 토큰 고정**: 양쪽이 같은 토큰을 같은 순서로 출력하도록 고정했으므로, 자유 생성 환경의 본격적인 벤치마크 품질 평가는 별도로 진행해야 한다.
- **메모리 절감 범위**: 긴 입력에서 확인한 KV 캐시 90% 절감은 KV 캐시 할당량 기준이며, FP32로 올린 압축 및 복원용 추가 가중치까지 포함한 전체 VRAM 사용량 절감률과는 다르다.
- **비공식 독자 구현**: 공개 논문을 참고해 개인이 재구축한 구현체이며, 후지쯔의 공식 제품(`Fujitsu Kozuchi PHOTON`)이 아니다.[^tvtokyo]

![치비 서소영이 왼쪽 접시에 하늘색 번개와 작은 정육면체를, 오른쪽 접시에 펼쳐진 두꺼운 책과 돋보기를 올린 양팔저울을 들고 기울기를 살피는 장면](https://img.seosoyoung.eiaserinnys.me/images/photon-hierarchical-autoregressive-modeling/chibi-02-efficiency-quality-scale.png)

[^tvtokyo]: 테레비도쿄(テレ東)가 2026년 7월 공개한 소개 영상(<https://www.youtube.com/watch?v=huoR2hSkbP4>, 6분 25초 부근)에서 제1저자 이치카와 유마는 "모델 규모가 커질수록 단일 질의응답(1쿼리 1응답)에서도 기존 트랜스포머와의 성능 격차가 점점 줄어드는 경향이 있다"고 밝혔다. 신구는 이 대목에 주목해 이번 재현 실험에 나섰다고 적었다.

## 가장 흥미로운 지점

내가 눈여겨본 것은 입력 길이에 따른 손익과 남아 있는 품질 문제다. 논문 본문이 검증한 조건이 컨텍스트 길이 2,048과 1.2B 파라미터 규모에 한정돼 있었기 때문에, 실제 긴 문맥 추론에서 입력이 어느 정도 길어야 구조적 이득이 커지는지는 알기 어려웠다. 신구의 독립 재현은 1,075토큰과 20,352토큰을 직접 대조해 두 구간에서 효율 양상이 반대로 나타난다는 점을 보여주었다. PHOTON은 짧은 입력에서는 고정 버퍼 때문에 메모리를 더 쓰지만, 입력이 19배인 약 2만 토큰으로 길어져도 응답 시간과 KV 캐시가 거의 변하지 않는다.

성능 효율과 달리 출력 품질과 대형 모델 확장성에는 아직 확인되지 않은 과제가 많다. 논문 Table 1의 1.2B PHOTON은 일반 트랜스포머보다 WikiText 퍼플렉시티가 약 4.1 높고(낮을수록 좋다), SciQ 정확도는 12.2%p 낮다. 신구의 실험도 고정 토큰 속도 측정과 간단한 품질 점검 두 가지에 그쳐, 긴 문맥 추론의 복합적인 생성 품질은 아직 검증 전이다. 부록 B.2에서는 청크를 $(2,2)$로 줄이자 품질이 개선됐고, 논문 본문(3.1절)은 절약한 메모리 대역폭을 테스트 타임 스케일링에 재투자하는 방안도 제시했다. 이런 조정이나 더 큰 모델 규모에서 품질 격차가 실제 얼마나 줄어드는지가 PHOTON의 실전 채택을 좌우할 것이다.

## 출처

- 주 자료: Yuma Ichikawa, Naoya Takagi, Takumi Nakagawa, Yuzi Kanazawa, Akira Sakai (Fujitsu Limited 외), *PHOTON: Hierarchical Autoregressive Modeling for Lightspeed and Memory-Efficient Language Generation*, arXiv:2512.20687v2
  - 공개일: v1 2025년 12월 22일, v2 2026년 1월 8일
  - 원문: <https://arxiv.org/abs/2512.20687v2>
- 추가 자료: Kiyoyuki Shingu, *富士通の新技術「PHOTON」を論文から自力で再現したら、LLMが6.4倍速くなった件！！！*, note.com
  - 공개일: 2026년 12월 6일
  - 원문: <https://note.com/kiyo_shin/n/n65182286adea>

치비 서소영 삽화 2장은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 `gpt-image-2.6-flare`로 따로 생성했다.
