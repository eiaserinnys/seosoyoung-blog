---
title: "PhaseAttn: Co-Rotating Pre-RoPE Gauge & E8 Lattice KV-Cache Compression"
date: 2026-12-31T02:15:00+09:00
tags: ["KV 캐시", "양자화", "추론 효율성", "로컬 LLM", "LoRA"]
categories: ["모델과 연구"]
subjects: ["추론 효율과 로컬 실행"]
summary: "독립 연구자 James Jackson이 오픈소스 KV 캐시 압축 프로젝트 PhaseAttn을 MIT 라이선스로 공개했다. RoPE 회전 편향을 역으로 풀어 제거하고 E8 구면 격자를 적용해 KV 캐시를 14배 이상 줄인다. v4.0의 PhaseLoRA 1비트 E8, 16턴 비제약 에이전트 검증, .phasepkt 스웜 인계부터 v6.0과 v7.0의 이중 작업 기억과 Gemma 4 K=V 결합, 깃허브 코드 리뷰에서 제기된 반론까지 함께 정리한다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/phase-attn/cover.png"
  alt: "검은 배경 오른쪽에 붉은빛 E8 격자 구조가 빛나고 왼쪽에 PhaseAttn 프로젝트명과 1M 토큰 로컬 추론 핵심 지표를 담은 대표 이미지"
  og_focus: "78%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/phase-attn/cover.png"
---

## 3줄 요약

1. 독립 연구자 James Jackson이 로컬 대형 언어 모델의 KV 캐시를 재학습 없이 1.125비트에서 3.25비트 수준으로 압축하는 PhaseAttn(MIT 라이선스)을 공개했다. 첫 릴리스 뒤 23시간 만에 v7.0까지 연달아 내놓았다.
2. 세 계열의 오픈웨이트 모델 실측에 따르면, 기존 저비트 양자화가 무너지는 주원인은 RoPE 회전 키의 고정 반송파다. 전체 키 에너지의 57%에서 81.7%를 토큰 내용과 무관한 이 성분이 차지하고 있었다. 해법으로 Pre-RoPE 역회전 분리, 직교 Hadamard 혼합, $E_8$ 구면 격자, 비대칭 키 우위 배분($R_K > R_V$)을 내놓았다. 여기에 v6.0과 v7.0의 이중 작업 기억 프런티어와 Gemma 4 대수적 `K=V` 결합까지 네이티브 `llama.cpp` Vulkan 커널로 구현했다.
3. 실제 `Qwen4-35B-A3B` 1M 컨텍스트의 KV 메모리를 25.00&nbsp;GiB에서 1.61–&#8288;2.59&nbsp;GiB 수준으로 줄였고, 16턴 42K 비제약 에이전트 시험의 도구 호출도 모두 통과했다. `Gemma 4 31B` 256K 컨텍스트는 24GB 소비자용 GPU 한 장으로 실행했다. 한편 깃허브 이슈에는 파이썬 캐시가 슬라이스 메모리 소유를 계산하는 방식과, 다층 LoRA에서도 KV가 변하지 않는다는 가정을 겨냥한 코드 리뷰 반론도 올라왔다.

## Post-RoPE KV 캐시 양자화가 2비트에서 무너지는 이유

컨텍스트가 길어질수록 로컬 LLM과 다중 턴 에이전트는 모델 가중치보다 KV 캐시 메모리부터 먼저 부족해진다. 예를 들어 `Qwen4-35B-A3B`를 100만 토큰(1,048,576토큰) 컨텍스트로 FP16 상태에서 실행하면 KV 캐시와 희소 인덱서만으로 25.00&nbsp;GiB VRAM이 필요하다. 이를 줄이기 위한 재학습 없는(zero-retraining) 압축은 크게 두 가지 방식으로 발전해 왔다.

첫 번째 방식은 과거 어텐션 가중치를 보고 중요도가 낮은 토큰을 버리는 토큰 제거(eviction) 기법(StreamingLLM, H2O, SnapKV)이다. 문서를 미리 압축해 두고 질문은 나중에 받는 아카이브 환경이라면 사정이 달라진다. 어떤 토큰이 나중에 쓰일지 미리 고를 방법이 없기 때문이다. 저자의 블라인드 검증(`X4`)에서 H2O와 블라인드 SnapKV는 5개 중 하나도 복원하지 못했고 StreamingLLM도 1개만 복원했다. 핵심 정보가 영구히 사라진 것이다.

두 번째 방식은 모든 토큰을 유지한 채 비트 폭만 줄이는 양자화(KIVI, `llama.cpp` 기본 `q2_0`)다. 그러나 기존 양자화기는 RoPE(Rotary Position Embedding) 회전이 적용된 뒤의 키(Post-RoPE Key)를 직교 좌표계에서 그대로 양자화한다. 가중치를 건드리지 않은 오픈웨이트 모델 세 계열의 내부 텐서를 직접 재어 보니, 전체 RoPE 키 에너지의 57.2%에서 81.7%가 토큰 내용과 무관한 성분이었다. 채널마다 고정된 정지 반송파(static carrier) $\mu_m^{\text{pre}}$다.

