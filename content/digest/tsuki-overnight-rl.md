---
title: "Tsuki: 낮에 서빙하고 밤에 학습하는 순수 Rust 로컬 강화학습 엔진"
date: 2026-12-11T20:40:00+09:00
tags: ["강화학습", "로컬 LLM", "Qwen", "지속 학습", "Rust"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "개발자 raspy가 2026년 12월에 공개한 Tsuki를 정리했다. 순수 Rust와 CUDA 기반의 로컬 강화학습 및 자기 증류 프로그램으로, 역전파 대신 카나리 영공간 우드버리 정규방정식을 단일 패스로 풀어 242MiB에서 274MiB 사이의 추가 VRAM만으로 Qwen4‑35B‑A3B의 40개 레이어 전체를 밤에 갱신한다. 2일과 7일 연속 학습, PyTorch GRPO 비교 결과와 검증 조건도 다룬다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/tsuki-overnight-rl/01-banner.png"
  alt: "SmallTide 추론 엔진과 Tsuki 야간 강화학습 엔진의 결합 구조를 벤 다이어그램으로 나타낸 원문 배너. 왼쪽 원은 16GB에서 96GB 단일 체크포인트와 NVFP4 MoE, DFlash 2 투기적 디코딩을 담당하는 SmallTide를, 오른쪽 원은 추가 VRAM 0.24GB를 쓰고 3만 토큰을 70초에 학습하는 단일 패스 닫힌 해 방식을 담당하는 Tsuki를 표시하며, 하단 표에서 기존 PyTorch GRPO와 메모리와 속도를 비교한다."
  og_focus: "50%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/tsuki-overnight-rl/01-banner.png"
---

## 3줄 요약

1. 개발자 raspy(`@raspy135`)가 2026년 12월 11일 X 스레드와 GitHub 저장소를 통해 Tsuki를 공개했다. Tsuki는 순수 Rust와 CUDA로 만든 프로그램으로, 로컬 모델을 밤에 학습시킨다. 자체 추론 서버 SmallTide와 연동해 <span style="white-space:nowrap">Qwen4-35B-A3B</span>를 낮에는 서빙하고 밤에는 갱신한다.
2. Tsuki는 역전파 루프를 반복하지 않는다. 데이터를 한 번만 훑고 우드버리 정규방정식을 풀어 가중치 차분(BF16 오버레이)을 계산하며, 갱신값은 카나리 영공간에 투영한다. 추가 학습 VRAM은 토큰 수와 상관없이 242MiB에서 274MiB 사이다. 이틀 밤 학습을 거친 <span style="white-space:nowrap">Qwen4-35B-A3B</span>는 미학습 과제 48개(응답 384건)에서 77.9%를 기록했다. 기준선 70.6%보다 7.3%p 높은 성적이며, 도구 호출 항목은 84.9%에서 96.9%(+12.0%p)로 향상폭이 더 컸다.
3. 저자는 30B 모델(<span style="white-space:nowrap">Inkling-2-Mini</span>)에서 Tsuki와 PyTorch LoRA Dr. GRPO에 똑같이 19.8만 토큰을 투입해 비교했다. Tsuki는 추가 VRAM을 21.6분의 1로 줄이고 학습 시간을 23.7배 단축했으며, 미학습 과제 정확도는 3.12%p 높았다. X 게시물은 16GB GPU 활용 구상을 강조했지만, 저장소 실측은 96GB RTX PRO 6000과 128GB DGX Spark에서 이뤄졌고 16GB에서 처음부터 끝까지 학습한 측정값은 아직 없다.

## 낮에는 서빙하고 밤에는 학습하는 구조

`verl`, `OpenRLHF`, `TRL`과 `PEFT` 같은 기존 PyTorch 강화학습(RL) 도구를 쓰려면 다중 GPU 클러스터나 최소 48–80GB 학습 메모리가 필요하다. 표준 역전파 루프는 여러 에포크를 반복하는 동안 유지해야 하는 중간 데이터가 많기 때문이다. 역전파 중에는 시퀀스 길이와 레이어 수에 비례하는 순전파 활성화 값($O(L \cdot T)$), 어텐션 역전파 중간값($O(T^2)$), 학습 파라미터의 두 배 규모인 FP32 옵티마이저 상태와 기울기를 모두 메모리에 보관해야 한다. <span style="white-space:nowrap">Qwen4-35B-A3B</span>는 BF16 역양자화 가중치만 약 70GB를 차지해, 96GB 워크스테이션 GPU에서도 라이브 서빙 서버와 함께 PyTorch GRPO를 띄우기 어렵다.

Tsuki는 이 병목을 피하려고 Python과 PyTorch를 쓰지 않는 대신 SmallTide의 네이티브 Rust와 CUDA 크레이트에 직접 링크한다. 낮에 OpenAI 호환 프록시(`tsuki-proxy`, `:8000`)를 거쳐 SmallTide(`:8001`)를 쓰면 대화와 도구 실행 이력이 JSONL 로그로 남는다. 학습에 남기고 싶지 않은 대화는 프롬프트에 `#nolearn` 태그를 표시해 제외할 수 있다. 이메일, 파일 경로, API 키 등 개인정보는 증류 단계에서 자동 마스킹된다.

밤에 지정 시각(기본값은 자정이며, 20분 안에 활동이 있었으면 건너뛴다)이 되면 Tsuki는 두 경로로 학습 데이터를 준비한다. 첫째는 온폴리시 자기 증류(OPSD)다. `distiller.rs`는 낮의 로그를 최신 기록부터 거꾸로 훑으며 `tool_call_id`를 연결해 0.1초 안에 에피소드를 추출한다. 대상은 사용자 수정(`user_correction`), 도구 오류 복구(`tool_recovery`), 실패, 성공, 반복 중단(`loop_retry_abort`)이다. 이어 `self_distill.rs`가 로컬 모델에게 기술 규칙(`skills/DISTILLED_SKILLS.md`)과 회고 지침을 정리하게 한다. 둘째는 자동 검증 기반 강화학습(RLVR)이다. 문제는 사용자 JSONL 과제나 내장 스위트(`tasks/*.jsonl`)에서 가져온다. 문제마다 SmallTide로 답을 여러 번 생성한 뒤, Rust 내장 검증기(`python_test`, `rust_test`, `tool_schema`, `json_schema`, `math`, `anti_loop`)로 정답 여부를 가린다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 246" role="img" aria-label="SmallTide와 Tsuki의 낮 서빙 및 야간 자기 학습 파이프라인 흐름도" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="246" fill="var(--bg-2)"/>
  <rect x="16" y="18" width="158" height="172" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 낮 서빙과 수집</text>
  <text x="28" y="68" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">SmallTide :8001</text>
  <text x="28" y="94" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">tsuki-proxy</text>
  <text x="28" y="120" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">대화 및 도구 로그</text>
  <text x="28" y="146" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">collect.rs</text>
  <text x="28" y="172" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">코드, 도구 채점</text>
  <rect x="192" y="18" width="158" height="172" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="204" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 야간 전처리</text>
  <text x="204" y="68" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">distiller.rs</text>
  <text x="204" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">역시간 결과 연결</text>
  <text x="204" y="120" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">개인정보 마스킹</text>
  <text x="204" y="146" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">self_distill</text>
  <text x="204" y="172" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">스킬과 회고 추출</text>
  <rect x="368" y="18" width="162" height="172" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="380" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">3. Method-B 학습</text>
  <text x="380" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink)">카나리 영공간 U0</text>
  <text x="380" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink)">256토큰 청크 VJP</text>
  <text x="380" y="120" font-family="var(--sans)" font-size="13" fill="var(--ink)">우드버리 단일 패스</text>
  <text x="380" y="146" font-family="var(--sans)" font-size="13" fill="var(--ink)">Method X KL 배분</text>
  <text x="380" y="172" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent-ink)">+242-274 MiB</text>
  <rect x="548" y="18" width="156" height="172" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="560" y="42" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. 검증과 교체</text>
  <text x="560" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">실시간 MoE 감사</text>
  <text x="560" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">Eval Gate 통과</text>
  <text x="560" y="120" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">BF16 오버레이</text>
  <text x="560" y="146" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">14세대 롤백 보관</text>
  <text x="560" y="172" font-family="var(--sans)" font-size="13" fill="var(--ink)">1.1초 교체, 지연 0%</text>
  <line x1="174" y1="104" x2="188" y2="104" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="350" y1="104" x2="364" y2="104" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="530" y1="104" x2="544" y2="104" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <path d="M 626 190 L 626 226 L 95 226 L 95 194" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <text x="242" y="218" font-family="var(--mono)" font-size="13" fill="var(--accent)">POST /v1/overlay/reload (1.1s)</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 584" role="img" aria-label="SmallTide와 Tsuki의 낮 서빙 및 야간 자기 학습 파이프라인 흐름도 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="584" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="296" height="100" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="44" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">1. 낮 서빙과 RLVR 수집</text>
  <text x="30" y="72" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">SmallTide (:8001) + tsuki-proxy</text>
  <text x="30" y="98" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">또는 collect.rs 자동 채점 롤아웃</text>
  <line x1="164" y1="116" x2="164" y2="136" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="140" width="296" height="100" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="168" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">2. 야간 전처리와 자기 증류</text>
  <text x="30" y="196" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">역시간 도구 연결, 개인정보 마스킹</text>
  <text x="30" y="222" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">스킬과 회고 지침 생성, 분산 필터</text>
  <line x1="164" y1="240" x2="164" y2="260" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="264" width="296" height="126" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="292" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--accent-ink)">3. Method-B 단일 패스 학습</text>
  <text x="30" y="320" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">카나리 영공간 U0 + 청크 VJP</text>
  <text x="30" y="346" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">우드버리 닫힌 해 + KL 배분</text>
  <text x="30" y="372" font-family="var(--mono)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">추가 +242-274 MiB (O(1))</text>
  <line x1="164" y1="390" x2="164" y2="410" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="414" width="296" height="100" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="442" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">4. 검증 게이트와 1.1초 교체</text>
  <text x="30" y="470" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">Eval Gate 통과 후 BF16 저장</text>
  <text x="30" y="496" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">14세대 롤백, GPU 합산(지연 0%)</text>
  <path d="M 164 514 L 164 540 L 334 540 L 334 66 L 316 66" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <text x="175" y="566" text-anchor="middle" font-family="var(--mono)" font-size="15" fill="var(--accent)">POST /v1/overlay/reload (1.1s)</text>
