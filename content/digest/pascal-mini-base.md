---
title: "Building the Foundation: Pascal Mini Base"
date: 2026-12-28T20:00:00+09:00
tags: ["루프 트랜스포머", "MoE", "사전학습", "소형 언어 모델", "오픈소스"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "브라질 Aspas Labs가 단일 H100과 약 539달러의 비용으로 바닥부터 사전학습한 11억 파라미터 루프 트랜스포머 MoE 모델 Pascal Mini Base를 공개했다. 구조 탐색, 학습 장애 복구, 벤치마크 결과를 정리한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/pascal-mini-base/01-cover.png"
  alt: "블레즈 파스칼의 초상화와 파스칼린 계산기 판화 삽화 가운데에 Pascal Mini Base 제목이 적힌 Aspas Labs 발표 대표 이미지"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/pascal-mini-base/01-cover.png"
---

## 3줄 요약

1. 브라질 연구실 Aspas Labs가 2026년 12월 26일 텍스트 전용 베이스 모델 Pascal Mini Base와 36쪽짜리 기술 보고서를 공개했다. 바닥부터 사전학습한 10억 9,800만 파라미터 모델이다.
2. 물리 8개 층 가운데 MoE 층 4개를 통과별 독립 라우터로 두 번 실행해 논리 12개 층을 만들었다. H100 GPU 한 장으로 150억 토큰을 약 539달러에 학습했고, 브라질 포르투갈어 웹 텍스트 손실은 0.836 bits per byte로 소형 모델 7종 가운데 가장 낮았다.
3. 학습량이 150억 토큰에 그쳐 영어 선다형 벤치마크 9종 평균은 41.1%로 동급 베이스 모델보다 낮다. 대신 통과하지 못한 안정성 기준과 보류한 멀티모달 실험까지 빠짐없이 기록했고, 현지 연구실이 이어 학습할 수 있는 베이스 가중치를 내놓았다.

## 브라질 자체 베이스 모델과 두 번째 통과의 득실

Aspas Labs는 해외에서 사전학습된 가중치에 의존하지 않고, 브라질 연구팀이 자체 문서로 추가 사전학습이나 미세조정을 이어갈 수 있는 베이스 모델 계열을 만들고 있다. 이번 공개판은 14,330스텝에서 고른 텍스트 전용 베이스 체크포인트로, 지시 수행이나 대화용 튜닝을 하지 않은 다음 토큰 예측 모델이다. 전체 학습 데이터 150억 토큰 가운데 브라질 포르투갈어와 영어에 45억 토큰씩 배정했고, 나머지 60억 토큰은 코드, 수학, 구조화 텍스트로 채웠다.

핵심 아키텍처 선택은 루프 트랜스포머(Looped Transformer)다. 가중치 사본을 새로 저장하지 않고 모델 깊이를 늘리는 방법이 바로 같은 층을 반복 실행하는 구조다. 그러나 사전학습 단계에서 코어를 한 번 더 통과시키면 그만큼 연산량이 늘어나기 때문에, 같은 연산 예산으로 모델이 학습할 수 있는 토큰 수가 줄어든다.

이 차이 때문에 첫 번째 실험의 결론이 뒤집혔다. 학습 토큰 수를 고정했을 때는 깊은 코어 블록을 두 번 실행한 모델의 손실이 더 낮았다. 반대로 부동소수점 연산량(FLOP)을 똑같이 맞췄을 때는 코어를 한 번만 실행한 모델이 더 많은 토큰을 학습하면서 최종 손실도 더 낮았다.

Aspas Labs는 설계를 바꾸어 더 얕고 넓은 희소 코어를 시험했다. 3,600만(36M)과 1억 1,800만(118M) 파라미터 규모에서 여러 변형을 동일 연산량으로 비교했다. 두 통과에 각각 별도 라우터를 둔 `A3c`는 5회 실행 모두에서 비순환 베이스라인(`A0`)보다 검증 손실이 0.047에서 0.090&nbsp;nats[^1] 낮았다. 초기화 시드를 바꿨을 때도 차이는 뚜렷했다. 공유 라우터를 쓴 `A2`는 두 번째 시드에서 이득이 0.064에서 0.005&nbsp;nats로 떨어졌지만, `A3c`는 0.047&nbsp;nats 우위를 유지하며 5개 검증 출처 모두에서 베이스라인을 앞섰다.

| 변형 | 코어 반복과 가중치 공유 방식 | 동일 연산량 손실 개선 (vs A0) | 2차 통과에 1차 라우팅 강제 시 손실 증가 |
| --- | --- | --- | --- |
| A0 | 비순환 베이스라인 (1회 통과) | 기준 | 해당 없음 |
| A2 | 얕고 넓은 코어 2회 통과, 라우터 공유 | +0.064&nbsp;(시드1), +0.005&nbsp;(시드2) | +0.009&nbsp;nats |
| **A3c** | 2회 통과, 어텐션과 정규화 공유, **라우터만 분리** | +0.047–0.090 (36M과&nbsp;118M&nbsp;5회) | +0.203&nbsp;nats |
| A6 | 2회 통과, 전문가만 공유, 어텐션과 정규화와 라우터 분리 | +0.003&nbsp;nats | +0.221&nbsp;nats |

연구진은 두 번째 통과에 자유도를 더 주면 성능이 오를 것으로 예상하고 `A6`를 시험했다. 전문가는 공유하되 어텐션, 정규화, 라우팅 가중치를 모두 통과별로 따로 두자 베이스라인 대비 이득이 0.003&nbsp;nats로 거의 사라졌다. 이 결과를 바탕으로 어텐션과 정규화 가중치는 공유하고 라우터만 통과별로 분리하는 `A3c` 구조를 최종 채택했다. 한편 연구진에 따르면 10억 파라미터 규모에서는 `A0` 대조군을 다시 학습하지 않았다. 따라서 본 모델은 소규모 탐색 결과를 확장해 적용한 설계다.

## 물리 8층을 논리 12층으로 쓰는 구조와 라우팅 진단

Pascal Mini의 텍스트 백본은 물리적으로 8개 층이다. 앞의 밀집 층 2개(prelude)가 입력을 처리하고, 가운데 MoE(Mixture-of-Experts) 층 4개가 토큰마다 두 번 실행되며, 뒤의 밀집 층 2개(coda)가 다음 토큰 예측용 표현을 만든다. 가운데 4개 층에는 각각 라우팅 전문가 34개와 공유 전문가 1개가 있고, 라우터는 토큰마다 34개 중 상위 2개 전문가를 고른다. 두 번째 통과에서는 갱신된 표현을 입력으로 받아 별도 라우터가 전문가를 새로 선택한다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 228" role="img" aria-label="Pascal Mini의 물리 8개 층과 논리 12개 층 순환 MoE 구조도" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="arr-ink-pascal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
<marker id="arr-acc-pascal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
</defs>
<rect width="720" height="228" fill="var(--bg-2)"/>
<text x="360" y="30" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">동일한 MoE 코어 4개 층 재사용 (가중치 공유, 라우터만 통과별 분리)</text>
<path d="M 270 64 V 44 H 454 V 64" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="16" y="64" width="146" height="114" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="89" y="96" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">입력 (Prelude)</text>
<text x="89" y="122" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">밀집 2개 층</text>
<text x="89" y="148" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">0번 국소, 1번 전역</text>
<line x1="162" y1="121" x2="188" y2="121" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-pascal)"/>
<rect x="192" y="64" width="156" height="114" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="270" y="96" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">1차 통과 (Pass 1)</text>
<text x="270" y="122" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">독립 라우터 1</text>
<text x="270" y="148" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">34중 2개 + 공유 1</text>
<line x1="348" y1="121" x2="372" y2="121" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-pascal)"/>
<rect x="376" y="64" width="156" height="114" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="454" y="96" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">2차 통과 (Pass 2)</text>
<text x="454" y="122" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">독립 라우터 2</text>
<text x="454" y="148" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">갱신 표현 재라우팅</text>
<line x1="532" y1="121" x2="558" y2="121" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-pascal)"/>
<rect x="562" y="64" width="142" height="114" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="633" y="96" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">출력 (Coda)</text>
<text x="633" y="122" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">밀집 2개 층</text>
<text x="633" y="148" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">10번 국소, 11번 전역</text>
<text x="360" y="206" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">저장 10.98억 파라미터 (물리 8층), 1회 활성 2.68억, 2회 실행 행렬곱 3.59억/토큰</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 482" role="img" aria-label="Pascal Mini의 물리 8개 층과 논리 12개 층 순환 MoE 구조도 (모바일)" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="arr-ink-pascal-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
<marker id="arr-acc-pascal-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
</defs>
<rect width="350" height="482" fill="var(--bg-2)"/>
<rect x="16" y="16" width="318" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="175" y="44" text-anchor="middle" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">입력 (Prelude)</text>
<text x="175" y="70" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">밀집 2층, 0번 국소, 1번 전역</text>
<line x1="175" y1="88" x2="175" y2="124" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-pascal-m)"/>
<rect x="16" y="116" width="318" height="222" rx="2" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="28" y="128" width="294" height="72" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="175" y="156" text-anchor="middle" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">1차 통과 (Pass 1)</text>
<text x="175" y="182" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">독립 라우터 1 (34중 2개 + 공유 1)</text>
<line x1="46" y1="200" x2="46" y2="250" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-pascal-m)"/>
<text x="62" y="232" text-anchor="start" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent)">MoE 코어 4층 재사용 (라우터 분리)</text>
<rect x="28" y="254" width="294" height="72" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="175" y="282" text-anchor="middle" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2차 통과 (Pass 2)</text>
<text x="175" y="308" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">독립 라우터 2 (갱신 표현 재라우팅)</text>
<line x1="175" y1="326" x2="175" y2="362" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-pascal-m)"/>
<rect x="16" y="366" width="318" height="72" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="175" y="394" text-anchor="middle" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">출력 (Coda)</text>
<text x="175" y="420" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">밀집 2층, 10번 국소, 11번 전역</text>
<text x="175" y="464" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">파라미터 저장 10.98억, 활성 2.68억, 실행 3.59억</text>
</svg>
<figcaption>Pascal Mini 텍스트 백본의 순환 MoE 구조. 입력과 출력에 밀집 층 2개씩을 두고, 가운데 MoE 층 4개를 통과별 독립 라우터로 두 번 실행해 논리 12층을 만든다. (Aspas Labs 발표문과 기술 보고서 Figure 3 바탕으로 재구성)</figcaption>
</figure>

