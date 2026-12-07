---
title: "ProseShield Paper AI Detector & Segment Localizer"
date: 2026-12-08T06:30:00+09:00
tags: ["오픈소스", "AI 글쓰기", "로컬 추론", "MCP", "AI 탐지"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "영어 과학 논문을 단어가 아닌 문장 길이와 구문 리듬 12채널로 분석해 AI 작성 위험도와 고위험 구간을 0.11초 만에 찾아내는 오프라인 CPU 도구 ProseShield v2.2를 소개한다. 모델 구조와 길이 구간별 임계값, 실행 인터페이스를 정리한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/proseshield-paper-ai-detector/cover-architecture.png"
  alt: "ProseShield v2.2의 어휘 비의존 12채널 입력 텐서화, 팽창 시간 합성곱, 16블록 어텐션, 길이 적응형 로짓 라우팅 및 전환점 추정 구조를 정리한 3단 아키텍처 도식"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/proseshield-paper-ai-detector/cover-architecture.png"
---

## 3줄 요약

1. 중국과학원 시솽반나 열대식물원의 왕천천(Chenchen Wang)이 프리프린트(v2.6)에 실린 ProseShield v2.2 모델을 2026년 12월 MIT 라이선스의 오프라인 CPU 도구(`paper-ai-detector`)로 공개했다. 내장 가중치는 1.47 MB이며 논문 한 편을 스캔하는 데 약 0.11초가 걸린다.
2. 특정 단어 목록 없이 문장 길이와 명사 연쇄, 절을 구분하는 구두점 같은 12개 구문 리듬 채널을 1차원 합성곱과 16블록 어텐션으로 분석한다. 4개 길이 구간에 맞춘 비영어권 안전 임계값을 적용해 TOEFL 에세이 91편에서 오탐 0건을 기록했다.
3. 슬라이딩 윈도(최소 4문장, 기본 16문장, 보폭 4문장)로 원고 전체를 스캔해 고위험 구간과 저자 전환점을 찾는다. 로컬 웹 UI, JSON-RPC 2.0 Stdio MCP 서버(도구 4개), CLI 세 가지 형태로 제공한다.

## 단어 대신 문장 리듬을 읽는 12채널 구조

특정 어휘나 표현 목록에 의존하는 기존 AI 텍스트 탐지 방식에는 두 가지 취약점이 따른다. 비영어권 연구자의 정형화된 문장을 AI 작성물로 오탐하기 쉽고, 철자를 조금만 변형한 난독화 문장에도 쉽게 우회된다. `paper-ai-detector`가 내장한 ProseShield v2.2는 단어를 직접 읽지 않는 어휘 비의존(lexicon-blind) 방식을 택했다. 영어 과학 논문의 서술 문장(초록, 서론, 결과, 고찰, 결론)을 문장당 12개 수치 채널로 변환한다. 이렇게 만든 1차원 시계열 텐서(12 x L)에서 구조적 리듬만 판별한다.[^1]

| 영역 | 측정하는 문장 구조 신호 (12채널) |
|---|---|
| 문장 길이와 변화 (3) | 문장 단어 수 비율(25단어 기준), 16단어 이하 짧은 문장 여부, 직전 문장 대비 상대 길이 변화량 |
| 어휘 형태와 명사 구문 (3) | 평균 단어 글자 수(7글자 기준), 문장 내 최장 연속 명사 수식열 길이, 명사화 어미(‑tion, ‑ment 등)와 분사구문 비율 |
| 절 구조와 정보 밀도 (5) | 20단어당 절 구분 쉼표와 세미콜론 밀도, 수치와 괄호 쌍 밀도, 2글자 이상 대문자 약어 밀도, 종속 접속사 밀도, 전치사 밀도 |
| 담화 위치 (1) | 소속 섹션 내 문장의 정규화 위치(0에서 1) |

12채널 시계열은 먼저 1x1 합성곱을 거쳐 48채널이 된다. 이어서 팽창 계수(dilation)가 1, 2, 4, 8, 16인 잔차 시간 합성곱(dilated TCN) 블록 5개를 통과한다. 각 블록은 3-탭 합성곱, 마스크드 배치 정규화, GELU 활성화, 드롭아웃(0.2)으로 구성된다. 블록 5개를 합치면 최대 63문장 범위의 지역 리듬을 포착한다.

모델은 문장 단위 은닉 상태(48 x L)를 원고 길이와 관계없이 16개 등간격 담화 블록으로 분수 풀링(fractional pooling)한다. 각 블록은 가중 평균과 표준편차를 결합해 48차원 벡터로 압축한다. 이어 인접 블록 사이의 1차 차분(15개), 2차 차분(14개), 코사인 유사도(15개)를 계산해 연속성 특징을 추출한다. 블록 표현은 위치 인코딩을 더한 뒤 레이어 2개, 헤드 4개의 사전 정규화(pre-LN) 셀프 어텐션 인코더를 통과한다. 이 출력에 문장 전역 풀링과 연속성 투영 벡터를 합치면 224차원 최종 특징이 되고, 모델은 이 특징으로 문서 위험도를 산출한다.

## 길이 적응형 라우팅과 비영어권 안전 임계값

문장 수가 적은 초록이나 문단에서는 리듬 통계의 변동 폭이 커서, 긴 논문과 같은 기준으로 채점하면 오차가 커진다. 이에 따라 ProseShield v2.2는 문장 수 N에 따라 세 라우팅 구간으로 모델을 전환하는 길이 적응형 로짓 라우팅(length-adaptive routing)을 적용한다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 270" role="img" aria-label="ProseShield v2.2 문장 수 기반 3단계 라우팅과 4구간 임계값 캘리브레이션 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="ps-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="ps-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="270" fill="var(--bg-2)"/>
  <rect x="18" y="20" width="214" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="48" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">단문 분기 (4–24문장)</text>
  <text x="32" y="70" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">이산 TCN + 길이 보정 스칼라</text>
  <rect x="18" y="108" width="214" height="142" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="133" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">풀 스택 (72문장 이상)</text>
  <text x="32" y="158" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">1. 균일 격자 TCN (92.5k)</text>
  <text x="32" y="182" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">2. 스펙트럼 신경망 (16.5k)</text>
  <text x="32" y="206" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">3. 스칼라 GBDT (100트리)</text>
  <text x="32" y="232" font-family="var(--mono)" font-size="13" fill="var(--ink-2)" xml:space="preserve" style="white-space: pre">128스텝 격자 + 20 스칼라</text>
  <rect x="266" y="44" width="206" height="182" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="280" y="72" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">로짓 공간 게이트</text>
  <text x="280" y="102" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">N &lt;= 24 : 단문 로짓</text>
  <text x="280" y="130" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">25–71   : 선형 보간</text>
  <text x="280" y="152" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">w = (N - 24) / 48</text>
  <text x="280" y="182" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">N &gt;= 72 : 풀 스택 로짓</text>
  <text x="280" y="208" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">4문장 미만: 길이 부족</text>
  <rect x="506" y="44" width="196" height="182" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="520" y="72" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">길이 구간 임계값</text>
  <text x="520" y="96" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">비영어권 안전 1% / 5%</text>
  <text x="520" y="126" font-family="var(--mono)" font-size="13" fill="var(--ink)" xml:space="preserve" style="white-space: pre">4–15  : 0.794 / 0.685</text>
  <text x="520" y="152" font-family="var(--mono)" font-size="13" fill="var(--ink)" xml:space="preserve" style="white-space: pre">16–31 : 0.894 / 0.779</text>
  <text x="520" y="178" font-family="var(--mono)" font-size="13" fill="var(--ink)" xml:space="preserve" style="white-space: pre">32–63 : 0.820 / 0.640</text>
  <text x="520" y="204" font-family="var(--mono)" font-size="13" fill="var(--ink)" xml:space="preserve" style="white-space: pre">64+   : 0.593 / 0.308</text>
  <line x1="232" y1="56" x2="262" y2="96" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#ps-arr-ink)"/>
  <line x1="232" y1="179" x2="262" y2="179" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#ps-arr-ink)"/>
  <line x1="472" y1="135" x2="502" y2="135" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#ps-arr-acc)"/>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 480" role="img" aria-label="ProseShield v2.2 문장 수 기반 3단계 라우팅과 4구간 임계값 캘리브레이션 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="ps-m-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="ps-m-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="480" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="118" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 두 분기 모델</text>
  <text x="30" y="68" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">단문: 이산 TCN + 길이 보정 스칼라</text>
  <text x="30" y="94" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">장문: 균일 격자 TCN (92.5k)</text>
  <text x="30" y="118" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">+ 스펙트럼망 (16.5k) + GBDT (100)</text>
  <line x1="175" y1="134" x2="175" y2="158" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#ps-m-ink)"/>
  <rect x="16" y="162" width="318" height="126" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="188" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2. 로짓 공간 게이트</text>
  <text x="30" y="216" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">4–24문장  : 단문 로짓</text>
  <text x="30" y="244" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">25–71문장 : 선형 보간 w=(N-24)/48</text>
  <text x="30" y="272" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)" xml:space="preserve" style="white-space: pre">72+문장   : 풀 스택 로짓</text>
  <line x1="175" y1="288" x2="175" y2="312" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#ps-m-acc)"/>
  <rect x="16" y="316" width="318" height="148" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="342" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">3. 4구간 안전 임계값 (1% / 5%)</text>
  <text x="30" y="370" font-family="var(--mono)" font-size="15" fill="var(--ink)" xml:space="preserve" style="white-space: pre">4–15문장  : 0.794 / 0.685</text>
  <text x="30" y="396" font-family="var(--mono)" font-size="15" fill="var(--ink)" xml:space="preserve" style="white-space: pre">16–31문장 : 0.894 / 0.779</text>
  <text x="30" y="422" font-family="var(--mono)" font-size="15" fill="var(--ink)" xml:space="preserve" style="white-space: pre">32–63문장 : 0.820 / 0.640</text>
  <text x="30" y="448" font-family="var(--mono)" font-size="15" fill="var(--ink)" xml:space="preserve" style="white-space: pre">64+문장   : 0.593 / 0.308</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">문장 수 N에 따라 단문 모델과 3성분 풀 스택을 로짓 공간에서 전환하고, 4개 길이 구간별 1%와 5% 위양성 임계값을 적용하는 구조(<code>prose_shield_v22_router.json</code> 기준).</figcaption>