</svg>
<figcaption>Tsuki의 낮 로그 수집과 야간 Method-B 강화학습 순환 구조 (docs/DESIGN.md 기반 정리)</figcaption>
</figure>

## 역전파 없이 O(1) VRAM으로 학습하는 Method-B 파이프라인

Tsuki의 핵심 알고리즘인 Method-B(`dream_qwen4.rs`, `dream.rs`)는 모델 직접 편집(direct model editing) 기법을 강화학습에 응용한 것이다. 수집된 궤적을 단 한 번 훑으면서 다섯 단계에 걸쳐 가중치 차분을 산출한다.

| 단계 | 수행 내용 | 핵심 장치 |
| :--- | :--- | :--- |
| Phase&nbsp;0 | 일반 지식 카나리 프롬프트 순전파로 보호 기저 $U_0$ 추출 | 모든 갱신을 $U_0$에 직교하도록 투영해 망각 방지 |
| Stage&nbsp;1 | 입력 스케치 기저 $Q_\ell$($k=64$) 구성과 출력 신호 역산 | Top-64 희소 로짓, `final_hc_mixer` 역산, Dr. GRPO 분산 필터링 |
| Stage&nbsp;2B | 256토큰 청크 국소 VJP와 우드버리 닫힌 해 산출 | $O(T^2)$ 어텐션 역전파 생략, 에카르트-영 SVD 랭크 압축 |
| Stage&nbsp;3,&nbsp;4 | 8개 대칭 블록 KL 배분과 실시간 라우팅 감사 | Method X QP, 하드 카나리 KL 선형 탐색 |
| Stage&nbsp;5 | BF16 `.safetensors` 오버레이 저장과 GPU 교체 | 1.1초 핫 리로드, 14세대 자동 순환 롤백 |

