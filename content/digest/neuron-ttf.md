---
title: "Neuron.ttf: an image model in a font file"
date: 2026-12-30T01:55:00+09:00
tags: ["이미지 생성", "확산 모델", "양자화", "로컬 추론", "OpenType"]
categories: ["모델과 연구"]
subjects: ["추론 효율과 로컬 실행"]
summary: "개발자 Max Bridgland가 12.5MB 폰트 파일 Neuron.ttf를 공개했다. GPU 연산, JavaScript, WebAssembly 없이 표준 OpenType 텍스트 셰이퍼만으로 이미지를 생성한다. PyTorch로 학습한 확산 모델을 양자화해 OpenType 글리프 치환(GSUB) 룩업 테이블로 바꿨으며, 최신 Harbor 85 모델은 96×64 잠재 격자를 16단계로 디노이징해 192×128 사진풍 이미지를 약 300ms 만에 그린다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/00-cover-balloon.png"
  alt: "Neuron.ttf Harbor 85 폰트 파일이 OpenType 텍스트 셰이핑만으로 생성한 사막 위 열기구의 192×128 픽셀 이미지"
  og_focus: "51%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/00-cover-balloon.png"
---

## 3줄 요약

1. 개발자 Max Bridgland가 2026년 12월 28일 X 스레드와 GitHub 저장소에서 잠재 확산 모델 Neuron.ttf를 공개했다. 폰트 파일 하나만으로 텍스트에서 이미지를 생성하는 모델이다.
2. GPU 연산도 외부 라이브러리도 쓰지 않고, JavaScript와 WebAssembly도 필요 없다. 브라우저의 표준 OpenType 텍스트 셰이퍼(HarfBuzz)가 글리프 치환 규칙(GSUB)을 실행해 약 300ms 만에 192×128 이미지를 그린다. 웹 폰트 용량은 12.5MB다.
3. 이 폰트는 PyTorch로 학습한 소형 확산 모델을 양자화한 뒤, 가능한 입력 조합의 결정을 미리 계산해 OpenType 룩업 테이블로 컴파일한 것이다. 어휘는 85개 주제로 한정되고 구도 제약도 뚜렷하다. 대신 폰트만 내려받으면 인터넷을 끊고 JavaScript를 꺼도 그대로 동작한다.

## 합자 치환 규칙으로 신경망을 실행하는 방법

일반적인 웹 폰트는 글자 모양을 보여 주는 정적 파일로 쓰인다. 하지만 OpenType 표준에는 주변 문맥에 따라 여러 글자를 다른 글리프로 바꾸는 합자(ligature) 치환 기능이 들어 있다. 문장에 `fi`를 입력하면 두 글자를 하나로 합친 `ﬁ`로 바꾸고, 코드 편집기에서 `!=`를 치면 `≠`로 바꿔 보여 준다. 이 일을 맡는 것이 OpenType의 GSUB(Glyph Substitution) 테이블이다.

Max Bridgland는 연말 휴가 기간에 다른 개발자들이 만든 인터랙티브 폰트 실험을 접했다.[^smartfonts] 미니 게임과 자동 교정, 웹 렌더링을 폰트 파일 하나에 구현한 사례들이었다. 그는 먼저 게임을 `.ttf` 파일로 변환하는 도구를 시험해 본 뒤 한 가지 물음을 떠올렸다. 게임 로직을 글리프 치환 규칙으로 표현할 수 있다면, 신경망도 같은 방식으로 바꿔 폰트가 직접 이미지를 생성하게 만들 수 있을까.

