---
title: "Engramer: Backpropagation-Free Sparse Residual Memory for Language Model Adaptation"
date: 2026-12-19T11:30:00+09:00
tags: ["논문 리뷰", "LLM", "LoRA", "메모리", "오픈소스"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "가중치를 동결한 언어 모델에 역전파 없이 희소 접미사 잔차 기억을 덧붙이는 Engramer 기술 보고서(ver.0.02)와 후속 의미 라우팅 실험(ver.0.03)을 정리한다. 직접 조회는 합성 사실 64건을 100% 재현했다. 반면 의미 라우팅과 LoRA 내보내기에서는 재현율과 오작동 억제 사이의 상충 관계가 드러났다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/engramer-sparse-residual-memory/01-cover.png"
  alt: "치비 서소영이 얼음에 감싸인 정육면체 모델 블록 바깥쪽 슬롯에 하늘색 포인트가 들어간 작은 색인 카드 한 장을 꽂아 넣는 흑백 라인아트 삽화"
  og_focus: "52%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/engramer-sparse-residual-memory/01-cover.png"
---

## 3줄 요약

1. 오카모토 히로키(Okamoto hiroki)가 2026년 12월 18일 기술 보고서 「Engramer」(ver.0.02, 미투고 연구 초고)를 공개했다. Engramer는 언어 모델 백본에 역전파를 돌리지 않는 모듈형 구조다. 토큰 접미사마다 희소한 로짓 보정값을 구해 기억으로 저장하고, 이를 출력에 더해 모델을 적응시킨다.
2. SmolLM2‑135M을 CPU에서 돌린 실험에서 접미사 조회는 합성 사실 64건을 100% 재현했다. 균등 기억 대신 잔차 기억을 썼을 때 WikiText‑2 손실은 4.266에서 4.198로 내려갔다(원본 모델 4.182). 고정 임계값을 신뢰도 게이트로 바꾸자 새 패러프레이즈 정확도는 75%에서 100%로 올랐지만, 잘못 받아들이는 비율(오수락률)도 50%에서 66.7%로 늘었다. 앵커 보호 LoRA 내보내기는 자연어 예측 변경률을 99.2%에서 32.1%로 낮췄으나, 재현율은 42.7%에서 21.4%로 떨어졌다.
3. 같은 날 공개된 후속판(ver.0.03)은 새 의미 라우터를 도입했다. 능형 사영과 부정 예시 채굴을 결합한 이 라우터로 독립 확인 테스트의 오수락률을 83.3%에서 37.5%로 낮췄고, 3토큰 연속 보정도 추가했다. 하지만 오수락률 5% 이하와, 처음 보는 패러프레이즈 95% 이상이라는 두 목표를 동시에 이루지는 못했다.

## 역전파 없이 동결된 모델의 출력만 보정하는 설계

이미 학습을 마친 자기회귀 언어 모델에 새로운 사실 몇 가지(예를 들어 특정 사무실 번호에 배정된 배지 색상)만 반영하고 싶다고 하자. LoRA 같은 기울기 기반 파인튜닝은 모델이 공유하는 파라미터를 수정하므로, 편집 대상이 아닌 지식에까지 영향이 미치기 쉽다. Engramer는 백본 가중치에 역전파를 돌리지 않는다. 토큰 전이 통계에서 희소 보정치를 추정해 출력 로짓(logit)에만 더하는 단순한 대안을 시도한다.

DeepSeek의 Engram 논문[^engram-diff]은 해시로 색인한 학습 임베딩을 트랜스포머 내부 블록에서 조회하는 구조를 제안한다. Engramer는 이 논문에서 접미사 조회라는 착상을 참고했으나, 내부 블록 대신 출력 로짓에 보정치를 더하는 방식으로 작동한다. 보고서 서두에서도 학습된 Engram 아키텍처에 맞먹는 품질이나 규모를 내세우지 않는다고 분명히 밝혔다.

[^engram-diff]: Xin Cheng 외, 「Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models」(arXiv:2601.07372v2, 2026).

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 304" role="img" aria-label="Engramer의 세 가지 적용 경로와 동결된 언어 모델 출력 로짓 결합 흐름도" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="304" fill="var(--bg-2)"/>
  <rect x="16" y="103" width="136" height="98" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="132" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">입력 프롬프트</text>
  <text x="30" y="156" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">토큰 시퀀스</text>
  <text x="30" y="180" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">질문 텍스트</text>
  <rect x="196" y="16" width="252" height="74" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="210" y="45" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">1. 직접 접미사 조회</text>
  <text x="210" y="69" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">최장 일치 접미사 (RAM/SQLite)</text>
  <rect x="196" y="103" width="252" height="98" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="210" y="132" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 의미 라우팅 + 신뢰도 게이트</text>
  <text x="210" y="156" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">MiniLM 임베딩, 숫자 버킷 일치</text>
  <text x="210" y="180" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">확률 0.5 미만이면 기권</text>
  <rect x="196" y="214" width="252" height="74" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="210" y="243" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">3. 앵커 보호 PEFT LoRA</text>
  <text x="210" y="267" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">축소 랭크 능형 회귀 SVD 변환</text>
  <rect x="492" y="97" width="212" height="110" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="506" y="128" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">동결된 LLM 출력 로짓 보정</text>
  <text x="506" y="156" font-family="var(--mono)" font-size="13" fill="var(--ink)">logits + gamma * w</text>
  <text x="506" y="184" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">역전파 없음, 미일치 시 유지</text>
  <line x1="152" y1="132" x2="192" y2="53" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="152" y1="152" x2="192" y2="152" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="152" y1="172" x2="192" y2="251" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arr-ink)"/>
  <line x1="448" y1="53" x2="488" y2="128" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <line x1="448" y1="152" x2="488" y2="152" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <line x1="448" y1="251" x2="488" y2="176" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arr-ink)"/>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 552" role="img" aria-label="Engramer의 세 가지 적용 경로와 동결된 언어 모델 출력 로짓 결합 흐름도 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="552" fill="var(--bg-2)"/>
  <rect x="10" y="16" width="330" height="76" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="24" y="46" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">입력 프롬프트</text>
  <text x="24" y="72" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">토큰 시퀀스와 질문 텍스트</text>
  <rect x="50" y="114" width="252" height="76" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="62" y="144" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">1. 직접 접미사 조회</text>
  <text x="62" y="170" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">최장 일치 접미사 (RAM/SQLite)</text>
  <rect x="50" y="206" width="252" height="102" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="62" y="236" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 의미 라우팅 + 신뢰도 게이트</text>
  <text x="62" y="262" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">MiniLM 임베딩, 숫자 버킷 일치</text>
  <text x="62" y="288" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">확률 0.5 미만이면 기권</text>
  <rect x="50" y="324" width="252" height="76" rx="2" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="62" y="354" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">3. 앵커 보호 PEFT LoRA</text>
  <text x="62" y="380" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">축소 랭크 능형 회귀 SVD 변환</text>
  <rect x="10" y="426" width="330" height="110" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="24" y="456" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">동결된 LLM 출력 로짓 보정</text>
  <text x="24" y="486" font-family="var(--mono)" font-size="15" fill="var(--ink)">logits + gamma * w</text>
  <text x="24" y="516" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">역전파 없음, 미일치 시 원본 유지</text>
  <path d="M 36 92 L 36 152 L 46 152" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <path d="M 26 92 L 26 257 L 46 257" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <path d="M 16 92 L 16 362 L 46 362" fill="none" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arr-ink-m)"/>
  <path d="M 302 152 L 334 152 L 334 422" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <path d="M 302 257 L 324 257 L 324 422" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <path d="M 302 362 L 314 362 L 314 422" fill="none" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#arr-ink-m)"/>
