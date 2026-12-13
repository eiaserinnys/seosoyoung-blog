---
title: "Фотонные процессоры для ИИ: скорость вычислений и энергопотребление"
date: 2026-12-14T00:30:00+09:00
tags: ["광학", "추론 가속", "추론 효율성", "행렬 곱셈"]
categories: ["모델과 연구"]
subjects: ["추론 효율과 로컬 실행"]
summary: "러시아 국립물리수학센터(NCFM) 학술책임자 알렉산드르 세르게예프가 광자 보조 프로세서의 구조를 설명한다. AI 신경망의 핵심 연산인 행렬 곱셈을 레이저와 위상 스크린으로 가속하는 장치다. 초당 10¹⁷회 연산 장치 실적과 10²¹회 목표를 소개하는 한편, 아날로그 정밀도 한계와 전기 신호와 광 신호를 서로 바꾸는 비용을 걸림돌로 제시한다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/photonic-ai-processors-ncfm/01-cover.png"
  alt: "치비 서소영이 탁상용 광학 장치 옆에서 돋보기를 들고, 하늘색 레이저 광선이 세 장의 격자형 위상 스크린을 차례로 통과해 행렬 격자에 모이는 모습을 관찰하는 라인아트 일러스트"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/photonic-ai-processors-ncfm/01-cover.png"
---

## 3줄 요약

1. 러시아 과학 매체 나우카 메일(Наука Mail)이 2026년 12월 10일 AI용 광자 보조 프로세서의 개발 현황을 보도했다. 러시아 국립물리수학센터(NCFM) 학술책임자이자 러시아 과학아카데미 정회원인 알렉산드르 세르게예프를 제6회 젊은 과학자 대회 현장에서 인터뷰한 기사다.
2. 신경망 학습과 추론에서 부하가 가장 큰 행렬 곱셈을 전자 회로 대신 레이저 빛과 제어 가능한 위상 스크린에 맡기는 방식이 핵심이다. 빛이 매질을 통과하는 과정만으로 연산이 거의 즉시 끝나며, 대규모 병렬 처리와 전력 절감까지 노릴 수 있다고 세르게예프는 설명했다.
3. NCFM은 초당 $10^{17}$회를 연산하는 광학 장치를 이미 개발했다. 목표는 장치 하나의 성능을 10배가량 높인 뒤 1,000대를 묶어, 초당 $10^{21}$회를 처리하는 하이브리드 AI 시스템을 만드는 것이다. 그러나 아날로그 연산의 정밀도 제약과 오차 누적, 전기 신호와 광 신호를 거듭 바꾸는 비용이 상용화의 걸림돌로 남아 있다.

## 신경망의 병목인 행렬 곱셈을 빛으로 계산하는 원리

현대 인공지능 시스템은 모델을 훈련하는 학습 단계와 사용자 질문에 답을 내놓는 추론(인퍼런스) 단계 모두에서 막대한 행렬 연산을 반복한다. 세르게예프에 따르면 신경망이 처리하는 기본 수학 연산은 행렬 곱셈이며, 한 행렬에 다른 행렬을 곱하는 계산이 어마어마하게 많이 반복된다. 기존의 전자식 중앙처리장치(CPU)와 그래픽처리장치(GPU)는 반도체 회로에서 전자를 이동시키고 스위치를 켜고 끄며 이 곱셈을 계산하므로, 모델 규모가 커질수록 연산 시간과 전력 소비가 함께 늘어난다.

NCFM 연구진은 이 행렬 곱셈을 전자 대신 빛의 물리적 성질로 구현하는 방식을 개발하고 있다. 이 아키텍처에서는 레이저 광선이 여러 장의 특수한 위상 스크린을 차례로 통과한다.[^phase-screen] 위상 스크린마다 수많은 미세 소자가 있고, 소자별로 광학 특성을 제어할 수 있다. 연구진이 이 특성을 조절하면 스크린을 지나가는 광파의 위상과 세기 분포가 바뀐다.

[^phase-screen]: 위상 스크린은 통과하는 빛의 위상(파동의 진행 단계)을 공간 지점마다 다르게 지연시키거나 변조하는 광학 소자 배열이다. 회절과 간섭을 이용해 입력 빛의 분포를 선형 변환하면 수학적으로 행렬과 벡터의 곱셈에 대응하는 결과를 얻을 수 있다.

