---
title: "Magenta RealTime 3: A Full-Duplex Live Accompaniment Model"
date: 2026-12-09T09:00:00+09:00
tags: ["음악 생성", "Google DeepMind", "오픈소스", "로컬 추론", "해석가능성"]
categories: ["모델과 연구"]
subjects: ["비전과 생성 모델"]
summary: "Google DeepMind Magenta 팀이 오픈웨이트 모델 Magenta RealTime 3(MRT3)를 공개했다. 라이브 오디오 입력에 맞춰 맥북에서 실시간으로 즉흥 반주하는 모델이다. 320 ms 선행 예측, 거리 기반 드롭아웃(DAD), Apple Silicon용 C++/MLX 스트리밍 런타임을 결합해 외부 클릭 트랙 없이 40 ms 프레임 단위로 합주한다. 내부 해석 실험에서는 입력과 출력의 박자를 따로 추적하는 시계 두 개가 86.8도 각도로 저절로 생겼다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/magenta-realtime-3/hero-app.jpg"
  alt: "연주자가 마이크에 대고 보컬 리듬을 입력하는 동안 Magenta RealTime 3 macOS 앱이 초록색 입력 파형과 보라색 드럼 반주 파형을 실시간으로 표시하는 화면"
  og_focus: "36%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/magenta-realtime-3/hero-app.jpg"
---

## 3줄 요약

1. Google DeepMind의 Magenta 팀이 2026년 12월 8일 라이브 반주용 오픈웨이트 음악 모델 Magenta RealTime 3(MRT3)를 발표했다. 이 모델은 악기 소리나 허밍, DAW 출력 같은 실시간 오디오를 들으면서 화성과 리듬 변화에 맞춰 즉흥으로 합주하며, 별도 클라우드 서버를 거치지 않고도 Apple Silicon 맥북 한 대로 바로 돌릴 수 있다.
2. 이전 세대가 스타일과 MIDI 제어에 중점을 뒀다면, MRT3는 연속 오디오 스트림을 직접 제어 신호로 쓰는 전이중(full‑duplex) 오디오‑투‑오디오 모델이다. 320 ms 뒤의 프레임을 미리 예측해 파이프라인과 오디오 입출력의 지연을 흡수한다. 거리 기반 드롭아웃(DAD) 학습 덕분에 자기 과거 연주에만 의존하지 않고 연주자 소리에 계속 반응한다.
3. 기계적 해석가능성으로 MRT3 내부를 분석한 결과, 다음 토큰 예측만으로 학습했는데도 3,072차원 잔차 스트림에 박자를 세는 2차원 원형 시계 두 개가 저절로 만들어졌다. 하나는 입력 박자를, 다른 하나는 자기 출력 박자를 추적하며, 서로 86.8도 각도로 거의 직교하기 때문에 두 박자 신호가 섞이지 않는다. 코드는 Apache 2.0, 2.3B 모델 가중치는 CC‑BY‑4.0으로 공개됐으며 macOS용 데모 앱도 함께 배포됐다.

## 연주의 몰입을 끊지 않는 실시간 모델

음악을 연주하는 즐거움은 소리를 들으면서 동시에 반응하는 몰입 상태에서 나온다. Magenta 팀은 연주자가 흐름을 끊지 않고 함께 연주할 수 있는 실시간 생성 모델을 목표로 Live Music Models 연구를 이어 왔다.

이전 세대인 Magenta RealTime 1과 2는 텍스트나 오디오 프롬프트, 또는 MIDI 입력으로 스타일을 제어했다. MRT3에 이르러서는 어떤 라이브 오디오 스트림이든 그대로 제어 신호가 된다. 연주자가 악기를 연결하거나 멜로디를 흥얼거리거나 DAW(디지털 오디오 워크스테이션) 출력을 입력하면, MRT3는 그 소리를 들으며 실시간으로 반주를 붙이거나 여러 악기 파트를 겹쳐 연주한다. 텍스트나 오디오 스타일 프롬프트와 역할(드럼, 베이스, 그 밖의 파트) 지정도 연주 도중 실시간으로 바꿀 수 있다.[^app-ui]