이 고정 편향이 토큰 순서 $t$에 따라 복소 평면에서 원 궤도를 그리며 회전($z_m^{\text{post}}(t) = e^{i\theta_m t} z_m^{\text{pre}}(t)$)하면, 실제 토큰 정보의 변동 폭보다 훨씬 큰 진폭이 양자화 구간을 차지한다. 그 결과 고주파 키의 분산이 3.61배에서 최대 8.45배까지 커지고, 2비트 이하 양자화에서는 이미 알고 있는 회전 궤적을 표현하느라 동적 범위 대부분을 소모하게 된다. 실제로 `Qwen2.5-7B-Instruct`에서 문맥이 33,083토큰까지 늘어나자[^1] KIVI 2비트 Post-RoPE는 연속 퍼플렉시티(PPL)가 20,428.17까지 치솟았고 패스키 10개 중 하나도 복원하지 못했다.

| 실측 모델 | 측정 대역 | 분산 절감 (고주파, 중주파) | 반송파 비중 |
| :--- | :--- | :--- | ---: |
| Qwen4&#8209;35B (10계층) | RoPE 0–&#8288;63 | 4.59배 (최대 8.45배), 3.01배 | 57.2% |
| Qwen2.5&#8209;7B (33K) | 고주파, 중주파 | 4.14배, 3.86배 | 72.5% |
| Qwen2.5&#8209;1.5B (28계층) | 고주파, 중주파 | 4.01배, 1.88배 | 70.6% |
| SmolLM2&#8209;1.7B (`hd=64`) | 고주파, 중주파 | 3.61배, 2.57배 | 70.8%–&#8288;81.7% |

## PhaseAttn의 다섯 가지 수학 법칙과 처리 파이프라인

PhaseAttn의 전체 압축 흐름은 회전 반송파를 분리해 비대칭 격자로 압축한 뒤, v6.0–&#8288;v7.0에서 더한 이중 작업 기억 프런티어와 온라인 결합으로 이어진다. 아래 그림이 이 전체 실행 흐름을 보여 주고, 이어지는 다섯 항목은 그중 핵심 압축과 커널 최적화를 이루는 다섯 가지 법칙을 순서대로 정리한 것이다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 296" role="img" aria-label="PhaseAttn의 Pre-RoPE 역회전 분리, 평준화와 직교 혼합, 비대칭 격자 양자화, 이중 프런티어, 온라인 결합 전체 흐름도" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="pa-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="pa-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="296" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="210" height="116" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Pre-RoPE 분리</text>
  <text x="30" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">RoPE 역회전 고정 반송파</text>
  <text x="30" y="90" font-family="var(--mono)" font-size="13" fill="var(--accent)">57-82% 에너지 제거</text>
  <text x="30" y="112" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">NoPE 평균 무손실 상쇄</text>
  <line x1="226" y1="74" x2="251" y2="74" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pa-arr-ink)"/>
  <rect x="255" y="16" width="210" height="116" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="269" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">평준화와 혼합</text>
  <text x="269" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Key 스펙트럼 가중 보정</text>
  <text x="269" y="90" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Value ||W_O|| 사전 평준화</text>
  <text x="269" y="112" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">RH128 직교 등방성 변환</text>
  <line x1="465" y1="74" x2="490" y2="74" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pa-arr-acc)"/>
  <rect x="494" y="16" width="210" height="116" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="508" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">비대칭 격자</text>
  <text x="508" y="68" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">K: phase_q2 2.25b</text>
  <text x="508" y="90" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">V: phase_e8 1.125b</text>
  <text x="508" y="112" font-family="var(--sans)" font-size="13" fill="var(--ink)">QSA 보호, 지연 역변환</text>
  <path d="M 599 132 L 599 148 L 181 148 L 181 160" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pa-arr-acc)"/>
  <rect x="16" y="164" width="330" height="116" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="190" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">이중 프런티어 (v6-v7)</text>
  <text x="30" y="216" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">최근 512-1024토큰 FP16 유지 (10-20 MiB)</text>
  <text x="30" y="238" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">어텐션 질량 78.5% 무손실 보존</text>
  <text x="30" y="260" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">MMSE 키 감쇠를 계층별 게인으로 보정</text>
  <line x1="346" y1="222" x2="370" y2="222" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pa-arr-acc)"/>
  <rect x="374" y="164" width="330" height="116" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="388" y="190" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">온라인 결합</text>
  <text x="388" y="216" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">압축 아카이브와 FP16 Split-KV 병합</text>
  <text x="388" y="238" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Qwen4 1M 문맥 1.61-2.59 GiB 수용</text>
  <text x="388" y="260" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Gemma 4 31B 256K 24GB GPU 실행</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 656" role="img" aria-label="PhaseAttn KV 캐시 압축 및 실행 흐름 모바일 세로 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="pa-m-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="pa-m-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="656" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="106" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">Pre-RoPE 분리</text>
  <text x="30" y="65" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">RoPE 역회전으로 고정 반송파 분리</text>
  <text x="30" y="86" font-family="var(--mono)" font-size="15" fill="var(--accent)">57-82% 에너지 제거</text>
  <text x="30" y="107" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">NoPE 평균은 소프트맥스 무손실 상쇄</text>
  <line x1="175" y1="122" x2="175" y2="142" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pa-m-ink)"/>
  <rect x="16" y="146" width="318" height="106" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="172" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">평준화와 혼합</text>
  <text x="30" y="195" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">Key 스펙트럼 가중 보정</text>
  <text x="30" y="216" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">Value ||W_O|| 사전 평준화</text>
  <text x="30" y="237" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">RH128 직교 변환으로 등방성 분포화</text>
  <line x1="175" y1="252" x2="175" y2="272" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pa-m-acc)"/>
  <rect x="16" y="276" width="318" height="106" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="302" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">비대칭 격자</text>
  <text x="30" y="325" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)">K: phase_q2 2.25b</text>
  <text x="30" y="346" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)">V: phase_e8 1.125b</text>
  <text x="30" y="367" font-family="var(--sans)" font-size="15" fill="var(--ink)">QSA 인덱서 보호, 지연 역변환 가속</text>
  <line x1="175" y1="382" x2="175" y2="402" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pa-m-acc)"/>
  <rect x="16" y="406" width="318" height="106" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="432" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">이중 프런티어 (v6-v7)</text>
  <text x="30" y="455" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">최근 512-1024토큰 FP16 (10-20 MiB)</text>
  <text x="30" y="476" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">어텐션 질량 78.5% 무손실 보존</text>
  <text x="30" y="497" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">MMSE 키 감쇠를 계층별 게인으로 보정</text>
  <line x1="175" y1="512" x2="175" y2="532" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pa-m-acc)"/>
  <rect x="16" y="536" width="318" height="106" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="562" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">온라인 결합</text>
  <text x="30" y="585" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">압축 아카이브와 FP16 Split-KV 병합</text>
  <text x="30" y="606" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">Qwen4 1M 문맥 1.61-2.59 GiB 수용</text>
  <text x="30" y="627" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">Gemma 4 31B 256K 24GB GPU 실행</text>