</svg>
<figcaption>Engramer는 백본 가중치를 동결한 채 세 가지 경로(직접 접미사 조회, 의미 라우팅, 앵커 보호 LoRA 내보내기) 중 하나로 출력 로짓 보정치를 적용한다.</figcaption>
</figure>

## 네 가지 핵심 메커니즘

### 1. 희소 다음 토큰 잔차 기억

Engramer는 문서 하나하나를 따로 보고, 길이 $k \in [k_{\min}, k_{\max}]$인 토큰 접미사(suffix) 직후에 어떤 토큰이 몇 번 등장하는지 센다. 서로 다른 두 문서에 걸친 접미사는 세지 않는다. 특정 문맥 $c$에서 실제로 관측된 다음 토큰 집합을 $S_c$, 정규화 빈도를 $f_i$라고 하자. 기준 분포 $q$에 지수 가중치 $\exp(w_i)$를 곱해 결합하면 $p_i = q_i \exp(w_i) / Z$가 된다(관측되지 않은 토큰 $i \notin S_c$는 $w_i = 0$으로 고정). 목적함수는 L1 규제를 적용한 다항 로지스틱 손실이다.

$$\min_w -\sum_{i \in S_c} f_i \log p_i + \lambda \sum_{i \in S_c} |w_i|$$