순환 모델의 추론 비용을 따질 때는 세 가지 파라미터 수를 구분해야 한다. 저장된 텍스트 백본 파라미터는 10억 9,831만 개(1.098B)[^2]로 메모리 사용량을 결정한다. 임베딩과 앞뒤 밀집 층을 포함해 토큰 하나가 코어를 한 번 통과할 때 쓰는 활성 파라미터는 2억 6,760만 개다. 두 번째 통과에서 약 9,140만 파라미터 규모의 코어 연산을 한 번 더 실행하므로, 토큰당 행렬곱 연산량은 총 3억 5,900만 파라미터에 해당한다. 두 번째 통과에서 처음과 다른 전문가가 선택되면 토큰 하나가 참조하는 고유 파라미터는 최대 3억 1,970만 개에 이른다.

두 번째 라우팅 결정이 얼마나 기여하는지 재기 위해 연구진은 1차 통과에서 고른 전문가를 2차 통과에도 강제로 쓰게 했다. 그 결과 공유 라우터 모델의 손실 증가는 0.01&nbsp;nats 미만이었으나, `A3c`에서는 0.203&nbsp;nats의 손실이 추가됐다. 두 통과가 같은 전문가 쌍을 다시 고를 확률은 공유 라우터가 37%였지만, `A3c`는 0.1%에 불과했다. 실제 Pascal Mini Base 추론에서 2차 통과를 건너뛰면 평가한 4개 영역 모두에서 손실이 크게 증가했다.