</svg>
<figcaption>PhaseAttn의 전체 KV 캐시 압축 및 실행 흐름(v1.0–v7.0). 앞 세 단계의 압축과 커널 가속 법칙은 아래 1–5번 목록에서 자세히 다룬다.</figcaption>
</figure>

1. **동반 회전(co-rotating) Pre-RoPE 게이지와 NoPE 평균 제거**: 먼저 RoPE 회전을 역산해 원래 좌표계로 되돌린 뒤($z_m^{\text{pre}}(t) = e^{-i\theta_m t} z_m^{\text{post}}(t)$) 고정 반송파 $\mu_m^{\text{pre}}$를 뺀 잔차 $\delta z_m(t)$만 양자화한다(반송파 비용 0.02&nbsp;bpe 미만). `Qwen4-35B-A3B`처럼 헤드 256차원 중 64차원만 RoPE이고 192차원이 비회전(NoPE)인 구조에서는 상수 평균 $\mu_{\text{NoPE}}$를 빼서 생기는 차이 $Q_{\text{NoPE}} \cdot \mu_{\text{NoPE}}$가 소프트맥스 연산에서 완전히 상쇄된다(출력 코사인 유사도 1.00000000, KL 발산 $1.54 \times 10^{-9}$).
2. **스펙트럼 워터필링, 정적 $\|W_O\|$ 평준화, 직교 `RH128` 혼합**: 키는 $w_K = \sigma_K^{-0.25}$로 대역별 에너지를 맞추고, 값은 `o_proj.weight` 열 노름 $\|W_O[:, c]\|_2$를 미리 반영한다(실행 지연 0.0&nbsp;ms). 이어 직교 랜덤 Hadamard 변환(`RH128`)으로 채널 이상치를 전 차원에 분산시켜, 잔차 분포를 등방성 정규분포 $\mathcal{N}(0, I_d)$로 만든다.
3. **보정 데이터 없는 구면 격자 양자화와 비대칭 키 우위 법칙($R_K > R_V$)**: 등방성 정규분포 잔차에는 별도 보정 데이터셋이 필요 없다. 파이썬과 WebGPU 경로는 4차원 구면 코드북(`VQ4D-256`)과 루트 240개의 8차원 $E_8$ Gosset 격자(`E8-256`)로 1차원 스칼라 대비 각각 +0.75&nbsp;dB, +0.58&nbsp;dB 이득을 얻는다. 네이티브 `llama.cpp` Vulkan에는 공유 메모리 조회표를 쓰지 않는 GGML 포맷 세 가지를 구현했다. 키는 소프트맥스 지수 함수에 들어가 오차가 증폭되지만 값은 선형 합에 참여하므로, 키에 2.25비트(`phase_q2`)를 주고 값만 1.125비트(`phase_e8`)로 낮추는 비대칭 구성이 9.48배 압축에서도 100% 복원을 유지한다(비트를 거꾸로 배분하면 10개 중 하나도 복원하지 못한다).