기준 분포 $q$로 균등 분포($q_i = 1/V$, $V$는 어휘 크기)를 쓰면 백본 언어 모델 없이 CPU에서 토크나이저만으로 기억을 만들 수 있다. 반면 잔차 적합(residual fitting)을 고르면 서로 다른 접미사를 하나씩 따로 동결된 모델에 순전파로 통과시켜 얻은 확률 분포를 $q$로 삼는다.

최적성 조건을 풀면 각 토큰의 최적 확률은 스칼라 변수 $a$ 하나로 결정된다.

$$0 \in p_i - f_i + \lambda \partial |w_i| \implies p_i(a) = \operatorname{clip}(a q_i, f_i - \lambda, f_i + \lambda)$$

$$1 = a \sum_{i \notin S_c} q_i + \sum_{i \in S_c} p_i(a), \quad w_i = \log p_i(a) - \log(a q_i)$$

이 방정식은 단조이므로 로그 공간 이분 탐색만으로 해를 구한다. 계산 결과 0이 된 계수는 버려 희소성을 유지한다. 추론할 때는 현재 프롬프트 끝과 일치하는 접미사 가운데 가장 긴 것(빈 접미사는 제외)을 찾는다. 그 접미사의 보정치 $\gamma w$를 출력 로짓에 더하고, 일치하는 접미사가 없으면 아무 개입도 하지 않는다.[^singleton-logit]

[^singleton-logit]: 균등 기준에서 다음 토큰이 단 하나만 관측된 행은 보정치가 $\log((1-\lambda)(V-1)/\lambda)$라는 닫힌 식으로 정해진다. 어휘 크기가 49,152이고 $\lambda$가 0.05인 SmolLM2 기본 설정에서는 약 13.75 로짓이 더해진다.

| 설정 항목 | 기본값 | 역할 |
|---|---:|---|
| 최소 접미사 길이 | 2 | 저장할 가장 짧은 토큰 접미사 길이, 옵션 `min_order` |
| 최대 접미사 길이 | 5 | 저장할 가장 긴 토큰 접미사 길이, 옵션 `max_order` |
| 최소 관측 횟수 | 1 | 문맥을 기억에 남기기 위한 최소 빈도, 옵션 `min_count` |
| L1 페널티 $\lambda$ | 0.05 | 문맥별 평균 손실에 적용하는 L1 규제, 0 초과 1 미만, 옵션 `l1` |
| 보정 강도 $\gamma$ | 1.0 | 추론 시 출력 로짓에 곱하는 강도, 옵션 `strength` |

### 2. 지도 학습 의미 라우팅과 신뢰도 게이트

직접 접미사 조회는 등록된 문구와 똑같은 끝부분이 들어와야 작동한다. 질문 표현이 바뀌는 경우(패러프레이즈)에 대응하려고 Engramer는 프롬프트를 정규화한 뒤 동결된 다국어 MiniLM 인코더로 임베딩한다. 인코더는 `paraphrase-multilingual-MiniLM-L12-v2`이고, 리비전은 `e8f8c21`이다. Engramer는 질문 속 숫자 ID와 앞자리 0, 숫자 순서까지 똑같은 후보끼리 하드 버킷으로 묶는다. 숫자가 빠졌거나 다른 질문은 후보에서 곧바로 제외한다.

적격 후보 가운데 코사인 유사도가 가장 높은 프로토타입을 고른 뒤, 신뢰도 게이트가 기억을 적용할지 기권할지 판단한다. 로지스틱 회귀 게이트 $\sigma(\theta^\top \phi)$는 절편, 최고 코사인 유사도, 2위 후보와의 점수 차이, 2위 후보 점수, 그리고 버킷 크기 $|B|$의 로그값 $\log(1 + |B|)$의 다섯 특징을 입력받는다. 학습에서 라벨은 선택된 대표 프롬프트가 정답일 때만 1로 둔다. 손실은 이진 교차 엔트로피와 능형 페널티 $0.01\|\theta\|^2 / 2$의 합이며, 감쇠 뉴턴법으로 최소화한다. 숫자 버킷이 없거나, 1위 점수가 음수이거나, 동점인 경우에는 무조건 거부한다. 게이트 확률의 기본 임계값은 0.5다.