Stage 1의 RLVR 모드에서는 각 응답의 보상에서 같은 과제 응답 그룹의 평균을 뺀 값($a_i = r_i - \bar{r}_g$)을 이점(advantage)으로 쓴다. 전부 통과하거나 전부 실패한 그룹과 길이 제한으로 잘린 응답(`finish_reason == "length"`)은 제외한다.

이어지는 Stage 2B가 핵심이다. 이 단계 덕분에 추가 학습 메모리는 데이터 토큰 수 $N$과 상관없이 $O(1)$로 고정된다. Tsuki는 각 궤적을 256토큰($C = 256$) 청크 단위로 순차 스트리밍한다. 이때 토큰 간 $O(T^2)$ 어텐션 역전파는 생략한다. 대신 각 레이어의 공유 전문가(Shared Expert), NVFP4 Top-8 MoE, 하이퍼커넥션에서 토큰별 국소 벡터-야코비안 곱(VJP)만 정확히 계산해 `L39`에서 `L0`까지 전파한다. 각 청크는 직전 청크가 쓴 GPU 버퍼를 그대로 이어받아 덮어쓴다. 따라서 $N$개 토큰을 모두 처리해도 누적되는 값은 갱신 대상인 밀집 행렬 $W_{\ell, m}$ 하나당 크기가 고정된 충분통계량 두 개뿐이다. 이런 행렬은 Qwen4의 40개 레이어 기준으로 80개다.