| 평가 영역 (30개 문서 표본) | 1회 통과 (bits/byte) | 2회 통과 (bits/byte) | 2차 통과에 따른 손실 변화 |
| --- | --- | --- | --- |
| 포르투갈어 | 1.246 | 0.885 | -0.361 |
| 영어 | 1.428 | 1.074 | -0.354 |
| 파이썬 코드 | 0.883 | 0.647 | -0.236 |
| 수학 | 1.336 | 0.966 | -0.370 |

연구진은 서로 다른 경로가 전문가의 기능 분화를 뜻하는지도 확인했다. 드물게 쓰이는 하위 10% 전문가를 껐을 때나, 그만큼의 트래픽을 맡는 전문가를 무작위로 골라 껐을 때나 손실은 비슷하게 늘었다. 조합 일반화(compositional generalization)와 긴 시퀀스 일반화 테스트에서도 순환 변형 모델들은 모두 베이스라인과 3%포인트 이내의 차이를 보였다. Aspas Labs는 이 결과를 근거로 Pascal에서 순환 구조의 가장 뚜렷한 이점은 조합 일반화보다는 언어 모델링 손실 감소라고 정리했다.

## 단일 H100 사전학습과 시스템 최적화, 장애 복구

학습 말뭉치 150억 토큰은 다섯 가지 영역으로 구성했다. 토크나이저로는 포르투갈어, 영어, 코드에 맞춰 어휘 49,152개짜리 바이트 레벨 BPE를 학습해 모든 실험에 똑같이 적용했다.