Bridgland가 찾은 해법은 신경망의 입력 공간을 미리 모두 계산해 둘 수 있을 만큼 작게 제한하는 것이었다. 실행 시점에 부동소수점 행렬 곱셈을 하지 않고, 오프라인에서 PyTorch로 모델을 학습하고 양자화한 뒤 모델이 내리는 모든 결정을 OpenType 룩업 테이블로 컴파일해 둔다. 브라우저에는 PyTorch도 가중치 텐서도 필요 없다. 고치지 않은 표준 HarfBuzz 셰이퍼가 컴파일된 GSUB 프로그램을 그대로 실행한다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 278" role="img" aria-label="Neuron.ttf의 오프라인 OpenType 컴파일 단계와 온디바이스 텍스트 셰이핑 추론 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="278" fill="var(--bg-2)"/>
  <rect x="12" y="12" width="696" height="114" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="24" y="31" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink-2)">오프라인 학습과 컴파일 (PyTorch, 실행 시 불필요)</text>
  <rect x="24" y="42" width="204" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="64" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 확산 모델 학습</text>
  <text x="36" y="84" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">사진과 FLUX.2 교사 모델</text>
  <text x="36" y="102" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">이산 잠재 모델 훈련</text>
  <line x1="228" y1="78" x2="254" y2="78" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="258" y="42" width="204" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="270" y="64" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 양자화와 사전 계산</text>
  <text x="270" y="84" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">입력별 결정을 미리 계산</text>
  <text x="270" y="102" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">누적 확률표로 압축</text>
  <line x1="462" y1="78" x2="488" y2="78" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="492" y="42" width="204" height="72" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="504" y="64" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">3. OpenType 컴파일</text>
  <text x="504" y="84" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">GSUB 2,820개 룩업</text>
  <text x="504" y="102" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">웹 폰트 12.5MB 생성</text>
  <line x1="594" y1="126" x2="594" y2="146" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="12" y="150" width="696" height="116" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="24" y="169" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">온디바이스 추론 (표준 HarfBuzz, JS와 GPU 없음)</text>
  <rect x="24" y="180" width="204" height="74" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="202" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. 텍스트 입력과 파싱</text>
  <text x="36" y="222" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">프롬프트 + | + 노이즈 문자</text>
  <text x="36" y="240" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">rlig로 주제와 단서 해석</text>
  <line x1="228" y1="217" x2="254" y2="217" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="258" y="180" width="204" height="74" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="270" y="202" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">5. GSUB 반복 디노이징</text>
  <text x="270" y="222" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">96×64 격자 16단계 샘플링</text>
  <text x="270" y="240" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">PLAY 변수로 단계 제어</text>
  <line x1="462" y1="217" x2="488" y2="217" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="492" y="180" width="204" height="74" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="504" y="202" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">6. 컬러 글리프 출력</text>
  <text x="504" y="222" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">2×2 디코딩 (192×128)</text>
  <text x="504" y="240" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">GPOS 배치와 COLR 채색</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 620" role="img" aria-label="Neuron.ttf의 오프라인 OpenType 컴파일 단계와 온디바이스 텍스트 셰이핑 추론 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="620" fill="var(--bg-2)"/>
  <text x="16" y="28" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink-2)">오프라인 학습과 컴파일</text>
  <rect x="16" y="38" width="318" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="64" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 확산 모델 학습</text>
  <text x="28" y="88" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">사진과 FLUX.2 교사 모델로 훈련</text>
  <line x1="175" y1="106" x2="175" y2="124" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="128" width="318" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="154" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 양자화와 사전 계산</text>
  <text x="28" y="178" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">입력별 결정을 누적 확률표로 압축</text>
  <line x1="175" y1="196" x2="175" y2="214" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="218" width="318" height="68" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="244" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. OpenType 컴파일</text>
  <text x="28" y="268" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">GSUB 2,820개 룩업, 웹 폰트 12.5MB</text>
  <line x1="175" y1="286" x2="175" y2="314" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <text x="16" y="336" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent)">온디바이스 추론 (JS와 GPU 없음)</text>
  <rect x="16" y="346" width="318" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="372" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">4. 텍스트 입력과 파싱</text>
  <text x="28" y="396" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">프롬프트 + 노이즈, rlig 주제 해석</text>
  <line x1="175" y1="414" x2="175" y2="432" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="436" width="318" height="68" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="462" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">5. GSUB 반복 디노이징</text>
  <text x="28" y="486" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">HarfBuzz가 96×64 격자 16단계 실행</text>
  <line x1="175" y1="504" x2="175" y2="522" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="526" width="318" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="552" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">6. 컬러 글리프 출력</text>
  <text x="28" y="576" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">2×2 디코딩(192×128), GPOS와 COLR</text>
</svg>
<figcaption>Neuron.ttf(Harbor 85 기준)의 오프라인 OpenType 컴파일 과정과 표준 텍스트 셰이퍼 기반 온디바이스 추론 흐름.</figcaption>
</figure>

폰트에는 난수 생성기가 없어서, 노이즈를 입력에 직접 넣어 준다. 프롬프트와 구분자(`|`) 뒤에 무작위 문자열(노이즈 테이프)을 이어 붙여 하나의 텍스트 런(text run)으로 전달한다. 문자열과 단계 값이 같으면 항상 같은 이미지가 나온다.