![나무로 만든 분류 문 앞에서 치비 서소영이 비슷한 질문 쪽지 두 장을 비교하며 맞는 쪽지와 빗나가는 쪽지를 가려내는 흑백 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/engramer-sparse-residual-memory/chibi-01-gate-bucket.png)

### 3. 앵커 보호 축소 랭크 PEFT LoRA 내보내기

추론 환경에 Engramer 런타임을 설치하지 않고 표준 PEFT LoRA 어댑터만 배포하고 싶을 때가 있다. 이때는 편집 대상 프롬프트의 최종 은닉 활성화 $X$와 희소 로짓 목표 $Y$를 준비하고, 여기에 편집과 무관한 일반 텍스트의 활성화 $X_0$(앵커)를 덧붙인다. 이 조건으로 축소 랭크 능형 회귀를 푼다.

$$\min_{\operatorname{rank}(W) \le r} \|XW - Y\|_F^2 + \beta \|X_0 W\|_F^2 + \rho \|W\|_F^2$$

규제 계수 $\rho = 10^{-3}\|X\|_F^2 / n$은 편집 활성화 $X$에서만 계산한다. 증강 행렬 $[X; \sqrt{\beta}X_0]$과 목표 $[Y; 0]$에 얇은 SVD를 적용해 상위 $r$개 고유벡터 $Q$를 뽑고, 이를 역전파 없이 PEFT 표준 LoRA 행렬 $A = Q^\top D R^\top$, $B = T^\top Q$ (`alpha = rank`)로 저장한다.

### 4. SQLite 디스크 저장, 온라인 갱신, 중간 블록 근사 개입

기억 규모가 커질 때를 대비해 디스크 백엔드를 제공한다. 이 백엔드는 이진 형식으로 저장한 토큰 접미사를 SQLite B-트리로 색인하고, 희소 토큰 ID와 FP32 계수만 저장한다. 읽기 전용 인터페이스는 전체 키를 RAM에 올리지 않고 질의한 행만 불러오며, SQLite 페이지 캐시 크기도 제한할 수 있다. 온라인 인터페이스는 누적 전이 빈도를 별도 테이블에 보관해 두었다가, 새 문서가 추가되면 바뀐 접미사만 균등 기준 목적함수로 다시 맞춘다. 이 방식으로 얻은 결과는 누적된 독립 문서를 한 번에 배치 학습한 결과와 수학적으로 같다. 온라인 잔차 적합과 기억 삭제(망각) 기능은 아직 구현하지 않았다.

실험적 기능으로 중간 블록 개입 API도 포함했다. 검색된 희소 보정치 $w_S$와 이에 대응하는 동결 출력 헤드 행렬 $E_S$로 아래 식의 방향 벡터 $h$를 계산한다. 이 벡터에 강도 계수를 곱해 원하는 디코더 블록의 출력에 주입하는 것이 이 기능이다.

$$h = E_S^\top (E_S E_S^\top + \rho_h I)^{-1} w_S$$

뒤따르는 트랜스포머 블록이 비선형이므로 이 식은 목표 로짓 변화를 만드는 정확한 역변환이라기보다 능형 회귀에 기반한 근사치다.

| 구성 요소 | 작동 위치 | 추가 의존성 | 주요 장점과 제약 |
|---|---|---|---|
| 직접 접미사 조회 | 출력 로짓 | 토크나이저 또는 모델 순전파 | 정확한 문구에서 100% 재현, 표현 변화에 취약 |
| 의미 라우팅 + 신뢰도 게이트 | 출력 로짓 첫 토큰 | 동결 다국어 MiniLM | 패러프레이즈 대응 가능, 적대적 부정 오수락 증가 |
| 앵커 보호 PEFT LoRA | 출력 헤드 어댑터 | 보정 및 대조 프롬프트 순전파 | Engramer 런타임 불필요, 자연어 보호 시 재현율 급감 |
| SQLite 및 온라인 갱신 | 디스크 저장소 | SQLite 로컬 DB | 열기 0.007초와 누적 갱신, 망각 및 온라인 잔차 미구현 |
| 실험적 중간 블록 개입 | 지정 디코더 블록 출력 | 동결 출력 헤드 행렬 | 단일 순전파만 지원, KV 캐시 미지원, 블록 민감도가 매우 큼 |

## ver.0.02 실험 설계와 측정 결과