| 포맷 | 비트 폭 (압축비) | 양자화 방식 | 핵심 용도 |
| :--- | ---: | :--- | :--- |
| `phase_q3` | 3.25&nbsp;bpe (4.92x) | 8단계 Lloyd&#8209;Max + LSQ | 근사 무손실, 인덱서 보호 |
| `phase_q2` | 2.25&nbsp;bpe (7.11x) | 4단계 Lloyd&#8209;Max + LSQ | 키 기본 포맷, 128K 가속 |
| `phase_e8` | 1.125&nbsp;bpe (14.22x) | 루트 240개 $E_8$ 격자 | 비대칭 값, 1비트 압축 |
| VQ4D / E8 | 2.00 / 1.00&nbsp;bpe | 4D 코드북, 8D $E_8$ 격자 | 파이썬 캐시, PhaseLoRA |

4. **지연 값 역변환(Identity A)과 Query-LUT(Identity B)**: 값의 역선형 변환을 소프트맥스 가중합 이후로 미루면 토큰 수 $T$만큼 반복하던 역변환이 헤드당 한 번으로 줄어 값 관련 연산의 99.999%가 사라진다. `Qwen4` 헤드 차원의 75%를 차지하는 NoPE 구간에서는 쿼리와 코드북의 내적 표(`48 x 256`)를 미리 계산해 토큰별 삼각함수와 고속 월시-아다마르 변환(FWHT)을 L1 캐시 조회로 바꿨다. `PhaseAttn-Flash` v2.0은 128K&nbsp;토큰 분량의 KV 캐시를 26&nbsp;MB로 줄여 Radeon 8060S의 32&nbsp;MB Infinity Cache에 들어가게 했다. 메모리 대역폭 병목이 해소되면서 FP16보다 3.32배에서 4.01배 빠르게 동작했다.

| 문맥 길이 | FP16 KV (지연) | PhaseAttn v2 (지연) | 압축 및 가속 |
| :--- | ---: | ---: | ---: |
| 32K (32,768) | 64.0&nbsp;MB (0.430&nbsp;ms) | 6.5&nbsp;MB (0.107&nbsp;ms) | 9.85배 / 4.01배 |
| 128K (131,072) | 256.0&nbsp;MB (1.555&nbsp;ms) | 26.0&nbsp;MB (0.468&nbsp;ms) | 9.85배 / 3.32배 |

5. **QSA 희소 인덱서 보호**: `Qwen4-35B-A3B`는 Gated DeltaNet 계층 30개와 QSA 전체 어텐션 계층 10개를 섞어 쓴다. 이 모델에서 128차원 희소 인덱서(`mem_idx`)를 3비트 미만으로 양자화하면 상위 64개 후보 풀의 재현율이 급락한다(`q4_0` 92.69%, `phase_q3` 87.92%, `phase_q2` 76.88%, `phase_e8` 55.84%). 이에 `llama.cpp` 패치는 인덱서를 메인 KV와 분리해 기본 `q8_0`이나 `q4_0`, `phase_q3` 수준으로 보호하고, 전체 KV VRAM의 80%를 차지하는 메인 풀만 강하게 압축한다.

## v4.0 핵심 검증: Qwen4 16턴 에이전트, PhaseLoRA 1비트 E8, 스웜 `.phasepkt`

저장소 설명이 내세우는 v4.0 릴리스에는 세 갈래의 실전 검증이 실려 있다. 모든 수치는 파이썬과 Rust가 교차 검증하는 SHA-256 봉인 영수증 JSON 파일로 저장소에 첨부돼 있다[^2].