내부 처리는 네 단계로 이어진다. 첫째, 필수 합자 룩업(`rlig`)이 프롬프트 단어를 인식해 주제와 단서, 색상, 배경 등을 파악한다. 둘째, 컴파일된 GSUB 규칙이 현재 상태와 인접 셀의 정보를 읽고 사전 계산된 누적 확률표에서 다음 상태를 뽑아 반복 디노이징을 진행한다. 셋째, 가변 폰트 테이블(`fvar`)의 `PLAY` 파라미터가 노이즈만 있는 0단계에서 완성 단계까지 가운데 몇 스텝을 실행할지 정한다. 넷째, 정사각형 외곽선(`glyf`) 하나를 복제해 `GPOS` 테이블로 각 좌표에 배치하고 `COLR`과 `CPAL` 컬러 폰트 테이블로 색을 입힌다. 폰트 내부에 미리 그려 둔 PNG나 SVG, 프레임 아틀라스는 없다.

웹 데모 페이지의 JavaScript는 무작위 노이즈 문자열을 준비하고 재생 버튼을 제어하는 편집기 역할만 맡는다. 픽셀 색상은 JavaScript가 계산하지 않는다. 함께 공개된 `proof.html`은 JavaScript를 끄고 인터넷을 끊은 채 열어도 HTML과 CSS만으로 이미지를 그려 낸다.

## 이모지 조합에서 사진풍 Harbor 85까지

첫 시도는 단순한 조합 방식이었다. Microsoft Fluent Emoji 기반 아트워크에 학습된 공간 표현과 객체 배치 규칙을 결합했는데, `a blue toad driving a car` 같은 문장을 넣으면 그럴듯한 장면이 나왔다. Bridgland는 여기에 만족하지 않고 본격적인 확산 모델을 폰트 내부에 구현하기로 했다. 노이즈에서 시작해 학습된 확률 분포에 따라 반복 디노이징하며, 시드마다 다른 이미지를 만드는 모델이다.

![노을 지는 산 배경의 도로 위 빨간 오픈카를 운전하는 파란 두꺼비 픽셀아트](https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/01-early-blue-toad.png)
*초기 이모지 기반 아트워크와 공간 규칙으로 `a blue toad driving a car`를 생성한 실험 결과.*

그다음으로 나온 XL, Ultra, Max 에디션은 픽셀 공간에서 직접 확산 샘플링을 수행한다. 세 에디션 모두 16가지 픽셀 상태와 16단계 역확산을 쓰고, 조건부 확률표는 131만 720행이다. 가장 큰 Max 에디션은 144×96 격자를 쓰며, 노이즈 문자 27,648개를 받아 텍스트 셰이핑만으로 이미지를 완성했다.

| 에디션 | 출력 해상도 | 잠재 격자 | 역확산 단계 | 노이즈 문자 수 | 성격 |
| --- | ---: | ---: | ---: | ---: | --- |
| XL | 72×48 | 없음(픽셀 직접) | 16단계 | 6,912개 | 초기 픽셀 공간 확산 |
| Ultra | 96×64 | 없음(픽셀 직접) | 16단계 | 12,288개 | 초기 픽셀 공간 확산 |
| Max | 144×96 | 없음(픽셀 직접) | 16단계 | 27,648개 | 초기 픽셀 공간 확산 |
| Trail | 192×128 | 96×64 (2×2 디코딩) | 8단계 | 미기재[^trail-tape] | 잠재 확산 픽셀아트 |
| Harbor 85 | 192×128 | 96×64 (2×2 디코딩) | 16단계 | 12,296개 | 잠재 확산 사진풍 |

픽셀 공간 확산에 성공한 뒤 다음으로 시도한 방식이 잠재 공간 모델이다. 모든 픽셀을 일일이 생성하지 않고 압축된 잠재 표현부터 만든 뒤, 이를 더 높은 해상도로 디코딩하는 방식이다. 이 잠재 확산(latent diffusion)을 폰트 내부에서 구현해 나온 픽셀아트 모델 **Trail**은 96×64 잠재 코드 격자를 8단계로 샘플링한 뒤 각 지점을 2×2 컬러 블록으로 풀어 192×128 이미지를 만든다.

![다섯 가지 프롬프트가 4단계, 7단계, 8단계를 거쳐 픽셀아트로 완성되는 과정을 나열한 그리드](https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/02-trail-denoising-grid.png)
*잠재 확산 픽셀아트 모델 Trail의 생성 과정. `a toad driving a car`, `a fox driving a car`, `a robot riding a motorcycle` 등을 입력하면 역확산 4단계, 7단계, 8단계를 거치며 이미지가 완성된다.*