</figure>

4문장 미만은 통계적 하한에 못 미쳐 판정 불가(`INSUFFICIENT_LENGTH`)를 반환한다. 4문장에서 24문장 구간은 단문 모델을 쓴다. 이 모델은 이산 접두사 TCN 로짓과, 문장 수의 로그값으로 보정한 20개 스칼라 특징 로짓을 결합한다. 72문장 이상에서는 세 모델을 합친 풀 스택이 동작한다. 첫째는 128스텝 균일 격자로 보간한 TCN(약 9만 2,500개 파라미터)이며, 12번째 섹션 위치 채널은 교란을 막기 위해 0으로 고정한다. 둘째는 문장 공분산과 주파수 파워 스펙트럼을 읽는 스펙트럼 신경망(약 1만 6,500개 파라미터), 셋째는 20개 스칼라 특징을 쓰는 100트리 히스토그램 GBDT다. 25문장에서 71문장 사이는 두 로짓을 가중치 `w = (N - 24) / 48`로 선형 보간한다.

판정 임계값은 2023년 이전에 인간이 쓴 논문 참조군(구간당 5,952편에서 6,030편)에서 1%와 5% 위양성률(FPR) 분위수로 보정했다. 1% 임계값은 16–31문장 구간에서 0.894로 가장 높고, 64문장 이상 구간에서는 0.593으로 낮다. 비영어권 TOEFL 에세이 91편 검증에서는 1%와 5% 임계값 모두 오탐이 0건(`0/91`)이었다.