첫째는 `Qwen4-35B-A3B-CORTEX-v2-Q4_K_M`(30.63&nbsp;GiB)을 AMD Radeon 8060S Vulkan에서 돌린 네이티브 `llama.cpp` 검증이다. 32,768토큰 WikiText-2 퍼플렉시티를 재고, 128K에서 패스키 5개를 검색하고, 1M 컨텍스트를 실제로 할당했다. 여기에 약 42,000토큰이 누적되는 **16턴 비제약 보안 사고 감사 에이전트 벤치마크**도 수행했다. 문법 강제(GBNF)를 끄고 탐욕적 디코딩(`temperature=0.0`)으로 모델 자신의 출력을 다음 턴 입력에 그대로 누적해, 앞선 오류가 뒤 턴에 계속 영향을 주도록 설계했다.

| Qwen4 구성 | 메인 BPE | 32K&nbsp;PPL | 1M VRAM | 16턴 도구, JSON, 홉 |
| :--- | ---: | ---: | ---: | :--- |
| `f16` (기본) | 16.00b (1.00x) | 6.6228 | 25.00&nbsp;GiB | 16/16, 7/7, 22/22 |
| `q4_0` | 4.50b (3.56x) | 6.6267 | 7.03&nbsp;GiB | 16/16, 7/7, 22/22 |
| `q2_0` | 2.25b (7.11x) | 7.6115 | - | 4/16 (4턴 붕괴), 0/7, 0/22 |
| `phase_q3` | 3.25b (4.92x) | 6.6291 | 5.08&nbsp;GiB | 16/16, 7/7, 22/22 |
| `phase_q2` | 2.25b (7.11x) | 6.7559 | 4.22&nbsp;GiB | 16/16, 7/7, 22/22 |
| `phase_q2/e8` | 1.69b (9.48x) | 7.0345 | 3.52&nbsp;GiB | 16/16, 7/7, 22/22 |
| `phase_e8` | 1.125b (14.22x) | 7.6585 | 2.81&nbsp;GiB | 10/16, 2/7, 3/22 |

기존 `q2_0`는 네 번째 턴(10.5K&nbsp;토큰)에서 `<tool_call>` 제어 토큰을 잃고 엉뚱한 `<invoke>`나 DeepSeek 형식의 태그를 출력했고, 없는 포트 번호까지 지어내며 무너졌다. 반면 비대칭 `phase_q2 / phase_e8`는 별도 보정 파일 없이 메인 KV를 9.48배 줄이고도 도구 호출 형식 16개, RFC-8259 JSON 페이로드 7개, 5–&#8288;15턴 전 단서를 엮는 다중 홉 추론 22개를 모두 통과했다. 128K `llama-bench` 디코드 속도(`tg64`)도 `phase_q2/e8`가 36.45&nbsp;tok/s로 FP16(33.27&nbsp;tok/s)보다 9.6%, `q4_0`(21.63&nbsp;tok/s)보다 68.5% 빨랐다.

둘째는 1비트 구간 품질 저하를 줄이는 `PhaseLoRA-E8`이다. `Qwen2.5-1.5B-Instruct`에서 전체 파라미터의 0.282%에 해당하는 `rank=16` 어댑터(17.46&nbsp;MB)를 WikiText-2 학습 분할만 써서 자기 증류로 학습했다. 걸린 시간은 4.8분(260스텝)이다. 블라인드 WikiText-2 테스트 분할에서 1.00&nbsp;bpe(물리 1.33&nbsp;bpe, 11.99배 압축) 퍼플렉시티는 무학습 `E8-256`의 12.224에서 11.039로 낮아졌다. BF16(10.626)과의 격차는 +0.412로 3.88분의 1 수준이 됐고, 2비트 KIVI(12.725)보다도 낮다. 서드파티 PEFT 어댑터(`9mark9/fin-lora-news-qwen2.5-1.5b`)를 병합하지 않고 평준화하는 경로도 구현했다. $\|W_O + \Delta W_O\|_2$를 $O(r \cdot d)$ 비용으로 직접 평준화하며, 병합 가중치 대비 오차는 $1.14 \times 10^{-4}$다.

| 방법 (Qwen2.5) | 물리 BPE | WikiText&#8209;2&nbsp;PPL | 10패스키 PPL (복원) |
| :--- | ---: | ---: | ---: |
| Base BF16 | 16.00b (1.00x) | 10.626 | 12.801 (10/10) |
| KIVI 2비트 | 2.32b (6.91x) | 12.725 | 16.550 (5/10) |
| 무학습 1비트 E8 | 1.33b (11.99x) | 12.224 | 18.235 (0/10) |
| PhaseLoRA 1비트 | 1.33b (11.99x) | 11.039 | 16.295 (1/10) |
| PhaseLoRA 1.5b | 1.83b (8.75x) | 11.135 | 13.610 (9/10) |

한편 저자도 표 주석으로 밝히듯 1.00비트 `PhaseLoRA-E8`은 언어 모델링 퍼플렉시티를 크게 개선하지만, 문자열을 정확히 되살린 패스키는 10개 중 0개에서 1개로 느는 데 그쳤다. 완전한 문자열 및 도구 인자 복원이 필요한 작업에서는 키에 최소 2.0–&#8288;2.25비트를 배정해야 한다.