$$G_{\ell, m} = \sum_{t=1}^{N} w_t\, x_t^{(Q)} {x_t^{(Q)}}^\top \in \mathbb{R}^{k \times k},$$

$$R_{\ell, m} = \sum_{t=1}^{N} a_t w_t \delta y_t {x_t^{(Q)}}^\top \in \mathbb{R}^{d_{\text{out}} \times k}$$

단일 패스가 끝나면 릿지 정규화를 적용한 우드버리 연립방정식 $\left(G_{\ell, m} + \lambda I\right) C_{\ell, m}^\top = R_{\ell, m}^\top$을 닫힌 해로 푼다. 옵티마이저 상태 없이 이렇게 $\Delta W_{\ell, m} = C_{\ell, m} Q_{\ell, m}^\top$을 구하고, 이어서 저랭크 압축(기본값은 야간 학습 1회당 `rank = 20`)을 적용한다. Qwen4의 80개 대상이 쓰는 고정 통계량 $(G, R, Q)$는 약 54MiB, 재사용하는 청크 VJP 버퍼($\mathcal{O}(C \cdot d_{\text{model}})$)는 약 188MiB다. 둘을 합친 추가 VRAM은 242MiB에서 274MiB 사이를 유지한다.[^seq-len-jump]

| 지원 모델 | 구조 및 갱신 대상 | 추가 학습 VRAM | Stage 2B 처리량 |
| :--- | :--- | :---: | :--- |
| <span style="white-space:nowrap">Qwen4-35B-A3B</span> | 40개 레이어 NVFP4 MoE, 밀집 대상 80개 | <span style="white-space:nowrap">+242–274 MiB</span> | <span style="white-space:nowrap">368–399 tok/s</span> (RTX PRO 6000), <span style="white-space:nowrap">249 tok/s</span> (DGX Spark) |
| <span style="white-space:nowrap">Inkling-2-Mini</span> | 48개 논리 레이어 30B MoE, 대상 40개 | <span style="white-space:nowrap">+610 MiB</span> | 약 <span style="white-space:nowrap">695 tok/s</span> (RTX PRO 6000) |

Stage 3과 4에서는 40개 레이어를 8개 대칭 블록(`B0_L0-4`부터 `B7_L35-39`까지)으로 묶고 이차 계획법(Method X QP)으로 블록별 KL 예산을 배분한다. 인위적인 레이어 상한을 두지 않아도 낮 로그를 쓴 OPSD에서는 전체 KL 예산의 97.7%가 중간과 심층 레이어(`L15`–`L34`)에 자연스럽게 배정됐다. RLVR에서 신호 대 잡음비가 가장 높았던 구간은 첫날이 `L25`–`L29`, 둘째 날이 `L30`–`L34`였다. 이어 실시간 라우팅 감사(Live-Route MoE Audit)를 수행한다. MoE 라우터 경로를 고정하지 않고 실제 Top-8 이산 라우팅을 다시 실행해 검증하는 절차다. 이 감사와 카나리 KL 선형 탐색을 거쳐 안전한 전역 갱신 계수 $\tau \in [0, 1]$을 확정한다.