여기에 더해 6개 학문 분야마다 2023년 이전 최상위 저널의 기준 분포를 내장해, 원고가 해당 분야의 인간 문체 기준과 얼마나 다른지를 마할라노비스 거리로 계산한다.[^2] 리듬 프로필로는 문장 길이 사분위 범위(IQR), 20단어에서 32단어 사이의 중간 길이 문장 비율, 이 중간 길이 문장이 3개 연달아 이어지는 단조 구간 비율, 문단 마지막 문장이 앞선 문장의 핵심 어휘와 이어지는 비율(sink grounding), 근거와 수치 없이 끝나는 공허한 문단 결말 비율도 함께 출력한다.

## 최소 적용 윈도 분할 탐지와 저자 전환점 추정

논문 전체 중 서론이나 고찰 일부만 LLM으로 생성하거나 윤문한 경우, 문서 전체 평균 점수만으로는 해당 대목을 찾기 어렵다. ProseShield v2.2는 앞 160문장만 자르는 관행을 없애고 원고 끝까지 슬라이딩 윈도로 스캔한다. 기본 프리셋 `min_reliable`은 윈도 16문장, 보폭 4문장이다. 정밀 탐색용으로 `floor`(윈도 6문장, 보폭 2문장)와 `fine`(윈도 10문장, 보폭 3문장)이 있고, 섹션 단위로는 `section`(윈도 24문장, 보폭 6문장)이 있다. 윈도 크기는 4문장 이상이면 직접 지정할 수도 있다.