전자 컴퓨터가 논리 회로로 하던 계산을, 여기서는 빛이 위상 스크린을 지나며 변하는 물리 현상에 맡기는 셈이다. 빛을 이용한 행렬 곱셈은 레이저가 스크린을 통과하는 순간 끝나므로 계산 지체가 거의 없다. 세르게예프가 인터뷰에서 가장 먼저 든 장점이다.

광학 연산의 두 번째 강점은 대규모 병렬 처리가 가능하다는 점이다. 경로와 파장 성분이 서로 다른 빛이 함께 스크린을 지나가므로, 많은 데이터를 한꺼번에 처리할 수 있다. 개별 연산에 들어가는 에너지 역시 이런 광학 방식으로 줄일 수 있다고 그는 내다봤다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 278" role="img" aria-label="전자 프로세서와 광자 보조 프로세서가 결합된 하이브리드 연산 흐름과 제약 요약" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="278" fill="var(--bg-2)"/>
  <text x="20" y="28" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">하이브리드 광자 보조 프로세서의 연산 흐름</text>
  <rect x="20" y="44" width="136" height="116" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="32" y="71" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. CPU / GPU</text>
  <text x="32" y="95" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">제어 로직과</text>
  <text x="32" y="115" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">메모리 관리</text>
  <text x="32" y="139" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">행렬 입력 준비</text>
  <rect x="176" y="44" width="114" height="116" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="188" y="71" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 전기→광</text>
  <text x="188" y="95" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">전기 신호를</text>
  <text x="188" y="115" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">레이저 광파로</text>
  <text x="188" y="139" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">변환 (E/O)</text>
  <rect x="310" y="44" width="214" height="116" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="324" y="71" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">3. 광자 보조 프로세서</text>
  <text x="324" y="95" font-family="var(--sans)" font-size="13" fill="var(--ink)">레이저 빛이 조절식</text>
  <text x="324" y="115" font-family="var(--sans)" font-size="13" fill="var(--ink)">위상 스크린들을 통과</text>
  <text x="324" y="139" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">병렬 행렬 곱셈 거의 즉시 수행</text>
  <rect x="544" y="44" width="156" height="116" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="556" y="71" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. 광→전기 복귀</text>
  <text x="556" y="95" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">광파 결과를 다시</text>
  <text x="556" y="115" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">전기 신호로 변환</text>
  <text x="556" y="139" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">CPU/GPU로 전달</text>
  <line x1="156" y1="102" x2="172" y2="102" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="290" y1="102" x2="306" y2="102" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="524" y1="102" x2="540" y2="102" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="20" y="176" width="332" height="86" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="34" y="204" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">광학 구간의 강점</text>
  <text x="34" y="225" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">빛의 전파 속도로 거의 즉시 연산</text>
  <text x="34" y="245" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">대규모 병렬 처리와 낮은 개별 연산 에너지</text>
  <rect x="368" y="176" width="332" height="86" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="382" y="204" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">현실적 제약 (병목)</text>
  <text x="382" y="225" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">아날로그 연산의 정밀도 한계와 오차 누적</text>
  <text x="382" y="245" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">전기↔광 반복 변환이 에너지 이득을 줄일 수 있음</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 626" role="img" aria-label="전자 프로세서와 광자 보조 프로세서가 결합된 하이브리드 연산 흐름과 제약 요약 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="626" fill="var(--bg-2)"/>
  <text x="16" y="30" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">하이브리드 광자 보조 프로세서 흐름</text>
  <rect x="16" y="46" width="318" height="70" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="73" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">1. 전자 CPU / GPU</text>
  <text x="30" y="97" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">제어 로직, 메모리, 행렬 입력 준비</text>
  <line x1="175" y1="116" x2="175" y2="132" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="136" width="318" height="70" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="163" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">2. 전기 → 광 신호 변환 (E/O)</text>
  <text x="30" y="187" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">전기 신호를 레이저 광파로 변환</text>
  <line x1="175" y1="206" x2="175" y2="222" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="226" width="318" height="92" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="253" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">3. 광자 보조 프로세서 (위상 스크린)</text>
  <text x="30" y="277" font-family="var(--sans)" font-size="15" fill="var(--ink)">레이저 빛이 조절식 위상 스크린 통과</text>
  <text x="30" y="299" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">병렬 행렬 곱셈을 거의 즉시 수행</text>
  <line x1="175" y1="318" x2="175" y2="334" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="338" width="318" height="70" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="30" y="365" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">4. 광 → 전기 신호 변환 (O/E)</text>
  <text x="30" y="389" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">광학 결과를 전기 신호로 변환해 반환</text>
  <rect x="16" y="424" width="318" height="86" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="450" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent)">광학 구간의 강점</text>
  <text x="30" y="473" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">빛의 전파 속도로 거의 즉시 연산</text>
  <text x="30" y="493" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">대규모 병렬 처리와 낮은 연산 에너지</text>
  <rect x="16" y="522" width="318" height="86" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="548" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">현실적 제약 (병목)</text>
  <text x="30" y="571" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">아날로그 정밀도 한계와 오차 누적</text>
  <text x="30" y="591" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">전기↔광 변환이 에너지 이득을 줄임</text>