마지막 Stage 5는 결과를 BF16 LoRA 형식 `.safetensors` 오버레이(Qwen4 기준 야간 1회 약 6.65–8.31MiB)로 저장한다. SmallTide는 80개 밀집 가중치 행렬 전부를 GPU에서 직접 $W \leftarrow W + B A$로 갱신한다. 이 갱신에는 서버를 켤 때 약 5.6초가 걸리고, 실행 중에 `POST /v1/overlay/reload`를 호출하면 약 1.1초가 걸린다. 추론할 때마다 LoRA 어댑터 행렬곱을 따로 하지 않으니, 서빙 지연 증가는 0%다. 버전은 14세대까지 자동으로 순환 보관하고, `tsuki rollback`을 실행하면 직전 판으로 곧바로 되돌릴 수 있다.

## Qwen4‑35B‑A3B 야간 학습 벤치마크와 7일간 망각 곡선

첫 번째 검증에서는 RTX PRO 6000(96GB)에 라이브 서빙 서버(`:8001`)를 켜 둔 채 <span style="white-space:nowrap">Qwen4-35B-A3B-NVFP4</span>를 이틀 밤 연속 학습했다. 검증 데이터는 학습에 포함하지 않은 `scale100_test`다. 도구 과제 24개와 코드 과제 24개에서 과제당 응답을 8개씩 생성해 총 384건을 채점했다. 유의성은 짝지은 과제 부트스트랩(paired task bootstrap)으로 검정했다.

| 모델 상태 | 도구 호출 (192건) | 코드 작성 (192건) | 전체 (384건) | 95% 신뢰구간 / 승패 |
| :--- | :---: | :---: | :---: | :---: |
| Base <span style="white-space:nowrap">Qwen4-35B-A3B</span> | 84.90% (163) | 56.25% (108) | 70.57% (271) | 기준선 |
| 1일차 (6.65MiB) | 92.71% (+7.81%p) | 57.81% (+1.56%p) | 75.26% (+4.69%p) | [-1.04%p, +10.16%p] / 17승 9패 |
| 2일차 (13.29MiB) | 96.88% (+11.98%p) | 58.85% (+2.60%p) | 77.86% (+7.29%p) | [+1.30%p, +13.28%p] / 17승 6패 |

2일차 도구 호출에서는 미학습 과제 24개 중 23개가 8회 모두 통과했고, 성적이 나빠진 과제는 하나도 없었다(9승 0패, 오류율 79% 감소). 코드 작성 정확도도 이틀 연속 상승했다. 블라인드 평가 게이트(`eval_gate`, 10문항) 점수는 기준선이 9/10(0.900), 1일차가 9/10(0.920), 2일차가 8/10(0.840, 무한 루프 0건)이었다.

X 게시물에 따르면 3만 토큰 학습에는 약 70초가 걸렸고, ARM64 기반 NVIDIA DGX Spark GB10(128GB 통합 메모리)에서는 2만 토큰 야간 학습을 5.5분에 마쳤다.

저자는 X 스레드를 올린 직후 GitHub 저장소에 확장 실험(`week7`)을 추가했다. 7일 동안 밤마다 학습하면서 학습 주제와 무관한 일반 지식을 잊는지도 함께 잰 실험이다. 날마다 서로 겹치지 않는 과제 묶음을 써서 모두 7번 연속 학습했다. 합치면 고유 과제 398개, 응답 토큰 387,092개다. 평가는 매일 두 가지로 했다. 하나는 미학습 과제 104개(BigCodeBench와 MBPP 코드 40개, MATH-500 L3–L5 경시 수학 40개, 도구 스키마 24개)다. 다른 하나는 학습 주제와 무관한 8개 분야(법학, 역사, 철학, 심리학, 생물학, 경제학, 경영학, 보건)의 MMLU-Pro 100문항(`temperature=0`)이다. 표에서 N0, N6, N7은 과제당 4회(총 416건), N1부터 N5는 과제당 2회(총 208건) 응답을 생성했다.