![낮은 책상 위 긴 두루마리에 그려진 문장 길이 막대 그래프를 치비 서소영이 하늘색 반투명 슬라이딩 윈도 프레임으로 훑으며 불규칙한 인간 문체 막대가 균일한 막대로 전환되는 지점을 붓끝으로 가리키는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/proseshield-paper-ai-detector/chibi-01-sliding-window.png)

스캔이 끝나면 각 문장은 자신이 속한 윈도 가운데 최대 위험 확률을 기준으로 등급을 받는다. 1% 임계값을 초과하면 빨강(`HIGH_RISK_1PCT`), 5% 임계값을 초과하면 노랑(`ELEVATED_RISK_5PCT`)으로 분류하고, 인접한 경고 문장들을 하나의 고위험 구간(span)으로 자동 병합한다. 이와 별개로 원고의 각 섹션(초록, 서론, 방법, 결과, 고찰 등)도 독립 채점한다.

혼합 문서에서 사람 글과 AI 글이 전환되는 지점은 하이브리드 방식으로 추정한다. 48문장 미만에서는 TCN 은닉 상태 시퀀스에 누적합 변화점 탐지(CUSUM)를 적용하고, 48문장 이상에서는 CUSUM 점수에 16블록 인접 L1 거리(15개 전환값)를 선형 보간해 더한다. 또한 32단계 적분 기울기(IG, integrated gradients)로 위험 점수에 가장 크게 기여한 상위 5개 문장과 가장 크게 작용한 채널을 찾고, "겹친 명사를 풀어 쓰라"나 "한정 동사를 사용하라" 같은 결정론적 수정 힌트를 붙인다.

철자 위장 탐지 모듈(`homoglyph_guard.py`)도 기본으로 함께 실행된다. 라틴 알파벳과 생김새가 같은 키릴 문자, 그리스 문자, 전각 호환 문자, 폭이 0인 문자(zero-width character)가 영단어에 섞여 있으면 난독화 경고를 출력한다. 단, 과학 논문에서 흔한 `Xτ`, `Δ¹C`, `km²`, `μm` 같은 3글자 이하 그리스 수학 기호와 위첨자 단위는 오탐을 막기 위해 예외로 처리한다.[^3]

90편 CPU 벤치마크는 2022년 이전 인간 STEM arXiv 논문 30편, Cosmopedia 합성 교과서 30편, 동일 길이 혼합 문서 30편으로 이루어졌다. 문서 전체 ROC-AUC는 0.951이었다. 인간 논문 오탐은 1%와 5% 임계값 모두 30편 중 0편이었고, 혼합 문서의 저자 전환점 추정 평균 절대 오차(MAE)는 2.73문장이었다.