모든 보고서 실험은 CPU FP32 환경의 SmolLM2‑135M(리비전 `93efa2f`)에서 수행했다. 시드 세 개(11, 29, 47) 각각에서 사무실 ID 64개(000부터 063까지)에 임의의 1토큰 색상 라벨 8종을 균등하게 배정했다. 각 사실은 9토큰 프롬프트와 1토큰 정답으로 이루어진다. 10토큰 문장 전체로 기억을 만들 때는 접미사 길이를 2에서 5까지, $\lambda$를 0.05로, 출력 강도를 1.0으로 두었다.

성능은 재현율, 대조 질문 변경률, 자연어 간섭의 세 지표로 평가했다. 재현 정확도(Recall, 이하 재현율)는 전체 어휘를 후보로 했을 때 최상위 1토큰이 정답인 비율이다. 대조 질문 변경률(Foil flip)은 같은 사무실 번호의 임대료를 묻는 질문에서 원본 모델과 최상위 예측이 달라진 비율이다. 자연어 간섭은 WikiText‑2 테스트셋에서 적격 64행을 골라 행마다 32개씩, 모두 2,048개 예측을 뽑아 측정했다. 지표는 최상위 토큰 변경률(Wiki flip)과 음의 로그 우도(Wiki NLL, 단위 nats)다. 원본 SmolLM2‑135M은 WikiText‑2에서 NLL 4.1825를 기록했다.

### 직접 조회와 앵커 보호 LoRA 비교

| 방식 | 재현율 (%) | 대조 질문 변경률 (%) | Wiki 토큰 변경률 (%) | Wiki NLL |
|---|---:|---:|---:|---:|
| 균등 기억 (Uniform) | 100.0 | 89.1 | 2.3 | 4.266 |
| 잔차 기억 (Residual) | 100.0 | 94.3 | 1.4 | 4.198 |
| 균등 LoRA (무보호) | 52.1 | 100.0 | 99.4 | 43.675 |
| 균등 LoRA (앵커 보호) | 31.2 | 100.0 | 40.5 | 5.581 |
| 잔차 LoRA (무보호) | 42.7 | 100.0 | 99.2 | 38.116 |
| 잔차 LoRA (앵커 보호) | 21.4 | 100.0 | 32.1 | 5.094 |

앵커 보호 LoRA는 랭크 8, 앵커 프롬프트 128개(WikiText‑2 훈련셋의 무관한 문장), 보호 가중치 $\beta=10$으로 설정했다. 표에서 보듯 균등 기억 대신 잔차 기억을 쓰면 WikiText‑2 NLL은 4.266에서 4.198로, 자연어 토큰 변경률은 2.3%에서 1.4%로 낮아진다. 반면 같은 번호의 다른 속성을 묻는 대조 질문 변경률은 89.1%에서 94.3%로 올랐다. 무보호 LoRA에서는 토큰 변경률이 99.2%, NLL이 38.116에 이르러 자연어 예측이 붕괴했다. 보호된 잔차 LoRA는 토큰 변경률을 32.1%, NLL을 5.094까지 낮췄지만, 그 대가로 재현율이 42.7%에서 21.4%로 절반 가까이 줄었다. 모델 로딩 시간을 제외한 평균 적합 시간은 균등 기억이 0.119초, 잔차 기억이 8.003초였다.

### 새로운 표현과 적대적 부정 질문 라우팅

신뢰도 게이트는 이전 버전의 긍정 6종과 부정 6종 질문 틀로 학습시켰다. 평가에는 학습에 쓰지 않은 새 긍정 4종과 적대적 부정 6종 질문 틀(근접 속성, 네임스페이스 변경, ID 변경 포함)을 64개 사무실 ID에 적용했다.

| 라우터 | 긍정 정확도 (%) | 부정 오수락률 (%) | 부정 예측 변경률 (%) |
|---|---:|---:|---:|
| 고정 임계값 (`fixed`) | 75.0 | 50.0 | 48.6 |
| 신뢰도 게이트 (`gate`) | 100.0 | 66.7 | 65.3 |

학습된 게이트는 새 패러프레이즈 정확도를 100%까지 올렸지만, 적대적 부정 질문을 잘못 받아들이는 비율도 50.0%에서 66.7%로 늘었다. 이 결과는 정밀도를 희생해 재현율만 높인 셈이어서, 보고서 스스로도 적대적 오수락 억제에 실패했다고 판정했다.

### SQLite 디스크 저장과 온라인 누적 갱신