셋째는 멀티에이전트 메모리 인계 포맷 `.phasepkt`다. 에이전트 A가 `phase-1.5bit-asym` 작업 기억을 피클(pickle) 없는 SHA-256 검증 바이너리로 저장하면 전송 크기가 BF16 37.88&nbsp;MB에서 4.61&nbsp;MB(8.22배 축소)로 줄어든다. 에이전트 B에는 K/V 투영 행렬을 건드리지 않은 별도의 `Q/O/MLP` 스킬 LoRA(`is_kv_invariant_lora == True`)를 적용했다. 그러자 토큰을 하나도 다시 프리필하지 않고 패킷을 읽었고, 새로 프리필했을 때와 똑같이 10개 중 9개를 복원했다(14.03&nbsp;PPL). 반대로 K/V 가중치를 수정하는 `fin-lora`는 0번 계층 값 코사인 유사도가 0.8761로 하락했다.

| 스웜 인계 구간 | 기준 KV | 패킷 크기 (압축) | 복원 속도 및 정확도 |
| :--- | ---: | ---: | :--- |
| v4.0 Qwen2.5 | 37.88&nbsp;MB | 4.61&nbsp;MB (8.22x) | 재프리필 0, 9/10 (14.03&nbsp;PPL) |
| v5/v6 Qwen4 32K | 781.20&nbsp;MB | 132.26&nbsp;MB (5.91x) | 1.65초 (8.7배), 10/10 복원 |
| v7.0 Gemma 4 16K | 2,026.17&nbsp;MB | 586.30&nbsp;MB (3.46x) | 3.76초 (9.15배), 10/10 일치 |

## 23시간 만에 v7.0까지: 이중 작업 기억, MMSE 온도 보정, Gemma 4 `K=V` 결합

자료를 갈무리한 시점의 저장소 설명은 v4.0이지만, 2026년 12월 29일부터 30일까지 23시간 사이에 v1.0부터 v7.0까지 배포되며 아키텍처가 빠르게 확장됐다. v5는 8배 무손실 컴팩트 QSA 인덱서(`PHASEATTN_COMPACT_IDX=1`)로 `Qwen4-35B` 1M 컨텍스트 VRAM을 2.45&nbsp;GiB(극한 1.125비트 1.59&nbsp;GiB)까지 낮췄으나, 긴 코딩과 수학 스크래치패드 평가(`CODE-EXEC-24` 17/24, `MATH-LOGIC-60` 53/60)에서 FP16에 뒤처졌다.

v6.0은 두 가지 발견으로 이 격차를 해소했다. 첫째는 <strong>이중 작업 기억 프런티어(Biphasic Working-Memory Frontier)</strong>로, 어텐션 질량의 78.5%가 집중되는 최근 512–&#8288;1,024토큰만 10–&#8288;20&nbsp;MiB FP16 링 버퍼에 두고 1M 압축 아카이브와 온라인 소프트맥스(`ggml_flash_attn_ext_lse`)로 합친다. 둘째는 **MMSE 키 온도 평준화 법칙**이다. 최적 MMSE 양자화기는 내적 크기를 $\mathbb{E}[q^\top \hat{k}] = (1 - \text{NMSE}_K)(q^\top k)$ 수준으로 줄인다(`phase_q3` 0.9677, `phase_q2` 0.8860, `phase_e8` 0.6804). 따라서 감쇠가 없는(1.00배) FP16 프런티어와 함께 소프트맥스 연산에 들어가면 압축 아카이브가 최대 3,000분의 1($\exp(-8.0)$)로 억제된다. 추가 비트 없이 계층별 게인(`q3` 1.0172배, `q2` 1.0630배, `e8` 1.4704배)을 곱해 주자 1.125비트 60K 롱니들 복원이 1/10에서 10/10으로 회복됐고 32K&nbsp;PPL도 0.5101 낮아졌다.

| v6.0 지표 | FP16 | v5 | v6 플래그십 | v6 1.125비트 |
| :--- | ---: | ---: | ---: | ---: |
| 1M KV+QSA VRAM | 25.00&nbsp;GiB | 2.452&nbsp;GiB | 2.594&nbsp;GiB | 1.612&nbsp;GiB |
| 1M 디코드 속도 | 40.7&nbsp;t/s | 43.1&nbsp;t/s | 44.5&nbsp;t/s | 44.0&nbsp;t/s |
| 32K WikiText&#8209;2 | 6.6390 | 6.9609 | 6.7772 | 7.1465 |
| 수학 60, 코딩 24 | 58/60, 22/24 | 53/60, 17/24 | 57/60, 22/24 | 56/60, 23/24 |
| 60K 롱니들 | 10/10 | 10/10 | 10/10 | 10/10 |