| 프리셋 | 윈도 / 보폭 | 임계값 구간 | 검증 쌍 AUC | 국소화 AUC | 정밀도 / 재현율 (1%) | 정밀도 / 재현율 (5%) | 인간 비율 (1%/5%) | CPU (초/편) |
|---|---:|---|---:|---:|---|---|---:|---:|
| `floor` | 6 / 2 | 4–15 | 0.789 | 0.863 | 0.997 / 0.147 | 0.974 / 0.297 | 0.0% / 0.9% | 0.156 |
| `fine` | 10 / 3 | 4–15 | 0.829 | 0.887 | 0.980 / 0.334 | 0.946 / 0.459 | 0.7% / 2.3% | 0.119 |
| `min_reliable` (기본) | 16 / 4 | 16–31 | 0.847 | 0.901 | 0.996 / 0.246 | 0.918 / 0.435 | 0.0% / 3.1% | 0.107 |
| `section` | 24 / 6 | 16–31 | 0.862 | 0.903 | 0.969 / 0.337 | 0.924 / 0.544 | 0.0% / 1.5% | 0.106 |

저장소의 오프라인 리포트 예시 두 건 가운데 첫째는 앞 20문장이 합성 텍스트이고 뒤 20문장이 인간 arXiv 논문인 40문장 혼합 데모다. 기본 `min_reliable` 설정에서 합성 문장 20문장을 모두 적발했고, 인간 문장은 하나도 오탐하지 않았다. 둘째인 234문장 분량의 저자 프리프린트(v2.6) PDF 스캔에서는 1% 임계값을 초과한 문장이 한 건도 없었다.

## 로컬 웹 UI, MCP 서버, CLI 세 가지 실행 경로

이 도구는 Python 3.10 이상과 CPU 전용 PyTorch만으로 동작하며 외부 네트워크 통신이 없다. 시작할 때마다 `artifacts/` 폴더의 15개 파일(총 1.47 MB)을 SHA-256 해시로 검증해 무결성을 확인한다. `.pdf`, `.docx`, `.tex`, `.xml`(JATS/PMC), `.md`, `.txt` 파일과 직접 붙여넣은 영문 텍스트를 입력으로 받는다.

1. **로컬 웹 UI**: `python -B -m paper_ai_detector serve`로 `127.0.0.1:8765`에 파이썬 표준 라이브러리 기반 서버를 띄운다. 업로드 파일은 디스크에 남기지 않고 메모리에서 처리하며, 인터랙티브 SVG 위험도 그래프와 문장별 하이라이트 리더를 외부 링크 없는 단일 HTML이나 JSON 파일로 저장할 수 있다.
2. **Stdio MCP 서버**: `paper_ai_detector/mcp_server.py`는 외부 MCP SDK에 기대지 않고, 줄바꿈으로 메시지를 구분하는 JSON-RPC 2.0을 직접 구현했다. PyTorch는 첫 도구를 호출할 때까지 불러오지 않는 지연 로딩이라 콜드 핸드셰이크가 80 ms 미만이다. 글쓰기 에이전트가 바로 호출할 수 있는 도구는 4개다.
3. **CLI**: 단일 스캔(`scan`), 폴더를 재귀 탐색하는 일괄 스캔(`batch`), 웹 서버 실행(`serve`), MCP 서버 실행(`mcp`) 네 가지 하위 명령을 제공한다.

| 기능 | MCP 도구와 반환 항목 |
|---|---|
| 전체 스캔 | `scan_paper_ai_risk`: 전체 문서 위험 확률, 길이 구간 1%와 5% 임계값, 리듬 프로필, 동형 문자 검사 결과, 섹션별 점수, 저자 전환점, 상위 5개 IG 문장, 고위험 구간 목록과 HTML/JSON 저장 |
| 구간 탐색 | `localize_high_ai_segments`: 재작성이 필요한 고위험 구간만 추려 1부터 세는 문장과 문단 좌표, 발췌 원문, IG 기여 문장, 결정론적 문체 수정 힌트를 반환 |
| 수정 비교 | `compare_revision_ai_risk`: 수정 전후 원고를 동일 설정으로 비교해 위험도와 리듬 변화량, 판정(`IMPROVED`, `MIXED`, `UNCHANGED`, `REGRESSED`), 과잉 윤문 경고를 출력 |
| 일괄 스캔 | `batch_scan_papers`: 폴더 안 논문들을 CPU로 재귀 스캔해 위험도 순으로 정렬하고, `batch_summary.json`과 원하면 개별 HTML 리포트도 출력 |