| 데이터 영역 | 비중 | 토큰 수 |
| --- | --- | --- |
| 브라질 포르투갈어 | 30% | 45억 |
| 영어 | 30% | 45억 |
| 코드 | 25% | 37억 5,000만 |
| 수학 | 10% | 15억 |
| 구조화 텍스트 | 5% | 7억 5,000만 |

여러 포르투갈어 방언이 섞인 원천 데이터에서 브라질 문헌만 가려내는 일은 까다로웠다. 정밀도를 우선한 분류기를 적용하자 출처에 따라 포르투갈어 토큰의 30%에서 55%가 불확실 판정으로 제외되었고, 수동 점검 표본에서는 제외된 문서의 약 절반이 브라질 문서였다. 118M 규모 데이터 비율 실험에서 선택한 최종 혼합비는 기준안보다 브라질 포르투갈어 손실을 약 0.06 bits per byte 높였다. 그러나 코드와 JSON, 기술 문서의 손실 개선폭이 더 커 전체 평균 손실은 오히려 낮아졌다.

보고서에는 전처리 과정의 실수와 제약도 그대로 적혀 있다. 형식 논리 데이터 파일 전체는 490,648행이었는데 초반 104,000행만 표본으로 보고 고유 토큰을 500만 개로 어림잡았다. 막상 전량을 처리해 보니 1억 2,650만 토큰이 나왔다. 샘플러가 논리 데이터 비율을 고정한 탓에 Pascal은 전체 학습 동안 이 데이터를 약 1.98회 반복 학습했다. 중복 제거 단계에서는 평가용 문서 26,326건을 먼저 분리한 뒤, 서로 다른 출처 사이에서 내용이 완전히 같은 문서 206,360건을 지웠고 벤치마크와 똑같거나 13-gram이 일치하는 문서도 제외했다. 그러나 2,000만 건 이상의 문서 전체에서 근사 중복을 찾는 작업은 메모리 부족으로 실패했다. 이 때문에 근사 중복은 출처별 내부 필터링으로만 걸렀다.