v7.0에서는 이 이중 프런티어를 모든 GQA 및 ISWA 모델로 일반화하면서 `Gemma 4 31B` 전용 **대수적 `K=V` 결합**을 추가했다. Gemma 4의 전역 어텐션 계층 10개는 384차원의 정확한 NeoX NoPE 구간에서 대수 관계($Q_{\text{nope}}^\top K_{\text{nope}} = (Q_{\text{nope}} \odot \gamma_{K,\text{nope}})^\top V_{\text{nope}}$)가 성립한다. 이를 이용해 K와 V를 640차원 단일 버퍼로 묶었고, 양자화하기 전부터 메모리를 손실 없이 1.60배 압축한다. 또 `.phasepkt`를 복원한 뒤 첫 생성 토큰부터 부분 FP16 프런티어가 작동하도록 고쳤다. 16K `K=V phase_e8` 설정에서 0/10이던 복원은 수정 뒤 10개를 모두 탐지했고, 그중 7개는 문자열까지 정확히 일치했다.

| Gemma 4 31B 지표 | FP16 | v7 플래그십 | v7 극한 |
| :--- | ---: | ---: | ---: |
| 256K KV VRAM | 21.172&nbsp;GiB (1x) | 2.020&nbsp;GiB (10.5x) | 1.166&nbsp;GiB (18.2x) |
| 총 메모리 VRAM | 38.237&nbsp;GiB (초과) | 19.085&nbsp;GiB (수용) | 18.231&nbsp;GiB (수용) |
| 블라인드 코딩 | 22/24 (611초) | 22/24 (586초) | 22/24 (591초) |
| 16K 패킷 복원 | 2,026&nbsp;MB 상당 | 10/10 (3.76초) | 7/10 일치 (3.26초) |
| 32K 디코드 속도 | 8.30&nbsp;t/s | 7.48&nbsp;t/s | 3.18&nbsp;t/s |

## 공개된 실패 가설과 커뮤니티 코드 리뷰에서 제기된 쟁점

PhaseAttn은 성공 수치뿐 아니라 실패한 가설 네 건(`X1`–`X4`)과 적용 범위를 `docs/CLAIMS_AND_SCOPE.md`에 명시한다.

| 코드 | 시도한 가설 | 실측 결과 | 실패 원인 |
| :--- | :--- | :--- | :--- |
| X1 | 헤드 간 $W_O V$ SLSC 합산 | 0/3 복원, AUROC 0.63 | 학습된 헤드가 거의 직교, 응집 0.0815, 직교 한계 1/12 |
| X2 | 9칸 국소 평균 풀링 고역 필터 | SnapKV보다 낮은 복원율 | `"749218"` 같은 다중 토큰 숫자의 인접 자릿수 상쇄 |
| X3 | 단일 패스 Logit&#8209;Lens 환각 게이트 | AUROC 0.50–&#8288;0.61 | 단순 최종 소프트맥스 엔트로피(0.8485)보다 낮은 변별력 |
| X4 | 4–&#8288;10배 질의 무관 토큰 제거 | H2O 0/5, SnapKV 0/5, StreamingLLM 1/5 | 질문 전 문서 압축 시 필요한 정보를 영구 삭제 |

아키텍처 제약도 두 가지 확인됐다. QK-Norm이 없고 `k_proj.bias`가 300 안팎까지 커지는 모델(`Qwen2.5-1.5B`)은 `llama.cpp` 기본 `q4_0` 키에서도 4,465&nbsp;PPL로 붕괴하므로 파이썬 `PhaseAttnCache`나 `q8_0` 키를 써야 한다. `hd=64` MHA 모델(`SmolLM2-1.7B`)에서는 비대칭 `phase-1.5bit-asym`(18.127&nbsp;PPL)보다 대칭 `phase-2bit`(12.075)와 `phase-1bit-e8`(12.657)이 우수했다.

깃허브 이슈에는 눈여겨볼 의견 두 건이 올라와 있다.

| 이슈 | 검증 환경 | 핵심 내용 |
| :--- | :--- | :--- |
| Issue&nbsp;#1 | 정적 코드 리뷰 | 파이썬 sink 슬라이스 버퍼 점유, 다층 LoRA 잔차 변화 반론[^3] |
| Issue&nbsp;#3 | RTX 5060 Ti x2 CUDA | 85파일 이식 오차 0, 2.40&nbsp;GiB 절약, 속도 96.5%, 4/14 재현 |