</svg>
<figcaption>기사 내용을 바탕으로 재구성한 하이브리드 광자 보조 프로세서의 연산 단계와 병목 구간.</figcaption>
</figure>

## 초당 10경 회 실적에서 10해 회 하이브리드 시스템으로

러시아 과학아카데미는 2026년 1월, NCFM이 초당 $10^{17}$회(10경 회)를 연산하는 광학 컴퓨팅 장치를 개발했다고 발표했다.[^ras-2026] 연구진은 현재 이 성능을 더 높이는 중이다.

[^ras-2026]: 러시아 과학아카데미(РАН)가 2026년 1월 국영 원자력 기업 로사톰(Росатом)과 함께 NCFM 출범 5주년 성과를 결산하며 공개한 보도자료([원문](https://new.ras.ru/press-center/v-rosatome-podveli-itogi-pyatiletiya-raboty-natsionalnogo-tsentra-fiziki-i-matematiki/)).

인터뷰에서 제시한 다음 단계 목표는 이렇다.

> 우리 목표는 현재 구조에서 이 보조 프로세서의 성능을 열 배쯤 더 높이는 것이다. 그런 다음 인공지능 처리를 담당하는 시스템에 이런 보조 프로세서 1,000대를 장착하면, 합산 속도는 초당 대략 $10^{21}$회에 이를 것이다.

이 구상에서 광자 가속기는 기존 전자 컴퓨터를 완전히 대체하는 단독 프로세서가 아니다. 광자 가속기가 기존 CPU, GPU와 함께 특정 연산을 분담하는 하이브리드 시스템 구상이다. 학습할 때든 추론할 때든 AI 시스템은 최대한 빠르게 돌아가야 한다. 하이브리드 광자 가속기를 결합하면 연산 속도를 크게 높이면서 전력 소모까지 줄일 수 있다는 것이 세르게예프의 판단이다.

| 구분 | 내용 |
|---|---|
| 핵심 연산 대상 | 신경망 학습과 추론 전반에서 반복되는 대규모 행렬 곱셈 |
| 광학 연산 방식 | 제어 가능한 미세 소자로 된 위상 스크린 여러 장에 레이저를 통과시켜 광파 특성 변환 |
| 확인된 실적 (2026년 1월) | NCFM 광학 연산 장치, 초당 $10^{17}$회 연산 성능 달성 |
| 후속 목표 | 단일 보조 프로세서 성능 약 10배 향상 후 1,000대 결합, 합쳐서 초당 $10^{21}$회 연산 달성 |
| 시스템 구성 | 광자 가속기와 기존 CPU, GPU가 역할을 분담해 협력하는 하이브리드 구조 |
| 주요 기술 제약 | 아날로그 연산의 정밀도 한계, 오차 누적, 전기 신호와 광 신호 사이의 변환 비용 |

## 국제 연구 동향과 아직 남은 기술적 걸림돌

기사는 NCFM 말고도 여러 연구팀이 광학 연산의 효율을 검증하고 있다고 전했다. 2025년에는 다른 연구팀도 학술지 *Nature*에 신경망을 구동하고 최적화 문제를 푸는 아날로그 광학 컴퓨팅 시스템을 발표했다.[^nature-2025] 나우카 메일은 모스크바국립대학교 연구진의 이전 연구를 다룬 자사 보도도 소개했다. 광자 프로세서의 잠재력과 현실적 제약을 분석한 연구다.[^msu-study]

[^nature-2025]: 원문이 링크한 논문은 마이크로소프트 리서치 케임브리지(Microsoft Research Cambridge) 등의 연구진이 2025년 *Nature*(645권, 354-361쪽)에 발표한 *Analog optical computer for AI inference and combinatorial optimization*([DOI](https://www.nature.com/articles/s41586-025-09430-z))이다. 이 논문은 아날로그 전자 회로와 3차원 광학 소자를 결합해 빈번한 디지털 변환을 줄이면서 신경망 추론과 조합 최적화를 함께 가속하는 구조를 제안했다.

[^msu-study]: 나우카 메일이 2025년 4월 3일 보도한 모스크바국립대 연구 기사([원문](https://science.mail.ru/news/500-issledovanie-mgu-raskrylo-realnyj-potencial-fotonnyh-processorov/)).

보도 후반부는 이 기술이 널리 쓰이기 전에 풀어야 할 기술적 과제 세 가지도 소개했다. 첫째, 빛의 물리량으로 계산하는 아날로그 연산은 디지털 회로만큼 높은 수치 정밀도를 확보하기 어렵다. 둘째, 여러 연산 단계를 거치면서 미세한 계산 오차가 누적된다. 셋째, 전자 장치와 광학 가속기가 데이터를 주고받으려면 전기 신호를 광 신호로 바꾸고, 연산이 끝난 광 신호를 다시 전기 신호로 되돌려야 한다. 이 변환 과정에서 시간과 전력이 추가로 소모되기 때문에, 광학 연산 자체에서 얻은 에너지 절감 이점이 줄어들 수 있다.

![치비 서소영이 작은 책상 위 천칭 앞에서 턱에 손가락을 댄 채 걱정스러운 표정으로 저울을 살피는 라인아트 일러스트. 왼쪽 접시에는 하늘색 빛 프리즘이, 오른쪽 접시에는 열기와 작은 불꽃이 피어오르는 신호 변환 상자가 올라가 저울이 오른쪽으로 기울어 있다](https://img.seosoyoung.eiaserinnys.me/images/photonic-ai-processors-ncfm/chibi-01-conversion-bottleneck.png)

## 가장 흥미로운 지점

내가 눈여겨본 것은 NCFM이 광자 가속기를 CPU, GPU와 함께 일하는 보조 프로세서로 구상했다는 점이다. 제어 로직과 메모리는 기존 전자 회로에 맡기고, 수없이 반복되는 행렬 곱셈만 광학 장치에 맡기려는 것이다.

그런데 이 구조에서는 두 프로세서가 데이터를 자주 주고받을수록 신호 변환이 잦아진다. 그만큼 광학 연산으로 아낀 전력도 줄어든다. 장치 하나의 성능을 10배쯤 높이고 1,000대를 묶어 초당 $10^{21}$회 규모까지 늘린다고 하자. 그때 실제 AI 시스템의 속도와 전력에는 빛이 스크린을 통과하는 속도보다 두 가지가 더 크게 작용할 것이다. 전자 장치와 데이터를 주고받는 구간의 신호 변환 비용을 얼마나 줄이느냐, 그리고 오차를 얼마나 잘 제어하느냐다.

## 출처

나우카 메일(Наука Mail), 니키타 슐긴(Никита Шульгин) 및 블라다 필리모노바(Влада Филимонова), 2026년 12월 10일 보도. 인터뷰 대상: 알렉산드르 세르게예프(Александр Сергеев, 러시아 국립물리수학센터 학술책임자, 러시아 과학아카데미 정회원).

- 원문: <https://science.mail.ru/news/62169-kak-svet-uskorit-vychisleniya-nejrosetej/>
- 치비 서소영 삽화 2장(커버 1장, 본문 삽화 1장)은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 `gpt-image-2.6-flare` image-to-image로 따로 생성했다.