합성 토큰 32,768개로 문맥 행 116,735개를 만들었다. 여기에 등록된 키와 미등록 키를 섞은 2,000건을 조회해 RAM과 SQLite 백엔드를 비교했다.[^ssd-cache]

| 백엔드 | 용량 (MiB) | 저장 시간 (초) | 열기 시간 (초) | 평균 조회 (µs) |
|---|---:|---:|---:|---:|
| RAM (`safetensors`) | 4.01 | 0.069 | 0.351 | 2.24 |
| SQLite (캐시 4 MiB) | 3.66 | 0.522 | 0.007 | 14.27 |

[^ssd-cache]: 로컬 파일시스템과 이미 채워진 OS 파일 캐시에서 측정한 값이며, 실제 SSD 처리량을 보증하는 수치는 아니다.

디스크 백엔드로 조회한 2,000건의 결과는 모두 RAM과 일치했고, 파일 열기 시간은 0.351초에서 0.007초로 줄었다. 64개 문서를 온라인 트랜잭션 8번에 걸쳐 누적 갱신하는 데는 0.074초가 걸렸다. 데이터베이스 생성 시간도 들어간 값이며, RAM 배치 적합은 0.012초였다. 데이터베이스를 다시 연 뒤 64개 프롬프트를 조회한 결과는 배치 학습 결과와 100% 일치했다.

### 중간 블록 개입 탐색 실험

시드 11 하나만 써서 14번 중간 블록과 29번 마지막 디코더 블록에서 주입 강도를 0.1, 1, 10으로 바꾸며 관찰했다.[^strength-sweep]

| 블록 | 강도 | 재현율 (%) | 대조 질문 변경률 (%) | Wiki 토큰 변경률 (%) | Wiki NLL |
|---|---:|---:|---:|---:|---:|
| 원본 (`base`) | 0 | 0.0 | 0.0 | 0.0 | 4.182 |
| 14 | 0.1 | 0.0 | 0.0 | 0.0 | 4.183 |
| 29 | 0.1 | 0.0 | 0.0 | 0.0 | 4.183 |
| 14 | 1 | 0.0 | 0.0 | 0.2 | 4.183 |
| 29 | 1 | 0.0 | 0.0 | 0.1 | 4.184 |
| 14 | 10 | 0.0 | 3.1 | 1.7 | 4.187 |
| 29 | 10 | 87.5 | 62.5 | 1.0 | 4.201 |

[^strength-sweep]: 강도 1과 10은 0.1 실행 결과를 본 뒤에 추가로 측정한 탐색 실험이다.

14번 중간 블록에서는 어떤 강도를 주어도 재현율이 0%에 머물렀다. 마지막 29번 블록에서 강도를 10까지 높였을 때만 재현율 87.5%가 나왔지만, 대조 질문 변경률도 62.5%로 급증했다. 저자는 중간 블록 개입 API를 기술적으로 실행할 수 있다는 점은 확인했다. 그러나 근사 주입만으로는 어느 블록에서든 재현율도, 국소성(다른 질문의 예측을 바꾸지 않는 성질)도 보장하지 못한다고 결론지었다.

## 같은 리포지터리의 후속 실험: ver.0.03의 의미 라우팅과 다중 토큰 보정

`paper/` 디렉터리의 보고서는 ver.0.02 시점의 기록으로 보존되어 있다. 저자는 같은 날 몇 시간 뒤에 리포지터리에 ver.0.03을 공개했다. ver.0.03에는 별도 벤치마크가 들어 있다. 보고서에서 드러난 두 가지 약점, 곧 높은 적대적 오수락률과 첫 토큰만 보정할 수 있다는 제약을 풀어 보려는 실험이다.

새 `SemanticIndex`는 다국어 MiniLM 임베딩에 능형 사영 행렬을 적용해 영어와 일본어 표현의 대응을 맞춘다. 이 행렬은 항등 행렬에 가깝도록 규제된다. 384차원 기준 계수는 147,456개이고, FP32로는 576 KiB다. 같은 숫자 버킷 내에서는 유사도가 높은 부정 예시를 채굴한다. `SemanticGate`는 점수 차이, 문자 겹침, 후보 분산, 대상과 속성의 불일치, 부정어 여부 등 특징 14개(절편 포함)로 로지스틱 회귀를 학습한다. 여기에 다중 토큰 연속 보정이 추가되었다. 등록된 정답 토큰 시퀀스를 따라 첫 토큰 이후에도 보정을 이어 가는 기능이다.