| 항목 | Magenta RealTime (v1) | Magenta RealTime 2 (MRT2) | Magenta RealTime 3 (MRT3) |
| --- | --- | --- | --- |
| 실시간 음악 생성 | 지원 | 지원 | 지원 |
| 제어 모달리티 | 텍스트, 오디오 프롬프트 | **MIDI**, 텍스트, 오디오 | **라이브 오디오**, 텍스트, 오디오 |
| 실행 하드웨어 | TPU, GPU | MacBook | MacBook |
| 프레임 크기 | 2초 | 40 ms | 40 ms |
| 모델 크기 | 760M / 220M | 2.4B / 230M | 2.3B |

### 아티스트와 거듭한 협업

Magenta 팀은 모델 설계 단계부터 음악가의 피드백을 직접 반영해 왔다. MRT3 개발에는 그래미 수상 바이올리니스트이자 즉흥 연주자, 작곡가인 찰스 양(Charles Yang)이 참여했다.

![Google Zeitgeist 무대에서 바이올리니스트 찰스 양이 실시간 시각화 화면 아래 Magenta 팀과 함께 Magenta RealTime 3로 라이브 공연하는 장면](https://img.seosoyoung.eiaserinnys.me/images/magenta-realtime-3/charles-zeitgeist.jpg)
*Google Zeitgeist 라이브 공연 장면. 오른쪽에서 찰스 양이 바이올린을 연주하고, 왼쪽의 Magenta 연구진 두 명이 맥북으로 MRT3를 실시간 조작한다. 출처: Magenta 공식 블로그.*

연구진은 여러 차례 합주 세션을 거치며 MRT3가 찰스 양의 바이올린 연주에 얼마나 민감하게 반응할 수 있는지 시험했다. 즉흥 연주 특유의 의외성을 살리면서도 실제 무대에 올릴 수 있는 안정성을 확보하려는 시도였다.

이 과정에서 얻은 피드백이 최종 모델 설계에 그대로 반영됐다. 초기 프로토타입은 찰스 양의 연주를 지나치게 따라 하기만 했다. 그래서 연구진은 모델이 음악적 대화를 주고받도록 학습 방향을 조정했다. 따라가기와 이끌기 사이의 균형을 찾는 과정은 [Google Zeitgeist](https://www.youtube.com/watch?v=2xl2aTaBdPA) 라이브 공연의 주제가 됐다. 무대는 즉흥 대위법 듀엣으로 시작해 겹겹의 텍스처 반주로 확장됐다.

## 전이중 오디오‑투‑오디오 아키텍처

MRT3는 **전이중(full‑duplex) 오디오‑투‑오디오 모델**이다. 반이중 방식처럼 들어오는 오디오가 끝나기를 기다렸다가 답하지 않고, 입력을 끊임없이 처리하면서 동시에 반주를 내보낸다. 입력과 박자를 맞추기 위해 현재 시점보다 320 ms 뒤의 소리를 예측한다.

기반 골격은 MRT2와 같은 완전 인과적(causal, 과거 정보만 참조하는) 아키텍처다. 연속된 오디오 파형은 초당 25개(25 Hz), 하나가 40 ms인 짧은 프레임으로 자른다. 각 프레임을 신경망 오디오 코덱 SpectroStream으로 처리해 이산 토큰인 RVQ(잔차 벡터 양자화) 토큰으로 바꾼다. 출력 생성에는 시간 단계와 토큰 깊이 단계를 분리한 계층적 시간‑깊이(hierarchical temporal‑depth) 디코더를 쓴다. 또 슬라이딩 윈도우 셀프 어텐션과 어텐션 싱크(attention sinks)를 적용해 길이 제한 없이 스트리밍을 이어 간다.

MRT3에는 연속 오디오 입력을 처리하는 인과적 조건 인코더(causal conditioning encoder)가 새로 추가됐다. 이 인코더는 들어오는 오디오 프레임마다 목표 역할 토큰(드럼이나 베이스처럼 모델에 맡길 파트를 지정하는 토큰)과 MusicCoCa 스타일 임베딩을 결합해 인코딩한다. 그 결과는 스트리밍 크로스 어텐션(streaming cross‑attention)을 통해 시간 디코더에 전달된다.[^hf-specs]

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 254" role="img" aria-label="MRT3 스트리밍 인코더-디코더 아키텍처 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arch-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arch-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="254" fill="var(--bg-2)"/>
  <text x="16" y="28" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">MRT3 스트리밍 인코더-디코더 구조 (2.3B, 25 Hz / 40 ms 프레임)</text>
  <rect x="16" y="44" width="164" height="190" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="98" y="68" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 프레임별 조건 입력</text>
  <rect x="28" y="82" width="140" height="40" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="98" y="106" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">라이브 오디오 (8 RVQ)</text>
  <rect x="28" y="130" width="140" height="40" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="98" y="154" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">MusicCoCa 스타일</text>
  <rect x="28" y="178" width="140" height="40" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="98" y="202" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">목표 역할 토큰</text>
  <line x1="180" y1="139" x2="196" y2="139" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arch-arr-ink)"/>
  <rect x="198" y="68" width="138" height="142" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="267" y="99" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">2. 인과 조건 인코더</text>
  <text x="267" y="123" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">10층, 3,072차원</text>
  <text x="267" y="155" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">프레임별 조건 결합</text>
  <text x="267" y="181" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">인과적 스트리밍 처리</text>
  <text x="384" y="86" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">스트리밍</text>
  <text x="384" y="103" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">크로스 어텐션</text>
  <rect x="432" y="44" width="150" height="190" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="507" y="68" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">3. 계층적 디코더</text>
  <rect x="446" y="84" width="122" height="58" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="507" y="106" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">시간 디코더</text>
  <text x="507" y="127" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">10층, 3,072차원</text>
  <line x1="336" y1="113" x2="444" y2="113" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arch-arr-acc)"/>
  <line x1="507" y1="142" x2="507" y2="158" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arch-arr-ink)"/>
  <rect x="446" y="160" width="122" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="507" y="182" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">깊이 디코더</text>
  <text x="507" y="203" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">6층, 1,024차원</text>
  <line x1="582" y1="139" x2="602" y2="139" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arch-arr-acc)"/>
  <rect x="604" y="68" width="100" height="142" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="654" y="108" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. 반주 출력</text>
  <text x="654" y="132" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">12 RVQ</text>
  <text x="654" y="156" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">48 kHz</text>
  <text x="654" y="180" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">스테레오</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 618" role="img" aria-label="MRT3 스트리밍 인코더-디코더 아키텍처 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arch-m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arch-m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="618" fill="var(--bg-2)"/>
  <text x="16" y="30" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">MRT3 스트리밍 구조 (2.3B, 25 Hz)</text>
  <rect x="16" y="44" width="318" height="170" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="68" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">1. 프레임별 조건 입력</text>
  <rect x="30" y="80" width="290" height="36" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="175" y="103" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">라이브 오디오 (8 RVQ)</text>
  <rect x="30" y="122" width="290" height="36" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="175" y="145" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">MusicCoCa 스타일</text>
  <rect x="30" y="164" width="290" height="36" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="175" y="187" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">목표 역할 토큰</text>
  <line x1="175" y1="214" x2="175" y2="234" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arch-m-arr-ink)"/>
  <rect x="16" y="236" width="318" height="74" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="175" y="264" text-anchor="middle" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--accent-ink)">2. 인과 조건 인코더 (10층, 3,072차원)</text>
  <text x="175" y="292" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">연속 입력과 조건을 스트리밍 인코딩</text>
  <line x1="175" y1="310" x2="175" y2="338" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arch-m-arr-acc)"/>
  <text x="186" y="330" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent)">스트리밍 크로스 어텐션</text>
  <rect x="16" y="340" width="318" height="162" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="366" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">3. 계층적 디코더</text>
  <rect x="30" y="378" width="290" height="48" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="175" y="407" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">시간 디코더 (10층, 3,072차원)</text>
  <rect x="30" y="438" width="290" height="48" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="175" y="467" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">깊이 디코더 (6층, 1,024차원)</text>
  <line x1="175" y1="502" x2="175" y2="524" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arch-m-arr-acc)"/>
  <rect x="16" y="526" width="318" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="175" y="555" text-anchor="middle" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">4. 반주 출력 (12 RVQ 토큰)</text>
  <text x="175" y="583" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">SpectroStream 디코딩 → 48 kHz 스테레오</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">출처: Hugging Face 모델 카드, Magenta 공식 블로그.</figcaption>