현재 검증된 적용 범위는 영어 과학 논문과 설명문이며, 텍스트 레이어가 없는 이미지 스캔 PDF는 먼저 OCR을 거쳐야 한다. 도구가 계산하는 확률과 경고 구간 비율은 구조적 리듬 위험도를 나타내는 보조 지표일 뿐이며, README에서도 AI가 작성한 단어의 실제 비율이나 학술 부정행위의 단독 증거로 삼을 수 없다고 명시했다.

## 가장 흥미로운 지점

구현 코드를 확인하며 가장 눈에 띈 대목은 MCP 도구 `compare_revision_ai_risk`에 들어 있는 과잉 윤문 경고(`over_polish_warnings`)다. 경고는 세 가지 경우에 나온다. 수정 후 문장 길이 사분위 범위(IQR)가 6.0단어 미만이 되거나 1.5단어 이상 줄 때, 문단 끝 문장이 앞 문장의 핵심 어휘와 이어지지 않는 공허한 결말 비율이 늘 때, 근거 결합도가 0.05 이상 감소할 때다. 탐지 점수만 낮추려는 기계적 수정이 문체 다양성을 해치는 부작용까지 정량 지표로 걸러 내도록 검증 루프를 설계했다.

경량 설계도 눈여겨볼 만하다. 어휘 목록을 쓰지 않고 12개 구문 리듬 채널과 1.47 MB 가중치만으로 문서 전체 ROC-AUC 0.951, 비영어권 TOEFL 오탐 0/91, 편당 CPU 0.11초를 기록했다. 거대 언어 모델 기반 탐지기와 달리 GPU 서버나 API 비용이 필요 없다. 탐지 결과는 로컬 웹 UI와 에이전트용 MCP 서버로 이어져 논문 작성과 편집 워크플로우에서 바로 쓸 수 있다.

## 출처

Chenchen Wang (중국과학원 시솽반나 열대식물원 / 중국과학원대학), 2026년 12월 7일 공개 (MIT License).

- 원문 저장소: <https://github.com/chengqing198-lang/paper-ai-detector>
- 프리프린트 (v2.6): Wang, C. (2026). *How LLM writing differs from human writing: One-dimensional structural detection and the post-generative-AI shift in scientific prose*, Zenodo, <https://doi.org/10.5281/zenodo.24917410>
- 재현 데이터와 코드 아카이브 (v1.4.0): <https://doi.org/10.5281/zenodo.24918040> / <https://github.com/chengqing198-lang/scientific-prose-rhythm-replication>
- 치비 서소영 삽화 1장은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 `gpt-image-2.6-flare`로 따로 생성했다.

[^1]: 구현 코드(`rhythm_features.py`)는 단어 4개 이상인 문장만 유효 문장으로 취급한다. `et al.`, `Fig.`, `e.g.`, 소수점과 화학식(`CO2`, `H2O`)은 문장이나 토큰을 분리할 때 쪼개지 않는다.
[^2]: 지원하는 6개 학문 분야는 생태환경(`EcoEnv`), 생물의학(`BioMed`), 물리공학(`PhysEng`), 컴퓨터와 AI(`CompAI`), 지구수문(`EarthHydro`), 경제사회(`EconSoc`)다. 각 분야 기준은 분야별 404편에서 1,200편 규모의 2023년 이전 최상위 저널 논문으로 보정해 `domain_6_calibration.json`에 담았다.
[^3]: `in`, `on`, `to`, `by` 같은 2글자 일반 영단어를 그리스 문자로 위장한 경우는 예외로 인정하지 않도록 별도 차단 목록(`SHORT_ENGLISH_WORDS`)을 둔다.