Bridgland는 다음으로 폰트가 사진처럼 보이는 이미지도 만들 수 있는지 시험했다. 그 결과물이 최신 공개 모델인 **Harbor 85**다. 학습에는 실제 사진 데이터셋(TensorFlow Flowers, Spawning/PD12M의 Wikimedia Commons CC0 사진)과 합성 예제를 함께 썼다. 합성 예제는 교사 모델인 Black Forest Labs `FLUX.2 [klein] 4B`를 오프라인에서 돌려 만들었다. 이를 바탕으로 공간 패턴, 이산 확산 샘플러, 컬러 디코더를 따로 학습했다. 배포되는 폰트 파일에는 FLUX 가중치가 전혀 포함되지 않는다.

![밤하늘 녹색 오로라 아래 빛나는 등대와 눈 쌓인 숲속 철길을 달리는 증기기관차의 192×128 생성 이미지](https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/03-harbor-samples.png)
*Harbor 85가 OpenType 텍스트 셰이핑만으로 생성한 192×128 사진풍 결과물 예시. 왼쪽은 오로라 아래 등대, 오른쪽은 설원 숲을 달리는 증기기관차다.*

## Harbor 85 실측 수치와 노이즈 한 글자 실험

2026년 12월 28일 기준 저장소 기술 문서(`WIDE-TRAINING.md`)에 기록된 Harbor 85의 실측 수치는 폰트 파일이 처리하는 연산 규모를 구체적으로 보여 준다.

- **파일 크기**: 압축되지 않은 원본 TTF는 42.6MB(42,646,864바이트)이며, 이 가운데 GSUB 테이블 하나만 41.8MB(41,831,864바이트)를 차지한다. 웹 배포용 WOFF2 폰트는 12.5MB(12,513,840바이트)다.
- **내부 구조**: 글리프 30,903개, OpenType 룩업 2,820개, 190개 패스(pass)로 구성된다.
- **어휘와 스타일**: 85개 주제(동물 41종과 풍경 24종은 각 16개 스타일, 나머지 20개 주제는 각 4개 스타일)와 덧붙일 수 있는 단서를 지원한다. 전체 스타일 슬롯은 1,120개, 시드 센터는 2,240개다.
- **추론 속도**: X 발표에서는 전체 이미지 생성 시간을 약 300ms로 소개했다. 다운로드, 래스터화, 브라우저 레이아웃을 빼고 로컬 HarfBuzz를 웜업 상태로 쟀을 때, 320프레임 셰이핑 시간의 중앙값은 69.8ms에서 87.4ms 사이였다.
- **브라우저 검증**: Chrome과 Firefox에서 JavaScript를 끈 상태로 픽셀 일치 검증을 통과했다.

아래 호랑이 예시에서는 드문드문한 색점이 중간 노이즈 상태를 거쳐, 윤곽과 수면 반사까지 갖춘 이미지로 완성된다.

![초기 드문드문한 점 분포에서 중간 노이즈 형태를 거쳐 물속 호랑이 얼굴이 완성되는 3단계 비교](https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/04-tiger-denoising.png)
*프롬프트 뒤에 붙인 노이즈 문자열이 수천 개의 OpenType 치환 규칙을 거치며 조금씩 디노이징돼 물속 호랑이 이미지가 되는 과정.*

시드가 달라지면 결과가 얼마나 바뀌는지도 직접 실험했다. 프롬프트와 노이즈 문자열은 그대로 두고 노이즈 영역의 **단 한 글자**만 바꿨더니, 전체 24,576픽셀(192×128) 가운데 24,442픽셀, 즉 <strong>99.45%</strong>가 달라졌다.