사전학습은 14,330스텝 만에 마쳤다. 평가와 체크포인트 저장을 뺀 본 학습 처리 속도는 초당 약 47,000토큰이었다. 중단과 네 차례의 재시작을 포함한 사전학습 인스턴스 비용은 정가 기준 539.15달러였다. 10억 토큰당 35.90달러꼴로, 예산으로 잡은 10억 토큰당 37.50달러보다 적었다[^3]. 사전 검증 때는 더 싼 H100 인스턴스도 시험했다. 350W PCIe 버전이었는데, 처리 속도가 초당 21,479토큰으로 SXM 버전의 52%에 그쳤다. 연구진은 1.42달러를 써서 달러당 토큰 효율이 23% 낮다는 점을 확인하고 이 인스턴스를 제외했다.

| 시스템 조건 | 속도 (토큰/초) | 비고 |
| --- | --- | --- |
| 초기 기준, 배치&nbsp;4 | 29,200 | eager, 정렬 디스패치, SDPA |
| 그룹 행렬곱, 배치&nbsp;4 | 25,000 | grouped GEMM 속도 저하로 기각 |
| 배치&nbsp;16 + 블록 컴파일 | 39,200 | `torch.compile`, 배치 32는 OOM |
| 지속 측정, 학습 전용 | 41,407 | 체크포인트 저장 제외 구간 |
| 지속 측정, 2시간 저장 | 40,050 | 13GB 체크포인트 1회 236초 |
| 지속 측정, 6분 저장 | 25,506 | 학습 전용 대비 처리량 38% 하락 |
| 본 학습 평균 | 약 47,000 | 디스패치 수정 후, MFU 약 11.3% |

본 학습 처리 속도는 초당 47,000토큰까지 올랐지만 모델 연산 활용률(MFU)[^4]은 약 11.3% 수준이었다. H100에 비해 모델이 작고, 희소 MoE 층이 작은 행렬곱을 여러 번 호출하며, 전문가 배분 과정에서 스텝당 49회의 호스트 동기화가 발생하기 때문이다.

학습 도중에는 세 차례의 장애와 수정이 있었다. 첫째, 처리 속도가 20스텝 만에 초당 44,000토큰에서 30,000토큰으로 떨어져 29스텝에서 학습을 멈췄다. 토큰을 하나도 받지 않은 전문가를 별도 코드 경로로 분기한 탓에 유휴 전문가 조합이 바뀔 때마다 재컴파일이 발생하고 있었다. 이를 행이 0개인 행렬곱으로 통일해 그래프 하나로 돌도록 고쳤다.

둘째, 10억 토큰 지점에서 미리 등록한 안정성 기준 9개 가운데 하나를 통과하지 못했다. 워밍업 이후 456스텝 중 7스텝(1.54%)에서 그래디언트 노름이 최근 중앙값의 3배 이상으로 커졌는데, 허용 상한은 1%였다. 연구진은 중앙값 자체가 0.66에서 0.20으로 낮아진 영향이 크다고 판단해 예외로 기록하고 956스텝에서 학습을 재개했다.

곧이어 구현 오류도 드러났다. 실시간 모니터는 1,000스텝을 기다린 뒤 임계치를 적용했지만, 체크포인트 평가 코드는 재시작 이후 스텝만 집계해 95스텝 중 스파이크 한 번(1.05%)만으로 학습을 다시 중단시켰다. 두 계산을 하나로 합치고 재시작 이전 이력을 유지하도록 고쳐 12.5억 토큰에서 9개 기준을 모두 통과했다. 이후 학습 종료까지 감지된 스파이크가 지속적인 손실 상승으로 이어진 적은 없었다.

셋째 장애는 두 번째 재시작 때 났다. 모니터를 고치며 넣은 변수가 명령줄 인자를 덮어써 첫 스텝을 돌기도 전에 프로세스가 멈췄다. 매 체크포인트를 인스턴스 외부에 백업하고 <span style="white-space:nowrap">SHA-256</span> 해시와 파라미터를 비트 단위로 대조해 둔 덕분에, 아무것도 잃지 않고 복구했다.