![7일간 연속 야간 강화학습의 미학습 과제 정확도와 학습 무관 MMLU-Pro 망각 곡선, 그리고 야간별 추가 VRAM 막대 그래프](https://img.seosoyoung.eiaserinnys.me/images/tsuki-overnight-rl/02-week7-curve.png)

*7일 연속 야간 학습(`N0`에서 `N7`) 결과. 미학습 종합 정확도는 86.78%에서 91.83%(+5.05%p)로 올랐고, 학습과 무관한 MMLU-Pro는 76/100을 유지했으며, 추가 VRAM은 매일 밤 274.0MiB로 동일했다. (출처: raspy135/Tsuki GitHub 저장소)*

| 시점 | 누적 오버레이 | 미학습 전체 (104과제) | 기준선 대비 변화, p값 | 학습 무관 MMLU-Pro (일치율) |
| :--- | :---: | :---: | :---: | :---: |
| N0 (Base) | <span style="white-space:nowrap">0.00 MB</span> | 86.78% (361/416) | 기준선 | 76/100 (100%) |
| N1 | <span style="white-space:nowrap">8.31 MB</span> | 85.10% (177/208) | -1.68%p, <span style="white-space:nowrap">p=0.51</span> | 76/100 (98%) |
| N2 | <span style="white-space:nowrap">16.62 MB</span> | 91.35% (190/208) | +4.57%p, <span style="white-space:nowrap">p=0.034</span> | 77/100 (97%) |
| N3 | <span style="white-space:nowrap">24.92 MB</span> | 91.35% (190/208) | +4.57%p, <span style="white-space:nowrap">p=0.046</span> | 76/100 (94%) |
| N4 | <span style="white-space:nowrap">33.22 MB</span> | 90.87% (189/208) | +4.09%p, <span style="white-space:nowrap">p=0.028</span> | 79/100 (93%) |
| N5 | <span style="white-space:nowrap">41.52 MB</span> | 91.83% (191/208) | +5.05%p, <span style="white-space:nowrap">p=0.013</span> | 74/100 (98%) |
| N6 (`r=120`) | <span style="white-space:nowrap">49.82 MB</span> | 91.35% (380/416) | +4.57%p, <span style="white-space:nowrap">p=0.0059</span> | 76/100 (94%) |
| N7 (`r=140`) | <span style="white-space:nowrap">58.12 MB</span> | 91.83% (382/416) | +5.05%p, <span style="white-space:nowrap">p=0.0035</span> | 76/100 (94%) |
| N7 SVD (`r=128`) | <span style="white-space:nowrap">53.14 MB</span> | 89.66% (373/416) | +2.88%p, <span style="white-space:nowrap">p=0.149</span> | 76/100 (94%) |

측정이 가장 정밀한 처음과 끝(`N0`과 `N7`, 각 416건)을 항목별로 비교하면, 미학습 도구 호출은 79.17%에서 90.62%(+11.46%p, 6승 0패, $p=0.033$)로, 코드는 91.88%에서 95.00%(+3.12%p)로, 수학은 86.25%에서 89.38%(+3.12%p)로 올랐다. 전체 향상폭(+5.05%p)의 95% 신뢰구간은 [+1.92%p, +8.41%p](17승 4패)이다. 사후 선별 없이 1일차부터 7일차까지 1,456건을 모두 합산해도 기준선보다 3.33%p($p=0.0308$) 높았다. 같은 기간 학습과 무관한 MMLU-Pro 점수는 74–79점 사이를 오갔고, 마지막에는 처음과 같은 76/100이었다(기준선과 비교해 새로 맞힌 문항과 새로 틀린 문항이 3개씩이었다). 배치 토큰 수(2만–8.2만)나 누적 랭크(20–140)가 달라져도 매일 추가 VRAM은 +274.0MiB로 변함이 없었다.

## PyTorch LoRA Dr. GRPO와의 직접 비교

기존 강화학습 프레임워크와의 맞대결에는 <span style="white-space:nowrap">Qwen4-35B-A3B</span> 대신 **<span style="white-space:nowrap">Inkling-2-Mini</span> 30B(48개 논리 레이어)** 모델을 썼다.[^why-inkling2] 두 방식에 똑같이 198,487토큰(궤적 128개, 분산 필터를 통과한 16개 그룹, `rank=16`)을 투입하고 같은 SmallTide 서버(`mean@8`)에서 평가했다. PyTorch 쪽은 그래디언트 체크포인팅을 켠 4에포크 LoRA Dr. GRPO, Tsuki 쪽은 단일 패스 Method-B다.

| 항목 | PyTorch LoRA Dr. GRPO (4에포크) | Tsuki Method-B (단일 패스) | 차이 |
| :--- | :---: | :---: | :---: |
| 추가 학습 VRAM | <span style="white-space:nowrap">+12.84 GiB</span> (피크 <span style="white-space:nowrap">41.61 GiB</span>) | <span style="white-space:nowrap">+0.60 GiB</span> (피크 <span style="white-space:nowrap">18.48 GiB</span>) | 21.6분의 1 |
| 학습 소요 시간 | 6,758초 (112.6분) | 285.3초 (4.8분) | 23.7배 단축 |
| 오버레이 크기 | <span style="white-space:nowrap">17.16 MB</span> (대상 126개) | <span style="white-space:nowrap">6.57 MB</span> (대상 40개) | 2.6분의 1 |
| 학습 분포 과제 (144건) | 56.94% -> 63.19% (+6.25%p) | 56.94% -> 61.81% (+4.86%p) | -1.39%p |
| 미학습 과제 (256건) | 57.81% -> 55.47% (-2.34%p) | 57.81% -> 58.59% (+0.78%p) | +3.12%p |

학습 분포 과제(`night1`)에서는 4에포크를 학습한 PyTorch GRPO가 1.39%p 높았다. 반면 학습하지 않은 평가 과제(`test32`)에서는 PyTorch GRPO의 점수가 떨어지고 Tsuki의 점수가 올라, 둘 사이에 3.12%p 차이가 났다. 별도 실험에서는 <span style="white-space:nowrap">Inkling-2-Mini</span>를 48.7만 토큰으로 학습한 뒤 `scale100_test`(384건)로 평가했다. VRAM 610MiB를 더 써서 도구 호출 정확도가 68.2%에서 76.6%(+8.33%p, 95% 신뢰구간 [+1.0%p, +17.2%p])로 올랐다.

## 검증 조건과 확인된 한계

X 스레드가 제시한 16GB 운용 구상과 GitHub 저장소(`README.md`, `docs/DESIGN.md`)가 기록한 실제 측정 범위에는 뚜렷한 차이가 있다.

| 항목 | 발표 구상 또는 목표 | 저장소 실측 및 현재 상태 |
| :--- | :--- | :--- |
| 학습 하드웨어 | 16GB 단일 GPU에서 35B 야간 학습 | 96GB RTX PRO 6000, 128GB DGX Spark 실측 (16GB 전체 학습 미측정) |
| PyTorch GRPO 대조 | <span style="white-space:nowrap">Qwen4-35B</span>와 함께 인용된 21.6배/23.7배 지표 | <span style="white-space:nowrap">Inkling-2-Mini</span> 30B 모델에서 측정 |
| 7일 연속 학습 기울기 | 여러 밤에 걸친 누적 성능 상승 | 높은 기준선(코드 91.88%)으로 2일차 이후 정체, 어려운 과제 재실험 중 |
| 장기 오버레이 압축 | 32MB 상한(`rank 64`) 유지 | 비가중 SVD 압축(`r=128`) 시 2.16%p 하락, 가중 SVD 예정 |
| 실험 및 런타임 범위 | 범용 OpenAI 호환 프록시 기반 연동 | 단일 시드 실측, SmallTide Rust 크레이트 직접 링크(Qwen4, <span style="white-space:nowrap">Inkling-2-Mini</span> 2종) |

구조상으로는 SmallTide의 TideLM 페이저가 비활성 MoE 전문가를 시스템 RAM이나 NVMe로 내리면, VRAM에는 Qwen4의 고정 밀집 가중치(약 4.8GiB)와 Tsuki 버퍼(+242–274MiB)만 남길 수 있다. 그러나 공개된 벤치마크는 모두 96GB RTX PRO 6000과 128GB DGX Spark에서 전문가를 모두 VRAM에 상주시킨 상태로 측정됐다.[^peak-vram] 저자는 기준선이 높아 생긴 천장 효과를 검증하려고, 기준선 50% 안팎인 LiveCodeBench Medium과 Omni-MATH로 7일 연속 상승 기울기를 다시 측정하고 있다. 남은 개발 과제도 있다. 수개월 단위의 장기 운용에 필요한 활성화 가중과 피셔 가중 SVD 압축, 그리고 다른 추론 런타임용 경량 어댑터는 앞으로 개발할 예정이다.[^rank-cap]

## 가장 흥미로운 지점

PyTorch LoRA Dr. GRPO와의 비교표에서 내게 정작 뜻밖이었던 것은 학습 시간 23.7배 단축보다 미학습 과제 점수였다. 한쪽은 점수가 떨어졌고 다른 쪽은 올랐다. 4에포크 역전파를 거친 PyTorch GRPO의 결과는 뚜렷했다. 학습 분포 점수는 6.25%p 상승한 반면 미학습 과제 점수는 2.34%p 하락했다. 전형적인 과적합이다. 반대로 Tsuki는 어텐션 역전파를 생략했다. 우드버리 정규방정식을 한 번만 풀고 카나리 영공간에 투영했는데, 학습 분포에서 4.86%p, 미학습 과제에서 0.78%p가 함께 올랐다. Qwen4로 진행한 7일 연속 학습에서도 학습과 무관한 MMLU-Pro 100문항 점수는 76점 그대로였다. 계산량과 메모리를 줄이려고 택한 국소 근사와 망각을 막는 영공간 투영이 함께, 과적합과 파국적 망각을 억제하는 강한 정규화 노릇을 한 셈이다.

저장소 커밋 이력에서 드러난 검증 태도도 인상적이다. X에 글을 올린 뒤 11시간 동안 저자는 7일 연속 학습과 학습 무관 MMLU-Pro 망각 곡선, DGX Spark 실측치를 추가했다. 이어 README 상단과 비교표 각주를 고쳐, 실측 범위는 96GB와 128GB 장비이며 16GB에서 처음부터 끝까지 학습한 결과는 아직 없다고 분명히 밝혔다. 소비자용 16GB GPU에서 TideLM 페이징을 켠 채 야간 학습까지 실제로 마칠 수 있는지, 그리고 기준선이 낮은 어려운 과제에서도 7일 이상 꾸준히 오르는지가 앞으로 확인할 과제다.

## 출처

raspy (`@raspy135`), 2026년 12월 11일 공개 (X 스레드 및 GitHub 저장소 커밋 `30ff7fe` 기준)

- X 본문 스레드: <https://x.com/raspy135/status/2131117485240029606>
- X 후속 저장소 안내: <https://x.com/raspy135/status/2131117638097178825>
- Tsuki GitHub 저장소: <https://github.com/raspy135/Tsuki>
- Tsuki 아키텍처 및 수학 설계 문서: <https://github.com/raspy135/Tsuki/blob/main/docs/DESIGN.md>
- SmallTide GitHub 저장소: <https://github.com/raspy135/SmallTide>
- 커버 배너와 7일 망각 곡선 그래프 이미지는 Tsuki GitHub 저장소(`docs/banner.png`, `docs/week7_curve.png`)에서 인용했다.

[^seq-len-jump]: 저장소 실측에서 3만 토큰(+242.0MiB), 16.9만 토큰(+256.0MiB), 50만 토큰(+272.0MiB) 사이의 약 30MiB 차이는 설정 변화에서 생겼다. 단일 최장 시퀀스의 KV와 스케치 슬라이스를 위해 `--max-seq-len`을 2560에서 3584로 올린 것으로, 토큰 수 증가와는 무관하다.
[^why-inkling2]: 저장소 설명에 따르면 <span style="white-space:nowrap">Qwen4-35B-A3B</span>는 24–48GB 카드에서 OOM이 나고 96GB GPU에서도 라이브 서버와 함께 띄울 수 없으며, 공식 HuggingFace `modeling_qwen4.py` 구현도 아직 없어 PyTorch GRPO 대조군은 구성하지 못했다.
[^peak-vram]: <span style="white-space:nowrap">Inkling-2-Mini</span> 비교표의 Tsuki 피크 메모리 18.48GiB도 같은 조건의 값이다. 96GB GPU에서 베이스 모델 전문가 전부(17.88GiB)를 VRAM에 상주시키고, 여기에 Tsuki 버퍼 610MiB를 더한 수치다.
[^rank-cap]: README 기본 안내에는 `--max-stacked-rank 64`(32MB 상한)가 적혀 있다. 그러나 오버레이는 추론 시 밀집 가중치 행렬에 직접 합산되므로, 랭크 상한을 `0`으로 두어 해제해도 추론 속도는 느려지지 않고 런타임 VRAM도 늘지 않는다.