![노이즈 문자열의 단 한 글자만 바꿔 생성한 두 장의 레서판다 클로즈업 비교](https://img.seosoyoung.eiaserinnys.me/images/neuron-ttf/05-redpanda-seed-diff.png)
*노이즈 영역의 한 글자만 다른 두 입력으로 생성한 레서판다 이미지. 배경 색조와 얼굴 구도, 수염 묘사까지 달라졌고, 바뀐 픽셀은 전체 24,576개의 99.45%다.*

저자는 왜 이런 결과가 나오는지, 내부 메커니즘까지 저장소 문서(`WIDE-TRAINING.md`, `RESEARCH.md`)에 적어 두었다. Harbor 85에서는 첫 번째 노이즈 글자가 전역 스타일을 고르고, 네 번째 글자의 상위 비트가 보는 각도를 고른다. 따라서 이 선택에 쓰이는 값이 바뀌면 전체 구도와 색감이 크게 달라진다. 반대로 그 값을 고정하고 나머지 국소 노이즈 테이프만 바꾸면, 달라지는 픽셀 비중은 훨씬 작다.[^local-variance]

## 저자가 밝힌 한계와 동작 조건

Max Bridgland는 ML 연구자들이 가장 먼저 지적할 만한 한계를 스레드와 저장소 문서에 미리 명시했다.

1. **유한한 어휘와 구도 제약**: Harbor 85가 이해하는 어휘는 85개 주제와 제한된 단서가 전부다. 자유로운 문장을 해석하거나, 주제에 제한 없이 이미지를 합성하지는 못한다. 예컨대 `a castle`만 입력하면 32가지 시작 구도가 모두 나온다. 하지만 `a castle in snow`처럼 단서를 붙이면 시드 8개를 돌려도 실제 구도는 2종에 그친다.
2. **초기 AI 이미지 수준의 화질**: 저자 스스로 "Stable Diffusion을 대체할 수 없다"고 밝히며, 화질이 초기 AI 이미지나 예전 JPEG 압축 이미지와 비슷한 수준이라고 인정한다.
3. **엄격한 텍스트 렌더러 조건**: 데스크톱 브라우저가 필요하며, 긴 텍스트 런을 끊지 않고 필수 합자(`rlig`), 커닝, 컬러 가변 폰트를 모두 지원해야 한다. 줄바꿈, 자간 조정, 폰트 대체, 테이블 제거(stripping) 가운데 하나라도 일어나면 GSUB 프로그램이 정상 실행되지 않는다.

## 가장 흥미로운 지점

기술적 묘기 자체도 놀랍지만, 저장소를 열어 보니 검증하는 태도가 더 오래 기억에 남았다. 12.5MB 폰트 파일로 사진풍 이미지를 만들었다고 하면, 숨겨 둔 JavaScript가 있거나 노이즈를 흉내 낸 템플릿 조회일 거라고 짐작하기 쉽다. Bridgland는 긴 해명 글을 쓰지 않고 모든 모델에 `proof.html`을 기본 구성으로 포함했다. JavaScript를 끄고 오프라인에서 열어 직접 확인하는 파일이다. `RESEARCH.md`에는 전역 모드가 분산의 96.47%를 설명한다는 요인 분석 결과와 단서별 구도 중복 수치까지 기록했다.

표준 규격이 애초에 상정하지 않은 연산까지 구현했으면서도, 확산 샘플러가 기여한 몫과 미리 학습한 공간 패턴의 한계를 숫자로 따로 공개한 덕분에 이 실험은 단순한 해킹 데모가 아닌 재현 가능한 기술 기록으로 남는다.

## 출처

Max Bridgland (`@maxbridgland`), 2026년 12월 28일 발표.

- 원문 X 스레드: <https://x.com/maxbridgland/status/2137583641975029794>
- 라이브 데모 및 오프라인 키트: <https://glyphs.maxbridgland.com/>
- GitHub 저장소 (Neuron.ttf): <https://github.com/M4cs/Neuron.ttf>
- Harbor 85 학습 및 실측 기록 (`WIDE-TRAINING.md`): <https://github.com/M4cs/Neuron.ttf/blob/main/diffusion/varphoto/WIDE-TRAINING.md>
- 연구 노트 및 제거 실험 (`RESEARCH.md`): <https://github.com/M4cs/Neuron.ttf/blob/main/RESEARCH.md>

[^smartfonts]: 저자는 스레드에서 `@taylor_`의 스마트 폰트 모음 사이트(<https://taylor.fyi/smartfonts/>)를 직접 언급하며, 아이디어를 찾던 트윗에 달린 그의 답글이 없었다면 이 구상을 떠올리지 못했을 것이라고 밝혔다.
[^trail-tape]: Trail은 Harbor 85와 같은 96×64 잠재 격자를 사용하지만 8단계 역확산과 포즈 및 배치 규칙을 결합해 픽셀아트를 생성한다. 저장소에는 학습 코퍼스 없이도 192×128과 96×64 폰트를 다시 빌드할 수 있도록 값을 고정해 둔 입력 배열이 포함되어 있다.
[^local-variance]: `RESEARCH.md`에 기록된 초기 사진 모델(Lens)의 640회 요인 분석 실험에서는 전역 모드가 캡션 내 RGB 분산의 96.47%를 차지했다. 같은 모드 내 영역별 편차는 1.98%, 국소 노이즈 테이프 및 상호작용 항은 1.55%였다. 초기 프롬프트 6건을 대상으로 한 밀집 샘플링 측정에서도 국소 테이프가 바꾸는 픽셀 비중은 0.90%로 나타났다.