검증 손실은 학습률 감쇠가 시작된 막판에 뚜렷하게 떨어졌다. 100억에서 120억 토큰 구간에서는 포르투갈어 검증 손실이 0.033&nbsp;nats 감소하는 데 그쳤지만, 학습률을 낮춘 120억에서 150억 토큰 구간에는 감소 폭이 0.119&nbsp;nats로 세 배 이상 커졌다.

## 브라질 포르투갈어 평가와 영어 벤치마크 9종 성적

첫 번째 평가는 학습 전 떼어 둔 브라질 포르투갈어 웹 텍스트의 예측 손실이다. 모델마다 토크나이저가 단어를 쪼개는 방식이 다르므로 바이트당 비트 수(bits per byte)로 비교했다.

| 모델 | 브라질 포르투갈어 손실 (bits/byte, 낮을수록 우수) | ENEM 정답률 (높을수록 우수) |
| --- | --- | --- |
| LFM2.5 230M | 1.183 | 29.1% |
| LFM2.5 350M | 1.117 | 31.1% |
| LFM2.5 1.2B | 0.990 | 36.2% |
| Qwen2.5 0.5B | 0.985 | 27.0% |
| Qwen3 0.6B | 0.977 | 29.7% |
| Qwen3.5 0.8B | 0.953 | 33.7% |
| **Pascal Mini Base** | **0.836** | 29.6% |

Pascal Mini Base는 0.836 bits per byte로 비교군 7종 중 가장 낮은 손실을 기록했고 2위 Qwen3.5 0.8B(0.953)를 앞섰다. 저자들은 한계도 함께 밝혔다. 평가 문서를 통째로 떼어 두긴 했지만, 학습과 평가에 비슷한 출처의 글과 같은 포르투갈어 분류기를 썼고 토크나이저도 같은 출처에서 어휘를 익혔다는 것이다.

선다형 독해와 지식 시험에서는 양상이 달랐다. 웹 텍스트 손실은 더 높았던 LFM2.5 1.2B가, 포르투갈어 평가 5종 중 4종에서는 Pascal보다 정답률이 높았다. 브라질 대학입학시험 ENEM에서 Pascal은 29.6%로 7종 중 5위였고(LFM2.5 1.2B는 36.2%), 포르투갈어 번역 ARC에서는 26.5%로 LFM2.5 1.2B(37.7%)보다 11.2%포인트 낮았다. 반대로 브라질 변호사 시험 OAB에서는 Pascal이 27.3%로 비교군 1위를 차지해 LFM2.5 1.2B(25.4%)를 앞섰다.