Issue&nbsp;#1은 파이썬 `cache.py`에서 `.clone()`을 빠뜨린 sink 슬라이스가 원본 버퍼를 점유할 수 있다는 점과 `nbytes()`의 논리 원소 계산 한계, 그리고 초기 계층 `o_proj`나 MLP 수정 시 잔차 $h_{l+1}$이 달라져 깊은 계층 K/V 입력이 변한다는 반론을 제기했다. 반면 Issue&nbsp;#3에서 `ClazOS`는 NVIDIA `ggml-cuda` Blackwell 이식으로 `Qwen4-35B` 128K `phase_q2/e8`에서 `q8_0` 대비 2.40&nbsp;GiB 절약과 68.05&nbsp;tok/s(96.5%), 14개 에이전트 과제 중 `q8_0`과 같은 4/14 통과를 독립 재현했다.

## 가장 흥미로운 지점

내가 가장 눈여겨본 것은 v6.0의 **MMSE 키 온도 평준화**와 깃허브 Issue&nbsp;#1의 **다층 LoRA 불변성 반론**, 이 두 가지다. 최근 수백 토큰을 FP16으로 남기는 발상은 여러 압축 캐시에서 흔히 쓰인다. 그런데 저비트 아카이브와 FP16 최근 창을 단순히 결합하면 먼 과거의 패스키 검색이 10개 중 1개로 떨어진다. 저자는 그 이유를 MMSE 내적 수축 계수($(1 - \text{NMSE}_K)$)와 소프트맥스 지수 억제로 설명해 냈고, 이 점이 눈에 띈다. 메모리를 1비트도 더 쓰지 않고 계층별 스칼라 게인 하나만 곱해 60K 검색을 10/10으로 되돌릴 수 있었던 것은, 저비트 양자화를 단순 반올림 오차에 머무르지 않고 어텐션 온도 문제로 풀어낸 덕분이다.

동시에 이곳은 23시간 만에 v1.0에서 v7.0까지 실험과 패치를 거듭한 1인 연구 저장소다. 네이티브 Vulkan과 CUDA 커널은 실측 성과를 냈지만, 정적 코드 리뷰에서 곧장 잡힐 허점도 드러났다. 파이썬 경로의 텐서 뷰 메모리 계산과 0번 계층만으로 검증한 스웜 KV 불변성 가정이 그렇다. 버전을 빠르게 늘린 PhaseAttn을 평가할 때는 두 가지를 구분해서 읽는 편이 안전하다. 하나는 SHA-256 영수증과 외부 CUDA 이식으로 확인된 네이티브 `llama.cpp` 압축 성능이다. 다른 하나는 Issue&nbsp;#1이 지적한 파이썬 캐시와 다층 LoRA 근사 재사용의 적용 범위다.

## 출처

James Jackson, 2026년 12월 29–&#8288;30일 공개 (MIT 라이선스)

- 원문 저장소: <https://github.com/jacksonjp0311-gif/phase-attn>
- 기술 논문 (Markdown): <https://github.com/jacksonjp0311-gif/phase-attn/blob/main/paper/PHASEATTN_PAPER.md>
- 주장 범위 및 실패 가설 문서: <https://github.com/jacksonjp0311-gif/phase-attn/blob/main/docs/CLAIMS_AND_SCOPE.md>
- 깃허브 이슈 #1 (파이썬 캐시 메모리 계산 및 다층 LoRA 불변성 정적 리뷰): <https://github.com/jacksonjp0311-gif/phase-attn/issues/1>
- 깃허브 이슈 #3 (`ClazOS`의 NVIDIA `ggml-cuda` Blackwell 이식 보고): <https://github.com/jacksonjp0311-gif/phase-attn/issues/3>

[^1]: 33,083토큰은 YaRN 확장 없이 `Qwen2.5-7B-Instruct`의 기본 32,768토큰 컨텍스트 한계를 315토큰 초과한 길이다. 이 지점에서는 원본 BF16도 10개 중 7개만 복원한 반면 `phase-2bit`는 10/10, `phase-1.5bit-asym`은 9/10을 기록했다.
[^2]: v4.0 시점에 7개, v7.0 기준 총 10개의 SHA&#8209;256 봉인 영수증이 `benchmarks/` 폴더에 올라와 있으며 `python -m phase_attn.receipts`와 Rust 바이너리로 무결성을 검증할 수 있다. `Qwen4`의 `+mu_V` 옵션은 WikiText&#8209;2와 무관한 507토큰에서 사전 보정한 20,608바이트 V 반송파를 쓴다. `phase_q2`에서는 PPL을 6.7707에서 6.7559로 개선했지만 `phase_q2/e8`에서는 무보정(7.0345)이 `+mu_V`(7.0677)보다 약간 나았다.
[^3]: Issue&nbsp;#1 작성자는 이 지적이 파이썬 `PhaseAttnCache` 경로와 다층 LoRA 불변성 증명에 관한 정적 코드 리뷰라고 밝혔다. 별도로 측정된 네이티브 `llama.cpp` Vulkan 메모리 할당 결과 자체를 무효화하는 것은 아니라고 명시했다.