</figure>

## 모델 내부의 박자 추적: 86.8도로 거의 직교하는 두 개의 시계

사람이 파트너와 합주할 때는 자기 연주의 박자와 상대방의 박자를 동시에 인지하며 맞춰 간다. 인지과학과 음악학에서 동조(entrainment)라 부르는 현상이다. 그렇다면 다음 토큰 예측만으로 학습한 생성 모델에도 이렇게 상대와 맞춰 시간을 파악하는 감각이 있을까. Magenta 팀은 이를 확인하려고 기계적 해석가능성(mechanistic interpretability) 연구를 수행했다.

![MRT3의 3,072차원 잔차 스트림에서 입력 피아노 박자(빨간색, 220 BPM)와 출력 드럼 박자(파란색, 110 BPM)를 추적하는 2차원 부분공간 두 개가 86.8도 각도로 거의 직교하며 회전하는 시각화](https://img.seosoyoung.eiaserinnys.me/images/magenta-realtime-3/dyadic-beat-subspace.png)
*MRT3 잔차 스트림 내부의 이중 박자 추적 시각화(재생 1분 11초 지점). 입력 피아노가 220 BPM까지 가속하는 동안 모델의 드럼 출력은 110 BPM 하프타임으로 전환됐고, 2차원 부분공간 두 개는 86.8도 각도로 분리돼 회전한다. 출처: Magenta 공식 블로그 인터랙티브 시각화.*

분석 결과, MRT3는 자신과 파트너의 박자를 실제로 분리해 추적하고 있었다. 모델의 3,072차원 잔차 스트림(residual stream)에는 음악 박자에 맞춰 원형 궤적으로 회전하는 **2차원 부분공간 두 개**가 있었다. 박자를 세는 내부 시계 두 개인 셈이다.

- **입력 추적 부분공간(빨간색)**: 구동원은 인코더에서 오는 크로스 어텐션이며, 상대 연주자의 박자를 추적한다.
- **출력 추적 부분공간(파란색)**: 구동원은 디코더 내부의 셀프 어텐션이며, 모델 자신이 연주하는 박자를 추적한다.

실험에서는 115 BPM으로 시작해 230 BPM까지 서서히 빨라지는 피아노 연주(빨간색)에 맞춰 모델이 드럼(파란색)으로 반주하는 장면을 관측했다. 피아노 속도가 빨라지자 모델은 드럼 연주를 절반 박자인 하프타임(half‑time)으로 전환했다. 이때 모델 내부에서 자기 출력을 추적하는 파란 시계의 회전 속도는 절반(110 BPM)으로 줄어든 반면, 입력 피아노를 추적하는 빨간 시계는 빨라진 피아노 속도(220 BPM)를 그대로 따랐다.

이 두 부분공간은 **86.8도 각도로 거의 직교**한다. 이 기하 구조 덕분에 두 박자 정보는 서로 간섭하지 않고 따로 유지된다. 연구진은 박자에 고정된(beat‑locked) 어텐션 헤드를 발견했고, 화성에서도 비슷한 부분공간을 찾았다고 밝혔다.

## 실시간 합주를 가능하게 한 세 가지 핵심 기술

### 1. 320 ms 선행 예측으로 지연 흡수

전이중 실시간 오디오 시스템에서는 입력 프레임 수집, 코덱 인코딩, 모델 추론, 코덱 디코딩, 하드웨어 오디오 입출력까지 단계마다 지연이 누적된다. 따라서 모델이 방금 들은 소리에 대응하는 출력을 만들면, 디코딩된 소리는 항상 연주자보다 늦게 들린다.

![현재 시점보다 8프레임(320 ms) 이전까지의 입력 오디오에 인과적 크로스 어텐션을 적용하고 과거 출력에 인과적 셀프 어텐션을 적용해 시간 디코더와 깊이 디코더로 현재 출력을 생성하는 구조](https://img.seosoyoung.eiaserinnys.me/images/magenta-realtime-3/anticipation-offset.png)
*8프레임(320 ms) 선행 예측과 슬라이딩 윈도우 인과 어텐션 구조. 시점 $i$의 출력은 $i - 8$ 프레임까지의 입력 오디오만 참조해 생성된다. 출처: Magenta 공식 블로그 인터랙티브 도식.*

MRT3는 이 문제를 학습 단계의 **8프레임(320 ms) 인과 오프셋**으로 풀었다. 시점 $i$에서 출력 프레임 $x_i$를 생성할 때, 라이브 입력 오디오는 $i - 8$ 프레임까지만 조건으로 받도록 학습한다. 320 ms 뒤의 소리를 미리 예측하게 만들면, 피할 수 없는 관측 지연이 고정된 지연 예산(latency budget)으로 바뀐다. 외부 클릭 트랙이나 템포 클럭을 연결하지 않아도 디코딩된 반주가 입력 오디오와 위상까지 정확히 맞아 나온다.

### 2. 듣기와 연주의 균형: 거리 기반 드롭아웃

자기회귀(autoregressive) 방식의 오디오‑투‑오디오 학습에서는 모델이 정반대의 두 지름길로 빠지기 쉽다. 입력 소리를 그대로 베끼거나, 입력을 아예 무시하고 혼자 연주해 버리는 경우다.

단순 모방을 막기 위해 MRT3는 기존 반주 연구처럼 서로 겹치지 않는 악기 트랙 쌍(disjoint stem pairs)으로 학습했다. 여기에 목표 역할 토큰을 명시적으로 더해, 입력을 보완하는 파트를 만들도록 유도했다.

더 까다로운 문제는 인과적 자기회귀 모델 특유의 **노출 편향**(exposure bias)이다. 학습할 때는 교사 강요(teacher forcing) 방식에 따라 정답에 가까운 자기 과거 출력 $x_{<i}$를 그대로 입력받는다. 그런데 이 과거 출력에는 템포, 화성, 음색의 단서가 이미 강하게 들어 있다. 이 때문에 시간 디코더의 셀프 어텐션이 다음 토큰 예측을 지배하게 되고, 라이브 입력을 읽는 크로스 어텐션은 제대로 활용되지 않는다. 기존 실시간 시스템은 외부 오라클 클럭(미리 정해 둔 기준 박자 신호)을 주입하거나 자기회귀 모델링 자체를 포기하는 우회책을 썼다.

![학습 시 거리 d가 멀어질수록 과거 생성 프레임에 대한 셀프 어텐션 드롭 확률이 커지는 Distance-Aware Dropout 곡선](https://img.seosoyoung.eiaserinnys.me/images/magenta-realtime-3/dad-training.png)
*학습 중 적용되는 거리 기반 드롭아웃(DAD) 곡선. 현재 시점에서 멀리 떨어진 과거 출력 프레임일수록 셀프 어텐션 차단 확률 $\rho_\alpha(d)$가 높아지며($\alpha \in [0.85, 0.95]$), 크로스 어텐션은 차단하지 않는다. 출처: Magenta 공식 블로그 인터랙티브 도식.*

MRT3는 이런 우회책을 쓰지 않고 학습 시 두 가지 장치를 도입해 노출 편향을 직접 줄였다. 디코더 노이즈 주입과 **거리 기반 드롭아웃**(Distance‑Aware Dropout, DAD)이다. DAD는 학습하는 동안 시간 디코더의 셀프 어텐션, 곧 자기가 이미 만든 프레임을 참조하는 연결을 무작위로 끊는다. 오래된 프레임일수록 더 자주 끊는데, 거리 $d$에 따른 차단 확률은 $\rho_\alpha(d) = 1 - \alpha^d$다.[^dad-alpha] 반면 라이브 입력 오디오로 연결되는 크로스 어텐션은 전혀 건드리지 않는다. 그러면 모델은 음악적 구조를 유지하기 위해 학습 내내 입력 오디오에 의지할 수밖에 없다. 실제 추론 단계에서는 드롭아웃을 꺼 두어도, 학습 과정에서 익힌 입력 반응성이 그대로 유지된다.

### 3. 애플 실리콘 로컬 추론과 오프셋 보정 파이프라인

Apple Silicon 맥북에서 MRT3를 로컬로 실행하는 몫은 오픈소스 C++/MLX 스트리밍 런타임이 맡는다. 실시간을 유지하려면 40 ms마다 프레임 하나를 만들어 내야 한다(실시간 계수 RTF < 1). 이를 위해 세 가지 최적화 기법을 결합했다.

- **고정 크기 슬라이딩 윈도우 KV 캐시**: 연주 시간이 길어져도 메모리와 연산량이 늘어나지 않는다.
- **8비트 양자화**: 2.3B 파라미터 모델의 메모리 대역폭 부담을 줄인다.
- **단일 패스 CFG 증류(single‑pass CFG distillation)**: 원래 4회 수행해야 하는 분류기 없는 가이던스(CFG) 추론 패스를 1회로 압축한다.

실제로 돌릴 때 프레임 하나는 입력 오디오 수집, 코덱 인코딩, 모델 추론, 오디오 디코딩의 네 단계를 거친다. 이 네 단계에 320 ms 선행 예측 예산 중 **160 ms**가 든다. 나머지 **160 ms**는 마이크, 헤드폰, 오디오 인터페이스마다 달라지는 하드웨어 입출력 왕복 지연을 흡수하는 여유분이다. 사용자는 앱의 **오프셋 보정 노브**(offset calibration knob)로 자기 장비의 왕복 지연에 맞게 타이밍을 정밀하게 조정할 수 있다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 298" role="img" aria-label="MRT3 320 ms 선행 예측 지연 예산과 25 Hz 4단계 파이프라인 및 오프셋 보정 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="mrt3-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="mrt3-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="298" fill="var(--bg-2)"/>
  <text x="20" y="28" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">320 ms 선행 예측 예산 (8프레임, 프레임당 40 ms / 25 Hz)</text>
  <rect x="20" y="42" width="336" height="108" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="65" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 고정 파이프라인 4단계 (합계 160 ms)</text>
  <rect x="34" y="78" width="68" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="68" y="111" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">수집</text>
  <line x1="102" y1="107" x2="112" y2="107" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#mrt3-arr-ink)"/>
  <rect x="114" y="78" width="68" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="148" y="111" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">인코딩</text>
  <line x1="182" y1="107" x2="192" y2="107" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#mrt3-arr-ink)"/>
  <rect x="194" y="78" width="68" height="58" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="228" y="111" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">추론</text>
  <line x1="262" y1="107" x2="272" y2="107" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#mrt3-arr-acc)"/>
  <rect x="274" y="78" width="68" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="308" y="111" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">디코딩</text>
  <rect x="366" y="42" width="334" height="108" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="380" y="65" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 가변 여유 구간 (160 ms)</text>
  <rect x="380" y="78" width="160" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="460" y="99" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">오디오 I/O 왕복</text>
  <text x="460" y="121" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">마이크, 헤드폰, I/F</text>
  <line x1="540" y1="107" x2="554" y2="107" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#mrt3-arr-acc)"/>
  <rect x="556" y="78" width="130" height="58" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="621" y="99" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">오프셋 보정</text>
  <text x="621" y="121" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">위상 정밀 동기화</text>
  <rect x="20" y="168" width="680" height="112" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="34" y="191" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Apple Silicon 로컬 실시간 추론 최적화 (RTF &lt; 1 유지)</text>
  <rect x="34" y="206" width="206" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="137" y="227" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">고정 슬라이딩 KV 캐시</text>
  <text x="137" y="249" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">무제한 스트리밍 메모리 고정</text>
  <rect x="256" y="206" width="206" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="359" y="227" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">8비트 양자화</text>
  <text x="359" y="249" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">2.3B 모델 MLX 대역폭 절감</text>
  <rect x="478" y="206" width="208" height="58" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="582" y="227" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">단일 패스 CFG 증류</text>
  <text x="582" y="249" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">가이던스 4회 패스를 1회로</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 514" role="img" aria-label="MRT3 320 ms 선행 예측 지연 예산과 25 Hz 4단계 파이프라인 및 오프셋 보정 구조 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="mrt3-m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="mrt3-m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="514" fill="var(--bg-2)"/>
  <text x="16" y="30" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">320 ms 선행 예측 예산 (25 Hz)</text>
  <rect x="16" y="44" width="318" height="92" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="69" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">1. 고정 파이프라인 4단계 (합계 160 ms)</text>
  <rect x="30" y="82" width="62" height="40" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="61" y="107" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">수집</text>
  <line x1="92" y1="102" x2="104" y2="102" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#mrt3-m-arr-ink)"/>
  <rect x="106" y="82" width="62" height="40" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="137" y="107" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">인코딩</text>
  <line x1="168" y1="102" x2="180" y2="102" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#mrt3-m-arr-ink)"/>
  <rect x="182" y="82" width="62" height="40" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="213" y="107" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">추론</text>
  <line x1="244" y1="102" x2="256" y2="102" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#mrt3-m-arr-acc)"/>
  <rect x="258" y="82" width="62" height="40" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="289" y="107" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">디코딩</text>
  <rect x="16" y="152" width="318" height="152" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="177" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">2. 가변 여유 구간 (160 ms)</text>
  <rect x="30" y="190" width="290" height="38" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="175" y="214" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">오디오 I/O 왕복 지연 흡수</text>
  <line x1="175" y1="228" x2="175" y2="250" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#mrt3-m-arr-acc)"/>
  <rect x="30" y="252" width="290" height="38" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="175" y="276" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">오프셋 보정 노브로 위상 동기화</text>
  <rect x="16" y="320" width="318" height="178" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="345" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">Apple Silicon MLX 최적화 (RTF &lt; 1)</text>
  <rect x="30" y="358" width="290" height="38" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="175" y="382" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">고정 크기 슬라이딩 KV 캐시</text>
  <rect x="30" y="404" width="290" height="38" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="175" y="428" text-anchor="middle" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">8비트 양자화 (2.3B 로컬 구동)</text>
  <rect x="30" y="450" width="290" height="38" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="175" y="474" text-anchor="middle" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">단일 패스 CFG 증류 (4회 → 1회)</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">출처: Magenta 공식 블로그 내용을 바탕으로 재구성.</figcaption>
</figure>

## 다음 과제: 자유 즉흥과 곡 단위 구조 제어

자유로운 즉흥 합주도 매력적이지만, 실제 음악 작업에서는 모든 변화를 즉흥에 맡기지 않고 곡의 큰 구조를 미리 정해 두어야 할 때가 많다. Magenta 팀의 설명에 따르면, 긴 호흡의 구조는 장르마다 다르고 음악 형식을 기술하는 관례도 제각각이다. 그런 만큼 이런 사전 계획을 지원하는 일은 흥미로운 연구 과제다. 앞으로 직관적이고 확장 가능한 곡 단위 제어(song‑level controls)를 개발할 계획이다.

## 가장 흥미로운 지점

이 발표에서 내가 가장 눈여겨본 대목은 잔차 스트림에 독립된 박자 시계 두 개가 저절로 형성됐다는 실험 결과다. 외부 클릭 트랙이나 별도의 템포 추정 모듈을 넣지 않고 다음 오디오 토큰 예측만으로 학습했을 뿐이다. 그런데도 모델은 입력 피아노와 자기 드럼 출력의 박자를 86.8도로 거의 직교하는 2차원 평면 두 개에 분리해 계산했다. 피아노가 220 BPM까지 빨라질 때 드럼이 110 BPM 하프타임으로 바뀌면서도 빨간 시계가 입력 속도를 놓치지 않는 장면은, 다음 토큰 예측 모델이 합주라는 상호작용의 시간 구조를 내부 표현으로 획득할 수 있음을 드러낸다.

기술적으로는 거리 기반 드롭아웃(DAD)의 설계가 명쾌하다. 교사 강요 학습에서 자기 과거 출력의 단서가 지나치게 강해 실시간 입력을 무시하게 되는 노출 편향은, 음악에 국한되지 않고 전이중 오디오 모델 전반이 겪는 고질병이다. 외부 클럭을 억지로 붙이거나 자기회귀 방식을 포기하지 않고, 먼 과거 출력의 셀프 어텐션만 확률적으로 끊어 입력 크로스 어텐션 의존도를 높인 해법은 실시간 음성 대화 모델에도 곧바로 응용할 만하다.

## 출처

Google DeepMind Magenta Team, 「Magenta RealTime 3: A Full-Duplex Live Accompaniment Model」, 2026년 12월 8일.

- 원문: <https://magenta.withgoogle.com/magenta-realtime-3>
- 모델 가중치 (Hugging Face, CC‑BY‑4.0): <https://huggingface.co/google/magenta-realtime-3>
- 오픈소스 코드 (GitHub, Apache 2.0): <https://github.com/magenta/magenta-realtime>
- macOS 데모 앱 (`MRT3 - Hello A2A`): <https://storage.googleapis.com/magenta-rt-public/magenta-rt-apps/3.0.0/MRT3%20-%20Hello%20A2A.zip>
- Google Zeitgeist 라이브 공연 영상 (Charles Yang 협업): <https://www.youtube.com/watch?v=2xl2aTaBdPA>

[^app-ui]: 함께 배포된 macOS 앱(`MRT3 - Hello A2A`) 화면에서는 텍스트와 오디오 스타일 프롬프트, 악기 프리셋, 활성 역할(Auto, Drums, Bass, Other) 선택 버튼, 프롬프트 추종과 입력 반영 비율을 조절하는 다이얼, 밀리초 단위 오프셋 보정 도구를 확인할 수 있다.
[^hf-specs]: 공식 블로그에 연결된 [Hugging Face 모델 카드](https://huggingface.co/google/magenta-realtime-3)에 따르면 MRT3의 2.3B 트랜스포머는 10층 3,072차원 인코더, 10층 3,072차원 시간 디코더, 6층 1,024차원 깊이 디코더로 구성된다. 프레임당 입력 8개 RVQ 층과 출력 12개 RVQ 층(디코딩 후 48 kHz 스테레오)을 처리하며, 어텐션 창은 50프레임(2초), 최대 수용장은 과거 입력 40초와 과거 출력 20초다. 학습 데이터는 MRT2와 동일한 약 7만 1천 시간 분량의 스톡 음악(대부분 기악)이며, TPU 환경에서 JAX와 Sequence Layers로 학습됐다.
[^dad-alpha]: 공식 인터랙티브 도식에 따르면 학습 중 거리 $d$ 프레임 떨어진 과거 출력에 대한 드롭 확률은 $\rho_\alpha(d) = 1 - \alpha^d$로 정의되며 $\alpha \in [0.85, 0.95]$ 범위에서 운용된다. $\alpha = 0.900$일 때 1초(25프레임) 전 프레임의 드롭 확률은 약 93%에 달하고, 추론 시에는 $\alpha = 1.0$(드롭 확률 0)으로 설정된다.