![Pascal 1.2B와 Qwen3 1.7B, Qwen2.5 1.5B, SmolLM2 1.7B, OLMo 2 1B, StableLM 2 1.6B, LFM2.5 1.2B의 9개 영어 벤치마크 점수 꺾은선 비교 그래프](https://img.seosoyoung.eiaserinnys.me/images/pascal-mini-base/02-benchmarks-chart.jpg)
*9개 표준 영어 벤치마크에서 소형 베이스 모델 7종의 점수 비교. Pascal Mini Base(주황 실선)는 모든 항목에서 비교군에 뒤처진다. (출처: Aspas Labs 공식 발표)*

표준 영어 벤치마크 9종(MMLU 5-shot, 나머지 0-shot)에서 Pascal Mini Base의 평균은 41.1%였다. 1B–1.7B급 비교 모델 6종의 평균은 55.6%에서 63.6%였다.

| 벤치마크 | Pascal Mini Base | OLMo 2 1B | StableLM 2 1.6B | LFM2.5 1.2B | SmolLM2 1.7B | Qwen2.5 1.5B | Qwen3 1.7B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MMLU (5-shot) | 25.8% | 42.0% | 37.8% | 55.2% | 50.1% | 61.0% | **62.6%** |
| HellaSwag (정규화) | 38.2% | 68.8% | 69.0% | 59.3% | **71.4%** | 67.7% | 66.4% |
| ARC-Easy (정규화) | 50.1% | 72.2% | 69.4% | **77.7%** | 73.2% | 71.4% | 68.6% |
| ARC-Challenge (정규화) | 28.1% | 42.0% | 38.7% | **51.3%** | 46.3% | 45.1% | 45.1% |
| Winogrande | 49.3% | 64.2% | 64.6% | 59.5% | **66.4%** | 62.9% | 63.7% |
| PIQA (정규화) | 64.9% | 76.1% | 77.4% | 72.9% | **77.5%** | 75.9% | 75.8% |
| BoolQ | 56.1% | 66.5% | 74.6% | 71.7% | 73.2% | 72.7% | **79.1%** |
| OpenBookQA (정규화) | 34.2% | 38.8% | 36.6% | 38.8% | **43.0%** | 40.4% | 38.6% |
| CommonsenseQA | 22.8% | 29.4% | 57.2% | 53.8% | 42.3% | **74.4%** | 72.9% |
| **9개 평균** | 41.1% | 55.6% | 58.4% | 60.0% | 60.4% | 63.5% | **63.6%** |

MMLU(25.8%)와 Winogrande(49.3%)는 무작위 추측에 가깝고, BoolQ(56.1%)는 모든 문제에 '예'라고 답했을 때의 62.2%보다도 낮다. HellaSwag에서는 가장 가까운 모델과도 21.1%포인트 차이가 났다. 평균이 가장 가까운 OLMo 2 1B는 4조 토큰으로 학습한 모델인 반면 Pascal은 150억 토큰만 썼다. 연구진은 점수 차이를 해석할 때 이 학습량 격차가 중요하다고 밝혔다. 그렇다고 Pascal이 4조 토큰을 학습하면 몇 점을 낼지까지 알 수 있는 것은 아니라고도 했다. 초기 내부 요약에는 ARC-Easy 점수를 길이 정규화 없는 57.3%로 잘못 적었는데, 이를 50.1%로 바로잡은 경위도 공개문에 담았다.

## 문맥 길이 확장 실험과 공개 범위의 한계

Pascal Mini Base는 시퀀스 길이 2,048토큰으로 사전학습했다. 8,192토큰짜리 문서 6건으로 외삽 성능을 측정하자 기본 RoPE(Rotary Position Embedding)는 문서 후반부로 갈수록 손실이 높아졌다. 추론할 때 YaRN[^5]을 전체 층에 적용하면 성능이 회복되지 않았지만, 전역 어텐션을 쓰는 논리 층 4개(1, 5, 9, 11번 층)에만 적용하자 4K–8K 구간의 손실이 2.68에서 2.42&nbsp;nats로 줄었다.

| 문서 구간 (6건 평균 음의 로그 우도, nats) | 기본 RoPE | 전역 층 YaRN 적용 |
| --- | --- | --- |
| 0–2K 토큰 | 2.36 | 2.39 |
| 2K–4K 토큰 | 2.50 | 2.37 |
| 4K–8K 토큰 | 2.68 | 2.42 |

별도로 진행한 118M 파일럿에서는 32K 토큰 문맥 학습도 시도했다. 256토큰 창과 비교했을 때 문서 전체를 입력받은 모델의 손실은 0.376&nbsp;nats 더 낮았다. 그러나 특정 항목을 찾아내는 성공률은 27%로, 미리 정한 통과 기준 50%에 못 미쳤다. 짧은 텍스트 손실도 0.046 bits per byte 늘어 허용 상한의 두 배를 초과했다. 이 결과 때문에 본 모델은 2,048토큰 길이를 유지했다.

고정 프롬프트 10개로 텍스트 완성 품질을 살폈을 때 Pascal은 올바른 반복문 피보나치 함수와 자연스러운 JSON 이어쓰기를 생성했다. 반면 문장 반복과 잘못된 정보가 나타났고, 일차방정식 <code class="math-nowrap">3x + 5 = 20</code>의 해를 정답인 5 대신 10으로 내놓았다.

연구진은 멀티모달 1단계 실험도 보류(HOLD) 상태라고 기술 보고서에서 밝혔다. SigLIP2 비전 인코더를 결합했더니 텍스트 성능이 떨어지고 생성이 불안정했기 때문이다. 이번에 공개한 것은 텍스트 전용 베이스 가중치, 토크나이저, 설정 파일, 모델 카드다. 학습 코드와 전처리 말뭉치, 중간 체크포인트, 옵티마이저 상태는 포함되지 않았다.

## 가장 흥미로운 지점

내가 이 보고서에서 높이 사는 것은 모델 성능보다도 실패를 숨기지 않은 기록이다. 깊은 순환 코어가 동일 연산량 비교에서 뒤져 설계를 바꾼 과정이 담겨 있다. 안정성 기준 실패와 모니터 버그, 32K 문맥 확장과 멀티모달 실험의 보류, 내부 요약의 ARC-Easy 점수 오기까지 그대로 적었다. 유리한 벤치마크 한두 개만 강조하곤 하는 여느 소형 오픈웨이트 모델 발표와는 뚜렷하게 다르다.

단일 H100과 539달러를 들인 연구진이 4조 토큰 모델과 점수 경쟁을 벌이려 하지 않았다는 점도 눈에 띈다. 150억 토큰을 학습한 이 베이스 체크포인트는 아직 지시 수행이나 상식 추론에 곧바로 쓰기 어렵다. 그래도 연구진은 브라질 포르투갈어 웹 텍스트에서 비교군 최저 손실을 확인했고, 통과별 독립 라우터와 행이 0개인 행렬곱 디스패치, 체크포인트 저장 주기의 비용까지 실측 수치로 남겼다. 작은 예산으로 모델을 훈련하는 연구실이 어떤 가설을 실험하고 어느 조건에서 멈춰야 하는지 투명하게 드러낸 엔지니어링 보고서다.

## 출처

Aspas Labs, 2026년 12월 26일(기술 보고서 및 발표문) / 2026년 12월 27일(X 공개 스레드)

- X 발표 스레드: <https://x.com/aspaslabs/status/2137186372792312227>
- 공식 발표 아티클 (Building the Foundation): <https://aspaslabs.com/pascal-mini-base/>
- 기술 보고서 PDF (Pascal Mini: A Recurrent Mixture-of-Experts Language Model Under a Limited Compute Budget): <https://aspaslabs.com/pascal-mini-technical-report.pdf>
- 모델 가중치 (Hugging Face): <https://huggingface.co/aspaslabs/pascal-mini-base>

[^1]: 자연로그 밑 e를 쓰는 정보량 단위다. 언어 모델 검증 손실(교차 엔트로피)은 보통 nats로 재며, 값이 낮을수록 다음 토큰 예측이 정확하다. 토크나이저가 다른 모델끼리 비교할 때는 바이트당 비트 수(bits per byte)로 환산한다.
[^2]: 공식 발표 차트와 보고서 일부에서는 `1.2B`로 표기한다. 텍스트 백본 단독 저장 파라미터는 10억 9,831만 개(1.098B)다. 여기에 멀티모달 실험에 쓰인 동결 <span style="white-space:nowrap">SigLIP2-B/16</span> 인코더(약 9,290만 개)와 학습 가능 비전 프로젝터(약 940만 개)를 모두 합치면 12억 63만 개(1.2B)가 된다.
[^3]: 사전학습 본 실행 539.15달러에는 아키텍처 탐색과 사전 파일럿 비용이 빠져 있다. 기술 보고서 부록 E에 정리된 전체 GPU 사용 비용 합계(GH200 탐색, 데이터 혼합 실험, 프로파일링, 본 학습, 벤치마크, 멀티모달 실험)는 최대 688.3달러다.
[^4]: Model FLOP Utilization. GPU의 이론상 최대 BF16 연산 성능(H100 SXM 기준 989 TFLOP/s) 가운데 실제 모델 학습 연산에 쓰인 비율을 뜻한다.
[^5]: Yet another RoPE extensioN. 사전학습 때보다 긴 문맥을 처리할 수 있도록 회전 위치 인코딩(RoPE)의 주파수 척도를 조정하는 추론 및 확장 기법이다.