![독립 확인 테스트 640문항에서 ver.0.02와 ver.0.03의 검색 정확도, 첫 토큰 정답률, 오수락률, 대상 외 예측 변경률 비교](https://img.seosoyoung.eiaserinnys.me/images/engramer-sparse-residual-memory/v003-confirmation.png)
*독립 확인 테스트 640문항(긍정 256건, 동일 번호 부정 384건) 비교. 출처: Summer110622/Engramer (`benchmarks/figures/v003/confirmation.en.png`, MIT License).*

설정을 동결한 뒤 따로 독립 확인 테스트를 만들었다. 영어와 일본어 질문 40종(긍정 16종, 동일 번호 부정 24종)을 사무실 ID 16개에 적용한 640문항이다. 이 테스트에서 ver.0.03은 기본 임계값(0.5)으로 ver.0.02 논문 게이트보다 오수락을 크게 줄였다. 오수락은 320건(83.3%)에서 144건(37.5%)으로, 대상 외 예측 변경은 151건(39.3%)에서 54건(14.1%)으로 줄었다. 그러나 올바른 기억을 고른 건수는 208건(81.3%)에서 192건(75.0%)으로, 첫 토큰 정답은 104건(40.6%)에서 97건(37.9%)으로 함께 줄었다.

특히 일본어 긍정 128문항에서는 기억 검색에 96건 성공했지만, 정답 색상을 영어 1토큰으로 출력한 것은 2건에 그쳤다. 반면 영어 질문에서는 검색에 성공한 96건 가운데 95건이 정답으로 이어졌다. 검증 데이터에서 오수락률이 5% 이하가 되도록 제한한 설정도 시험했다. 이 설정에서 확인 테스트 오수락은 32건(8.3%)으로 줄었지만, 검색 성공률은 25.0%(256건 중 64건), 첫 토큰 정답은 0.8%(256건 중 2건)로 급락했다.

숫자 ID 없이 10개국을 한 버킷에 묶고 각국의 수도를 찾게 하는 검색 실험도 했다. 여기서 일본어 검색은 43.3%에서 83.3%로 개선됐다. 반면 영어 검색은 23.3%에서 16.7%로 내려갔고, 미등록 국가 오수락도 0건에서 3건(18.8%)으로 늘었다.

![보정 강도별 3토큰 완전 일치율과 대상 외 출력 변경률 비교](https://img.seosoyoung.eiaserinnys.me/images/engramer-sparse-residual-memory/v003-continuation.png)
*16건의 3토큰 정답을 대상으로 한 다중 토큰 생성 실험. 강도 1.5와 2.0은 기본 실행 확인 후 수행한 사후 민감도 검증이다. 출처: Summer110622/Engramer (`benchmarks/figures/v003/continuation.en.png`, MIT License).*

3토큰 정답 16건을, 매번 확률이 가장 높은 토큰을 고르는 탐욕 생성(greedy)으로 시험했다. 질문은 영어 32건과 일본어 32건, 모두 64건이다. 첫 토큰만 보정하면 3토큰 완전 일치는 64건 중 0건에 그쳤다. 등록된 정답 경로를 따라 연속 보정하는 기능을 켜자 기본 강도 1.0에서 64건 중 35건(54.7%, 영어 32건 중 32건, 일본어 32건 중 3건)이 맞았다. 강도를 1.5와 2.0으로 높이자 64건 모두 완전 일치했다. 대신 강도를 1.5 이상으로 올리면 대상 외 출력 변경도 64건 중 30건(46.9%)에서 32건(50.0%)으로 늘어난다.

확인 테스트에서는 절제 실험(ablation)도 했다. 능형 사영이나 부정 채굴을 하나씩 빼고 임계값을 다시 맞춰 보았다. 그 조건의 집계 결과는 모든 기능을 켠 기본 임계값 설정과 같았다. 따라서 두 구성 요소가 각각 단독으로 낫다는 근거는 확인되지 않았다.

## 저자가 정리한 한계와 주의점

저자는 보고서와 README에서 다음 여섯 가지 한계를 직접 열거했다.

- **합성 단문 과제**: 모든 통제 실험은 1토큰(또는 3토큰) 합성 사실 재현만 측정하며, 다단계로 사실을 연결하는 추론이나 긴 문맥 과제 성능은 평가하지 않았다.
- **접미사 분포 괴리**: 잔차 적합은 짧은 접미사만 따로 순전파를 돌려 기준 분포 $q$를 얻는다. 이 때문에 기준 분포 $q$가 긴 전체 프롬프트를 입력했을 때의 모델 분포와 달라질 수 있다.
- **서로 닮은 라우팅 학습 데이터**: 게이트 학습에 쓴 질문 틀은 수가 적고 서로 비슷해서, 처음 보는 문장이나 대조 표현("이전 색은 알았고 현재 색은 무엇인가")에서는 잘못 거절하거나 잘못 받아들이는 일이 생긴다.
- **LoRA 보호가 미치는 범위**: 앵커 보호는 넣은 대조 프롬프트의 점수 변화만 줄일 뿐 일반 지식이 보존된다는 보장은 아니다. 입력과 출력 임베딩이 묶인(tied) 모델에는 LoRA를 병합하면 안 된다.
- **온라인 갱신의 커지는 저장 용량과 빠진 기능**: 온라인 데이터베이스는 임계값 미만의 원시 전이 빈도까지 모두 저장해 용량이 계속 커지며, 온라인 잔차 적합과 기억 망각 기능은 없다.
- **민감 데이터 노출**: 저장된 기억 파일과 의미 인덱스에는 원문 프롬프트, 빈도, 임베딩 벡터가 그대로 담긴다. 비공개 데이터로 학습했다면 이 파일들을 외부에 공개하지 않도록 보호해야 한다.

![치비 서소영이 양팔 저울을 보며 고개를 갸웃하는 흑백 라인아트 삽화. 왼쪽 접시의 하늘색 기억 카드 묶음은 내려가고 오른쪽 접시의 하늘색 방패는 올라가 있다.](https://img.seosoyoung.eiaserinnys.me/images/engramer-sparse-residual-memory/chibi-02-tradeoff-scale.png)

## 가장 흥미로운 지점

개인 연구자가 공개하는 실험 리포지터리에서는 CPU에서 0.1초 만에 기억을 만들었다거나 재현율 100%를 냈다는 식의 좋은 수치부터 내세우기 쉽다. 이 보고서의 저자는 실패와 상충 관계까지 측정해 원시 CSV와 함께 그대로 공개했다. 학습된 신뢰도 게이트가 적대적 오수락을 줄이지 못했다는 판정을 숨김없이 적었다. 앵커 보호 LoRA에서 재현율이 절반 가까이 줄어든 수치와 14번 중간 블록 개입의 재현율 0%도 표에 남겼다. 후속 ver.0.03의 절제 결과도 빼놓지 않았다. 사영 행렬과 부정 채굴을 각각 빼고 임계값을 다시 맞추면 같은 점수가 나왔다는 결과다.

기술적으로는, 등록된 접미사가 그대로 일치하는 조건에서는 역전파 없이도 실용적인 수치가 나온다. 재현율 100%, 자연어 변경률 1.4%, SQLite를 여는 시간 7밀리초다. 그러나 의미 라우팅과 LoRA 내보내기에서는 사정이 달라진다. 의미 라우팅은 표현이 바뀐 질문까지 받아들이는 방식이고, LoRA 내보내기는 희소 기억을 공유 저랭크 가중치로 압축하는 방식이다. 재현율을 높이려 들면 무관한 질문의 오작동이 함께 늘어난다. 반대로 오작동을 엄격히 막는 설정에서는 재현율이 크게 떨어진다. 작은 모델과 재현 가능한 코드로, 역전파 없는 국소 기억의 가능성과 한계를 있는 그대로 측정한 기록이다.

## 출처

Okamoto hiroki, 「Engramer: Backpropagation-Free Sparse Residual Memory for Language Model Adaptation」, 2026년 12월 18일 공개(기술 보고서 ver.0.02, 미투고 연구 초고, MIT License).

- 원문 (기술 보고서 디렉터리): <https://github.com/Summer110622/Engramer/tree/main/paper>
- 프로젝트 리포지터리 (ver.0.03 포함): <https://github.com/Summer110622/Engramer>
- ver.0.03 실험 프로토콜 및 실측 보고서: <https://github.com/Summer110622/Engramer/blob/main/benchmarks/VER003.md>, <https://github.com/Summer110622/Engramer/blob/main/Engramer_v0.03_results_ja.md>

삽화는 커버 한 장과 본문 두 장, 모두 세 장이다. 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 `gpt-image-2.6-flare`로 따로 생성했다.
