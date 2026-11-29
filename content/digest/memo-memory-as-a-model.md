---
title: "MeMo: Memory as a Model"
date: 2026-11-29T09:30:00+09:00
tags: ["논문 리뷰", "RAG", "메모리", "LLM", "벤치마크"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "MeMo는 외부 말뭉치를 벡터 색인으로 검색하는 대신, 5단계 반영 질의응답으로 합성해 소형 기억 모델의 가중치에 학습시키는 프레임워크다. 고정된 상위 추론 모델이 3단계 다중 턴 프로토콜로 이 기억 모델에 질의해 답을 도출한다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/memo-memory-as-a-model/fig1-overview.png"
  alt: "MeMo 전체 파이프라인 도식. 왼쪽은 학습 단계로, 생성 모델이 말뭉치에서 단서 추출, 통합, 검증, 개체 부각, 문서 간 합성을 거쳐 반영 QA를 만들고 이것으로 기억 모델을 학습시킨다. 오른쪽은 추론 단계로, 고정된 상위 실행 모델이 기반 확보, 개체 식별, 정답 탐색의 3단계 다중 턴 프로토콜로 기억 모델에 질의한다."
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/memo-memory-as-a-model/fig1-overview.png"
---

## 3줄 요약

1. 2026년 5월 싱가포르국립대(NUS), MIT CSAIL, 도쿄대, Liquid AI, A\*STAR 공동 연구진이 발표한 <strong>MeMo(Memory as a Model, arXiv:2605.15156)</strong>는 외부 말뭉치의 지식을 소형 전용 언어 모델(Memory model)의 가중치에 학습시키고, 가중치가 고정된 상위 대형 언어 모델(Executive model)이 다중 턴 대화로 이 기억 모델에 질의해 답을 얻는 이중 모델 아키텍처다.
2. 생성 모델은 원문 말뭉치를 5단계 파이프라인으로 가공해 독립된 질의응답과 문서 간 연결을 담은 반영(reflections) 데이터셋을 만든다. 추론할 때는 상위 모델이 기반 확보(Grounding), 개체 식별(Entity identification), 정답 탐색(Answer seeking)의 3단계 프로토콜로 기억 모델에 반복해서 질문하고, 원문이나 검색 색인 없이 답을 조합한다.
3. 장문 서사 이해 벤치마크인 NarrativeQA에서 Gemini-3-Flash와 결합한 MeMo는 53.58%의 정확도를 기록해, 그래프 기반 검색 기법인 HippoRAG2(23.21%)의 두 배 이상이었다. 말뭉치에 정답과 무관한 방해 문서를 근거 문서만큼 추가한 실험에서도 검색 기반 기법들이 최대 6.22%p 정확도를 잃은 동안 MeMo는 표준편차 이내의 일관된 성적을 지켰다.

## 고정된 언어 모델에 새 지식을 통합하는 네 가지 방식

사전학습이 끝난 대형 언어 모델은 가중치가 고정된 정적 산출물이다. 사전학습 시점 이후에 발표된 임상 진료 지침이나 최신 판례, 기업의 비공개 문서를 모델이 참조하게 만들려면 외부 지식을 추론 과정에 통합하는 별도의 장치가 필요하다. 논문은 기존 지식 통합 접근법을 비모수, 모수, 잠재 기억의 세 갈래로 정리하며 각 방식이 겪는 병목을 대조한다.

첫째는 검색 증강 생성(RAG)과 인컨텍스트 러닝(ICL)을 포함하는 **비모수(non-parametric) 방식**이다. 모델 가중치를 건드리지 않고 추론 시점에 관련 문서를 프롬프트에 넣어 주므로 블랙박스 API 모델과도 바로 결합할 수 있다. 그러나 컨텍스트 윈도우 크기에 제약이 따르고, 여러 문서에 분산된 단서를 종합해야 하는 다중 홉(multi-hop) 추론에서 성능이 급격히 떨어진다. 또한 검색 풀에 관련 없는 방해 문서(distractor)가 섞이면 엉뚱한 문맥이 프롬프트에 들어가 응답 품질이 떨어진다.

둘째는 추가 사전학습(CPT)이나 지도 미세조정(SFT)으로 새 말뭉치를 모델 가중치에 직접 학습시키는 **모수(parametric) 방식**이다. 외부 검색 색인이 필요 없고 말뭉치가 커져도 모델 크기가 일정하게 유지된다. 하지만 거대 모델을 반복해서 학습시키는 연산 비용이 막대하다. 새 지식을 학습하다 보면 기존 추론 능력이나 안전 정렬이 손상되는 치명적 망각(catastrophic forgetting)도 일어난다. 가중치가 공개되지 않은 상용 폐쇄형 모델에는 적용할 수도 없다.

셋째는 문서를 소프트 토큰(soft tokens)이나 학습된 KV 캐시 같은 압축 표현으로 바꾸는 **잠재 기억(latent memory) 방식**이다. AutoCompressor, Gist 토큰, ICAE, Cartridges 등이 여기에 속한다. 그러나 압축된 잠재 표현은 그것을 만든 특정 모델의 내부 표현 공간에 종속되어 있다(representation coupling). 따라서 다른 모델 계열이나 텍스트 입출력만 제공하는 블랙박스 API 모델로는 이전해 쓸 수 없다.

| 지식 통합 방식 | 상위 LLM 가중치 고정 | 검색 색인 불필요 | 블랙박스 API 호환 | 치명적 망각 방지 | 말뭉치 무관 고정 크기 기억 | 이종 LLM 간 이전 가능 |
|---|---|---|---|---|---|---|
| **비모수 (RAG, ICL)** | O | X | O | O | X | O[^rag-transfer] |
| **모수 (CPT, SFT)** | X | O | X | X | O | X |
| **잠재 기억 (Gist, ICAE 등)** | O | O | X | O | X[^latent-size] | X |
| **MeMo (제안 기법)** | **O** | **O** | **O** | **O** | **O** | **O** |

연구진이 제안하는 **MeMo**는 기억과 추론을 두 개의 분리된 언어 모델로 역할 분담해 세 패러다임의 장점을 결합한다. 대상 말뭉치의 지식은 상위 모델보다 훨씬 작은 전용 모델인 <strong>기억 모델(Memory model, $\mathcal{M}_{\varphi}$)</strong>의 가중치에 모수 방식으로 학습시킨다. 추론과 최종 답변 종합은 가중치가 고정된 <strong>상위 실행 모델(Executive model, $\mathcal{M}_{\theta}$)</strong>이 맡는다. 두 모델은 자연어 질의응답만으로 소통하므로 상위 모델의 가중치나 출력 로짓(logits)에 접근할 필요가 없다. 한 번 학습한 기억 모델은 오픈웨이트 모델과 상용 API 모델 어디에나 플러그 앤 플레이 방식으로 연결할 수 있다.

## 5단계 반영 질의응답 데이터 합성 파이프라인

기억 모델이 추론 시점에 원문 문서를 보지 않고도 처음 보는 여러 질문에 정확히 답하려면, 학습 단계에서 말뭉치의 지식을 서로 조합할 수 있는 형태로 가중치에 익혀 두어야 한다. 원문 텍스트를 그대로 학습하거나 단순 패러프레이징이나 무작위 질의응답 샘플링만 적용하면, 여러 문서에 걸친 관계는 연결하지 못하고 표면 문장만 암기하게 된다.

이를 해결하기 위해 연구진은 고정된 생성 모델(Generator model, $\mathcal{M}_{\text{gen}}$)을 활용해 원문 말뭉치 $\mathcal{D}$로부터 <strong>반영(reflections)</strong>이라 부르는 합성 질의응답 데이터셋 $\mathcal{Q}_{\text{final}}$을 구축한다. 반영 데이터셋은 5단계 파이프라인으로 생성된다. 이 파이프라인은 앞으로 어떤 질문이 들어올지 모르는 상태에서도 단일 문서 내부의 정보와 문서 간 연결 관계를 여러 각도에서 드러내도록 설계되었다[^no-watermark].

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 340" role="img" aria-label="MeMo의 5단계 반영 QA 데이터 합성 파이프라인과 3단계 다중 턴 추론 프로토콜 구조 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="340" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="688" height="148" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="38" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">학습 단계: 생성 모델(Generator)의 5단계 반영(Reflection) QA 합성 및 기억 모델 SFT</text>
  <rect x="28" y="52" width="118" height="68" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="38" y="74" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. 단서 추출</text>
  <text x="38" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">직접 및 간접 추출</text>
  <text x="38" y="111" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Q_dir, Q_indir</text>
  <line x1="146" y1="86" x2="160" y2="86" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="162" y="52" width="118" height="68" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="172" y="74" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. 정보 통합</text>
  <text x="172" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">공통 맥락 병합</text>
  <text x="172" y="111" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Q_con</text>
  <line x1="280" y1="86" x2="294" y2="86" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="296" y="52" width="122" height="68" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="306" y="74" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">3. 완결성 검증</text>
  <text x="306" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">모호한 참조 재작성</text>
  <text x="306" y="111" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Q_ver</text>
  <line x1="418" y1="86" x2="432" y2="86" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink)"/>
  <rect x="434" y="52" width="122" height="68" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="444" y="74" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. 개체 부각</text>
  <text x="444" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">역방향 개체 조회</text>
  <text x="444" y="111" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Q_ent</text>
  <line x1="556" y1="86" x2="570" y2="86" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="572" y="52" width="120" height="68" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="580" y="74" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">5. 문서 간 합성</text>
  <text x="580" y="94" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">수렴 단서와 평행 속성</text>
  <text x="580" y="111" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">Q_cross → SFT</text>
  <text x="28" y="148" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">최종 학습 데이터 Q_final = Q_ver ∪ Q_ent ∪ Q_cross (원문 문맥 없이 질문만으로 답변 토큰 예측 손실 최소화)</text>
  <rect x="16" y="176" width="688" height="148" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="198" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">추론 단계: 고정된 상위 모델(Executive)과 기억 모델(Memory)의 3단계 다중 턴 프로토콜</text>
  <rect x="28" y="212" width="206" height="72" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="40" y="234" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Stage 1. 기반 확보 (1턴)</text>
  <text x="40" y="254" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">질문을 K개 단일 제약으로 분해</text>
  <text x="40" y="272" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">기억 모델이 문맥 공유 없이 응답</text>
  <line x1="234" y1="248" x2="254" y2="248" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="256" y="212" width="206" height="72" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="268" y="234" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">Stage 2. 개체 식별 (최대 7턴)</text>
  <text x="268" y="254" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">후보 개체 압축 및 불확실성 추적</text>
  <text x="268" y="272" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">단일 개체 e★ 확정 (Q_ent 활용)</text>
  <line x1="462" y1="248" x2="482" y2="248" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc)"/>
  <rect x="484" y="212" width="208" height="72" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="496" y="234" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">Stage 3. 정답 탐색 (최대 8턴)</text>
  <text x="496" y="254" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">확정 개체 기반 세부 근거 질의</text>
  <text x="496" y="272" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">오류 시 개체 피벗 후 최종 답변 종합</text>
  <text x="28" y="308" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">기억 모델 응답은 말뭉치 크기와 무관한 짧은 자연어 조각이므로 추론 시점의 조회 비용이 일정하게 유지된다.</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 610" role="img" aria-label="MeMo의 5단계 반영 QA 데이터 합성 파이프라인과 3단계 다중 턴 추론 프로토콜 구조 도식 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="610" fill="var(--bg-2)"/>
  <rect x="14" y="14" width="322" height="290" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="26" y="38" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">학습 단계: 5단계 반영 QA 합성</text>
  <rect x="26" y="50" width="298" height="42" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="76" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">1. 단서 추출 (직접 Q_dir, 간접 Q_indir)</text>
  <rect x="26" y="98" width="298" height="42" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="124" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">2. 정보 통합 (공통 맥락 병합 Q_con)</text>
  <rect x="26" y="146" width="298" height="42" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="172" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">3. 완결성 검증 (단독 이해 가능 Q_ver)</text>
  <rect x="26" y="194" width="298" height="42" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="220" font-family="var(--sans)" font-size="14.5" fill="var(--ink)">4. 개체 부각 (역방향 조회 Q_ent)</text>
  <rect x="26" y="242" width="298" height="48" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="36" y="264" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">5. 문서 간 합성 (Q_cross) → SFT 학습</text>
  <text x="36" y="283" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">Q_final = Q_ver ∪ Q_ent ∪ Q_cross</text>
  <rect x="14" y="318" width="322" height="278" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="26" y="342" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">추론 단계: 3단계 다중 턴 프로토콜</text>
  <rect x="26" y="356" width="298" height="64" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="378" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--ink)">Stage 1. 기반 확보 (1턴)</text>
  <text x="36" y="402" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">질문을 K개 하위 질문으로 분해해 독립 질의</text>
  <line x1="175" y1="420" x2="175" y2="434" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="26" y="436" width="298" height="64" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="36" y="458" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">Stage 2. 개체 식별 (최대 7턴)</text>
  <text x="36" y="482" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">추적 질문으로 후보 압축 및 단일 개체 확정</text>
  <line x1="175" y1="500" x2="175" y2="514" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="26" y="516" width="298" height="64" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="538" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--ink)">Stage 3. 정답 탐색 및 종합 (최대 8턴)</text>
  <text x="36" y="562" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">확정 개체 기준 세부 근거 수집 후 답변 종합</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">MeMo의 두 단계 작동 흐름. 학습 시점에는 5단계 합성 파이프라인으로 반영 QA 데이터셋을 구축해 기억 모델을 미세조정하고, 추론 시점에는 3단계 프로토콜로 기억 모델에 질의한다.</figcaption>
</figure>

생성 모델이 수행하는 5단계 데이터 합성 파이프라인의 단계별 입출력과 설계 목적은 아래와 같다[^chunking].

| 합성 단계 | 생성 집합 | 작동 방식과 학습 신호 |
|---|---|---|
| **1단계: 단서 추출** | $\mathcal{Q}_{\text{dir}}, \mathcal{Q}_{\text{indir}}$ | 각 문서 청크에서 명시적 단서를 뽑는 직접 추출($\mathcal{Q}_{\text{dir}}$)과 암묵적 함의를 도출하는 간접 추출($\mathcal{Q}_{\text{indir}}$)을 병렬 실행한다. |
| **2단계: 정보 통합** | $\mathcal{Q}_{\text{con}}$ | 동일 청크 내부에서 인물, 시기, 관계 유형 등 공통 맥락을 공유하는 문답들을 복합 질문($\mathcal{Q}_{\text{mrg}}$)으로 병합해 $\mathcal{Q}_{\text{con}}$을 구성한다. |
| **3단계: 완결성 검증** | $\mathcal{Q}_{\text{ver}}$ | 원문 청크 없이 단독으로 답할 수 있는지 검사한다. 미해결 대명사("그들이 무엇을 제안했는가?")나 암묵적 참조는 원문을 참조해 재작성하고 모호한 쌍은 폐기한다. |
| **4단계: 개체 부각** | $\mathcal{Q}_{\text{ent}}$ | "A는 B이다"를 배운 모델이 "B는 누구인가"에 답하지 못하는 역전 저주(reversal curse)를 막기 위해, 개체의 속성과 관계로 개체 이름을 묻는 역방향 QA를 생성한다. |
| **5단계: 문서 간 합성** | $\mathcal{Q}_{\text{cross}}$ | 연관 문서 그룹 $G_i$ 전체에서 한 개체를 지목하는 수렴 단서(converging clues)와 여러 개체가 공유하는 평행 속성(parallel properties)을 합성한다. |

최종 학습 데이터셋은 $\mathcal{Q}_{\text{final}} = \mathcal{Q}_{\text{ver}} \cup \mathcal{Q}_{\text{ent}} \cup \mathcal{Q}_{\text{cross}}$로 구성된다. 실험에서 생성 모델(Qwen2.5-32B-Instruct)이 합성한 최종 질의응답 쌍의 규모는 BrowseComp-Plus에서 163만 9,995쌍, NarrativeQA에서 127만 6,676쌍, MuSiQue에서 66만 4,762쌍에 달한다. 기억 모델은 원문 문서를 보지 못한 채 질문 $q_i$와 직전까지 생성된 답변 토큰만으로 다음 토큰을 예측하며, 이 예측 손실(next-token prediction loss)을 줄이도록 3에포크 동안 지도 미세조정(SFT)을 받는다.

| 파이프라인 제거 조건 (LOO Ablation) | NarrativeQA 데이터 비율 | NarrativeQA 정확도 (%) | MuSiQue 데이터 비율 | MuSiQue 정확도 (%) |
|---|---|---|---|---|
| **전체 단계 적용 (Baseline)** | 1.000× | 24.00 ± 0.20 | 1.000× | 42.90 ± 1.39 |
| **1a단계(직접 추출) 제거** | 0.434× | 20.48 ± 0.90 | 0.381× | 30.00 ± 0.17 |
| **1b단계(간접 추출) 제거** | 0.598× | 22.98 ± 1.04 | 0.651× | 37.33 ± 0.25 |
| **2단계(정보 통합) 제거** | 0.739× | 24.69 ± 1.10 | 0.621× | 37.10 ± 1.76 |
| **3단계(완결성 검증 및 재작성) 제거** | 2.078× | **28.90 ± 0.86** | 1.128× | 41.70 ± 0.78 |
| **4단계(개체 부각) 제거** | 0.378× | 23.21 ± 1.56 | 0.501× | 39.10 ± 0.02 |
| **5단계(문서 간 합성) 제거** | 0.002× | 6.37 ± 0.39 | 0.195× | 24.17 ± 0.25 |

논문 부록 E의 단계별 절제 실험(Leave-One-Out Ablation)에서 전체 정확도를 가장 크게 좌우한 단계는 **5단계 문서 간 합성**이었다. 기억 모델로 Qwen2.5-1.5B-Instruct를, 상위 모델로 Qwen2.5-32B-Instruct를 썼을 때 5단계를 빼면 최종 학습 데이터가 NarrativeQA에서 0.002배, MuSiQue에서 0.195배로 줄어들고, 정확도는 각각 24.00%에서 6.37%로, 42.90%에서 24.17%로 급락한다.

한편 **3단계 완결성 검증**을 제거하면 두 벤치마크의 정확도 변화가 정반대로 나타났다. 위키백과 기반인 MuSiQue에서는 모호한 질문이 국소적이어서 3단계 필터가 불량 쌍을 걸러내는 데 도움이 되었다(제거하면 42.90%에서 41.70%로 하락). 반면 장편 소설과 영화 각본을 다루는 NarrativeQA에서는 여러 문단에 걸친 대명사와 시간 참조가 서사 장르의 고유한 특성이라, 재작성 루프가 도리어 엉뚱한 내용을 보태 원본 질의응답을 오염시켰다. 이 때문에 NarrativeQA에서는 3단계를 빼자 학습 데이터가 2.078배로 늘었고 정확도도 24.00%에서 28.90%로 올랐다. 대명사와 생략 참조를 문단 내부에서 바로 특정할 수 있는 도메인일수록 3단계 완결성 검증의 필터링 효과가 뚜렷하게 나타난다.

## 3단계 다중 턴 추론 프로토콜과 보조 교정 메커니즘

추론 시점에 복합 질문을 기억 모델에 단번에 던지면(single-turn), 첫 질문이 빗나가도 질문을 고쳐 물을 수도, 새로 등장한 후보 개체를 추적할 수도 없어 성능이 크게 떨어진다. 상위 모델이 단계 구분 없이 이전 문답 이력만 참조해 후속 질문을 이어 가는 비구조화 다중 턴(unstructured multi-turn)에서는 질의 횟수를 15턴에서 50턴으로 세 배 이상 늘려 보아도 세 벤치마크의 정확도 증가분이 0.44%p에서 1.34%p 사이에 머물며 일찍 포화되었다.

연구진은 숙련된 분석가가 낯선 지식 베이스를 캐묻는 과정을 본떠 추론 파이프라인을 3단계로 구성했다. 단계마다 탐색과 결정론적 응답의 비중이 달라지도록 샘플링 온도(temperature)와 턴 예산, 실패를 바로잡는 보조 함수를 서로 다르게 배정했다.

| 추론 단계 및 예산 | 모델별 샘플링 온도 | 작동 절차와 실패 제어 보조 함수 |
|---|---|---|
| **Stage 1: 기반 확보 (1턴)** | 상위 0.4 / 기억 0.1 | 상위 모델이 질문 $q$를 $K$개의 단일 식별 제약 하위 질문으로 분해하고, 기억 모델이 문맥 공유 없이 각각 독립적으로 답해 기초 단서 $\{m_1, \dots, m_K\}$를 반환한다. |
| **Stage 2: 개체 식별 (최대 7턴)** | 상위 0.4 / 기억 0.1 | 1단계 응답을 바탕으로 추적 질문을 반복해 후보 개체를 단일 개체 $e^\star$로 압축한다. **연속된 불확실 응답을 기록하는 추적기**가 응답 실패 횟수를 집계해 후보를 가지치기하고, 미확정 종료 시 **최적 후보 선택기**가 1순위 후보를 잠정 추정치 표시와 함께 3단계로 전달한다. |
| **Stage 3: 정답 탐색 및 종합 (최대 8턴)** | 상위 1.0 (종합 0.3) / 기억 0.3 | 확정 개체 $e^\star$를 조건으로 다양한 뒷받침 근거를 질의해 최종 답변 $\hat{a}$를 종합한다. 탐색 도중 2단계 개체가 틀린 것으로 드러나면 **개체 피벗 교정**으로 대상 개체를 교체한다. |

논문의 표 16에서 비구조화 50턴 설정이 BrowseComp-Plus 48.67%, MuSiQue 40.57%에 머문 것과 비교하면, 구조화 3단계 다중 턴(개체 식별 7턴, 정답 탐색 8턴)은 각각 54.22%(+5.55%p)와 48.30%(+7.73%p)까지 정확도를 높였다. 서사 전체의 흐름을 묻는 NarrativeQA에서는 특정 개체 하나를 지목하는 2단계가 거의 쓰이지 않는다. 이 때문에 정답 탐색 예산을 15턴으로 늘렸을 때 27.76%로 가장 높은 점수가 나왔다. 반대로 다중 홉 개체 추적이 핵심인 BrowseComp-Plus와 MuSiQue에서는 정답 탐색을 15턴으로 늘리면 기억 모델의 오류 응답이 누적되거나 섣부른 개체 피벗이 일어나, 8턴 설정보다 점수가 소폭 낮아졌다.

| 추론 평가 프로토콜 설정 (상위 Qwen2.5‑32B / 기억 Qwen2.5‑14B) | BrowseComp‑Plus (%) | NarrativeQA (%) | MuSiQue (%) |
|---|---|---|---|
| **단일 턴 평가 (Single‑turn)** | 32.56 ± 1.58 | 24.80 ± 0.20 | 37.57 ± 1.15 |
| **비구조화 다중 턴 (15턴)** | 47.33 ± 0.88 | 26.73 ± 2.17 | 40.13 ± 1.12 |
| **비구조화 다중 턴 (50턴)** | 48.67 ± 1.00 | 27.19 ± 0.71 | 40.57 ± 0.31 |
| **구조화 3단계 다중 턴 (개체 식별 7턴 + 정답 탐색 8턴)** | **54.22 ± 0.84** | 26.39 ± 1.75 | **48.30 ± 1.25** |
| **구조화 3단계 다중 턴 (개체 식별 7턴 + 정답 탐색 15턴)** | 51.44 ± 2.41 | **27.76 ± 0.20** | 47.57 ± 0.95 |

## 3대 벤치마크 성적과 플러그 앤 플레이 확장성

연구진은 추론 성격이 서로 다른 세 가지 영어 지식 집약 벤치마크에서 MeMo를 평가했다. **BrowseComp-Plus**는 다중 문서 검색과 다중 홉 추론을 요구하는 심층 조사 벤치마크다. 평가 질문은 300개이며, 근거 문서 1,775개와 비영어 문서를 제외한 방해 문서 1,766개를 합쳐 총 3,541개 문서를 사용한다. **NarrativeQA**는 장편 소설과 영화 각본 전문에 걸친 서사 이해를 평가하며, 문서 10편(중앙값 65,925토큰)에 대한 질문 293개를 다룬다. **MuSiQue**는 여러 위키백과 단락에 걸친 2홉에서 4홉까지의 추론을 연결하는 능력을 평가한다. 질문 1,000개에 대해 근거 문서 2,648개와 방해 문서 2,648개를 합쳐 총 5,296개 문서를 사용한다.

비교 대상(baselines)으로는 어휘 검색인 **BM25**, 밀집 벡터 검색인 **NV-Embed-V2**, 최신 그래프 기반 RAG인 **HippoRAG2**, 그리고 학습된 KV 캐시를 상위 모델에 적재하는 잠재 기억 기법인 **Cartridges**를 선정했다. 검색 기법들은 상위 $k=9$개 문서를 가져오되 컨텍스트 윈도우를 초과하면 $k$를 줄이는 적응형 백오프를 적용했다. 또한 문맥을 전혀 주지 않는 **No Context**와 정답 근거 문서만 골라 프롬프트에 넣어 주는 경험적 상한선인 **Perfect Retrieval**을 함께 측정했다. MeMo의 생성 모델로는 Qwen2.5-32B-Instruct(YaRN RoPE 스케일링으로 131K 컨텍스트 지원)를, 기억 모델로는 Qwen2.5-14B-Instruct를 썼다. 추론 시점의 상위 실행 모델은 오픈웨이트인 **Qwen2.5-32B-Instruct**와 상용 모델인 **Gemini-3-Flash** 두 가지를 번갈아 연결했다. Qwen은 3회 실행의 평균과 표준편차, Gemini는 1회 실행 측정치다. 채점은 DeepEval 프레임워크에서 Gemini-2.5-Flash-Lite가 정답 여부를 이진으로 판정하는 방식으로 했다.

| 방법 (기억 모델: Qwen2.5‑14B‑Instruct) | BrowseComp‑Plus (Qwen32B / Gemini3F) | NarrativeQA (Qwen32B / Gemini3F) | MuSiQue (Qwen32B / Gemini3F) |
|---|---|---|---|
| *No Context (문맥 미제공 하한)* | *0.00% / 1.33%* | *5.35% / 26.62%* | *17.03% / 41.80%* |
| *Perfect Retrieval (완벽 검색 상한)* | *79.67% / 88.33%* | *51.42% / 60.41%* | *62.83% / 73.00%* |
| **BM25 (어휘 검색)** | 1.11% / 27.00% | 10.24% / 14.33% | 20.00% / 23.20% |
| **NV‑Embed‑V2 (밀집 벡터 검색)** | 50.67% / 57.00% | 20.59% / 26.62% | 37.47% / 46.60% |
| **HippoRAG2 (그래프 기반 RAG)** | **56.11%** / 66.33% | 21.39% / 23.21% | 42.17% / 57.00% |
| **Cartridges (학습된 KV 캐시)**[^cartridges] | 0.00% / 해당 없음 | 3.75% / 해당 없음 | 8.57% / 해당 없음 |
| **MeMo (제안 기법)** | 54.22% / **66.67%** | **26.85%** / **53.58%** | **48.30%** / **60.20%**[^musique-typo] |

첫째, 문서 전체에 분산된 서사와 다중 단서를 종합해야 하는 **NarrativeQA와 MuSiQue에서 MeMo는 두 상위 모델 모두에서 기존 검색 기법들보다 정확도가 높았다.** 장편 소설을 다루는 NarrativeQA에 Gemini-3-Flash를 연결했을 때 HippoRAG2는 23.21%에 머물렀고, NV-Embed-V2가 기록한 26.62%는 문맥을 전혀 주지 않은 No Context 조건에서 나온 점수와 똑같았다. MeMo는 <strong>53.58%</strong>를 기록해 검색 베이스라인의 두 배 이상이었고, 완벽 검색 상한선(60.41%)의 88.7%에 해당한다. 검색 시스템은 관련 단락 몇 개는 찾아내도 책 한 권에 걸친 인물 관계와 사건의 인과를 한 번에 종합하지는 못한다. MeMo는 학습할 때 5단계 문서 간 합성으로 이 관계들을 미리 기억 모델에 압축해 두었기 때문에 가능했다.

둘째, **BrowseComp-Plus에서는 상위 모델의 추론 능력에 따라 우위가 달라졌다.** Gemini-3-Flash에서는 MeMo가 66.67%로 HippoRAG2(66.33%)와 NV-Embed-V2(57.00%)보다 모두 높았지만, Qwen2.5-32B-Instruct에서는 54.22%로 HippoRAG2(56.11%)보다 1.89%p 낮았다. 논문의 표 13을 보면 문맥 없이 질문만 주었을 때(No Context) Qwen은 0.00%, Gemini는 1.33%밖에 맞히지 못해, BrowseComp-Plus가 묻는 정답들은 두 상위 모델의 사전학습 지식에 아예 없었음이 드러난다. 따라서 원문 구절을 그대로 가져오는 직접 검색이 유리한 환경이고, 지식을 가중치로 압축하는 모수 방식은 구조적으로 약간 불리한 영역이다.

셋째, **기억 모델을 다시 학습하지 않고 상위 추론 모델만 교체해도 정확도가 크게 오른다.** Qwen2.5-32B-Instruct로 합성한 데이터로 Qwen2.5-14B 기억 모델을 한 번 학습해 두었다. 이 기억 모델은 그대로 두고 추론 시점의 상위 실행 모델만 Qwen2.5-32B-Instruct에서 Gemini-3-Flash로 바꾸자, 세 벤치마크 모두에서 큰 폭의 정확도 상승이 확인되었다. 프론티어 추론 모델이 좋아질수록 기억 모델을 다시 학습하는 비용 없이도 시스템 전체의 정확도가 함께 올라간다.

| 벤치마크 (기억 모델: Qwen2.5‑14B 고정) | 상위 모델: Qwen2.5‑32B‑Instruct | 상위 모델: Gemini‑3‑Flash | 기억 모델 재학습 없는 향상폭 |
|---|---|---|---|
| **BrowseComp‑Plus (300문항)** | 54.22 ± 0.84% | **66.67%** | **+12.45%p** |
| **NarrativeQA (293문항)** | 26.85 ± 0.39% | **53.58%** | **+26.73%p (약 2.0배)** |
| **MuSiQue (1,000문항)** | 48.30 ± 1.25% | **60.20%** | **+11.90%p** |

## 검색 잡음 저항성과 기억 모델 스케일링

현실의 기업 문서 저장소에는 질문과 무관한 문서가 대량으로 섞여 있다. 연구진은 정답 근거 문서 수($N$, BrowseComp-Plus는 1,775개, MuSiQue는 2,648개)의 배수로 무관한 방해 문서(negative distractors)를 말뭉치에 추가하면서 정확도 변화를 측정했다. 논문 본문의 기본 실험은 근거 문서와 같은 수의 방해 문서를 넣은 $1\times N$ 조건이다. 여기에 방해 문서가 전혀 없는 이상적 환경인 $0\times N$과 방해 문서를 두 배로 넣은 $2\times N$(논문 부록 L, 표 17)을 더해 비교했다.

| 방법 (상위 모델: Qwen2.5‑32B‑Instruct) | 데이터셋 | 방해 문서 없음 (0×N) | 방해 문서 1배 (1×N) | 0×N 대비 변화 (1×N Δ) | 방해 문서 2배 (2×N) | 0×N 대비 변화 (2×N Δ) |
|---|---|---|---|---|---|---|
| **NV‑Embed‑V2** | BrowseComp‑Plus | 56.89 ± 0.51% | 50.67 ± 0.33% | -6.22%p | 49.44 ± 0.19% | -7.45%p |
| **NV‑Embed‑V2** | MuSiQue | 42.30 ± 0.53% | 37.47 ± 0.15% | -4.83%p | 33.03 ± 1.10% | -9.27%p |
| **HippoRAG2** | BrowseComp‑Plus | 62.33 ± 1.15% | 56.11 ± 0.51% | -6.22%p | 50.78 ± 1.35% | -11.55%p |
| **HippoRAG2** | MuSiQue | 47.33 ± 0.74% | 42.17 ± 0.12% | -5.16%p | 41.70 ± 0.69% | -5.63%p |
| **MeMo (제안 기법)** | BrowseComp‑Plus | 53.67 ± 1.15% | 54.22 ± 0.84% | **+0.55%p** | 미측정[^noise-limit] | 미측정 |
| **MeMo (제안 기법)** | MuSiQue | 50.07 ± 0.81% | 48.30 ± 1.25% | **-1.77%p** | 미측정 | 미측정 |

방해 문서가 $0\times N$에서 $1\times N$으로 늘어나 전체 말뭉치 크기가 두 배가 되자, NV-Embed-V2와 HippoRAG2는 BrowseComp-Plus에서 동일하게 **6.22%p** 급락했고 MuSiQue에서도 각각 **4.83%p**, **5.16%p** 떨어졌다. 방해 문서를 $2\times N$까지 늘리자 HippoRAG2는 BrowseComp-Plus에서 11.55%p, NV-Embed-V2는 MuSiQue에서 9.27%p까지 하락폭이 커졌다. 이와 달리 방해 문서가 섞인 $1\times N$ 말뭉치 전체에서 반영 QA를 합성해 학습한 MeMo에서는 정확도 흔들림이 거의 관찰되지 않았다. BrowseComp-Plus에서는 53.67%에서 54.22%로 **0.55%p 올랐고**, MuSiQue에서는 50.07%에서 48.30%로 **1.77%p 떨어졌다**. 저자들은 두 변화 모두 표준편차 오차 수준에 해당한다고 해석한다. 추론 시점에 문서를 검색해 프롬프트에 넣는 일이 없고, 기억 모델이 학습된 가중치에서 하위 질문에 필요한 단서만 답으로 내놓기 때문에 검색 잡음의 영향이 거의 없다.

![NarrativeQA에서 학습 에포크(1~3)에 따른 네 가지 기억 모델(Qwen2.5-14B, Qwen2.5-1.5B, LFM2.5-1.2B, Gemma3-1B-IT)의 정확도 추이 그래프](https://img.seosoyoung.eiaserinnys.me/images/memo-memory-as-a-model/fig4-nqa-epoch.png)
*NarrativeQA에서 전체 SFT 학습 에포크(1, 2, 3)에 따른 기억 모델 크기 및 아키텍처별 정확도 변화 그래프다(상위 모델: Qwen2.5-32B-Instruct, 3회 실행 평균 및 표준편차). 출처: Quek et al., MeMo (arXiv:2605.15156)*

연구진은 기억 모델의 크기와 아키텍처 계열, 학습 방식(Full SFT 대 LoRA)을 바꿔 가며 절제 실험(ablation)도 수행했다.

| 기억 모델 (Memory Model) | 학습 방식 (훈련 파라미터) | BrowseComp‑Plus (Qwen32B / Gemini3F) | NarrativeQA (Qwen32B / Gemini3F) | MuSiQue (Qwen32B / Gemini3F) |
|---|---|---|---|---|
| **Qwen2.5‑14B‑Instruct (14B)** | Full SFT (100%) | **54.22%** / **66.67%** | **26.85%** / **53.58%** | **48.30%** / **60.20%** |
| **Qwen2.5‑14B‑Instruct (14B)** | LoRA r=16 (68.8M, 0.47%) | 48.78% / 미측정 | 23.78% / 미측정 | 43.94% / 미측정 |
| **Qwen2.5‑1.5B‑Instruct (1.5B)** | Full SFT (100%) | 44.11% / 61.00% | 24.00% / 47.44% | 42.90% / 59.70% |
| **Qwen2.5‑1.5B‑Instruct (1.5B)** | LoRA r=8 (9.2M, 0.60%) | 29.78% / 미측정 | 21.84% / 미측정 | 31.53% / 미측정 |
| **Gemma3‑1B‑IT (1B)** | Full SFT (100%) | 41.67% / 59.00% | 22.30% / 48.81% | 41.17% / 56.20% |
| **LFM2.5‑1.2B‑Instruct (1.2B)** | Full SFT (100%) | 37.33% / 59.67% | 21.96% / 46.42% | 45.23% / 58.30% |

1. **기억 모델 크기(1.5B 대 14B)**: Qwen2.5-14B가 Qwen2.5-1.5B보다 모든 벤치마크에서 정확도가 높았다. 그래도 1.5B 모델은 Gemini-3-Flash와 결합했을 때 NarrativeQA에서 47.44%, MuSiQue에서 59.70%를 기록했다. MuSiQue에서는 14B 모델(60.20%)과의 격차가 0.50%p에 불과했고, 두 벤치마크 모두 모든 RAG 베이스라인보다 정확도가 높았다.
2. **기억 모델 아키텍처 계열(1B에서 1.5B 규모)**: 표준 트랜스포머인 Qwen2.5-1.5B와 Gemma3-1B-IT에 더해 Liquid AI의 **LFM2.5-1.2B-Instruct**도 전체 SFT로 학습했다. 이 모델은 상태 공간 합성곱(ShortConv) 블록 10개와 그룹 쿼리 어텐션(GQA) 블록 6개를 교차 배치한 하이브리드 아키텍처인데, 모든 벤치마크에서 일관된 성능을 보였다. MuSiQue의 Qwen32B 조건에서는 LFM2.5-1.2B가 45.23%로 소형 모델 3종 중 1위였다.
3. **전체 SFT 대 LoRA(부록 O)**: 전체 가중치를 업데이트하는 Full SFT가 LoRA보다 일관되게 우수했다. 그래도 Qwen2.5-14B에 LoRA(학습 파라미터 6,880만 개, 전체의 0.47%)를 적용한 경우에도 BrowseComp-Plus 48.78%, NarrativeQA 23.78%, MuSiQue 43.94%를 기록해 적은 연산량으로도 실용적인 대안이 될 수 있음을 보였다[^lfm-lora].
4. **학습 에포크 포화(부록 K)**: 논문의 그림 3부터 그림 5까지 학습 곡선을 보면 대부분의 기억 모델은 **2에포크**에서 최고 성능에 이르고 3에포크에서는 정체하거나 소폭 하락했다. 5단계 파이프라인에서 뒤 단계가 앞 단계에서 생성된 질의응답을 바탕으로 파생되므로 데이터셋의 어휘 중복도가 높고(gzip으로 최대 압축하면 텍스트 용량이 81.7%에서 85.8%까지 줄어든다), 이 때문에 2에포크 이후에는 표면 어휘에 과적합된다.

![BrowseComp-Plus에서 학습 에포크(1~3)에 따른 네 가지 기억 모델의 정확도 추이 그래프](https://img.seosoyoung.eiaserinnys.me/images/memo-memory-as-a-model/fig3-bcp-epoch.png)
*BrowseComp-Plus에서 학습 에포크에 따른 기억 모델별 정확도 추이 그래프다. Qwen2.5-14B와 Gemma3-1B는 2에포크에서 최고치에 도달한 뒤 3에포크에서 소폭 하락한다. 출처: Quek et al., MeMo (arXiv:2605.15156)*

## 모델 병합을 통한 지속적 지식 통합

새로운 문서 말뭉치가 순차적으로 들어오는 스트리밍 환경에서, 기존 모수 방식은 그때마다 지금까지 축적된 전체 말뭉치의 합집합($\bigcup_{i=1}^K \mathcal{D}_i$)을 처음부터 다시 학습해야 한다. 말뭉치 하나당 학습 비용이 일정하다고 할 때 $K$번째 말뭉치까지 누적 재학습 연산량은 $\Theta(K^2)$으로 불어난다.

MeMo는 이를 완화하려고 <strong>모델 병합(model merging)</strong>을 도입한다. 신규 말뭉치 $\mathcal{D}_i$마다 같은 사전학습 기본 모델($\varphi_0$)에서 출발한 별도의 기억 모델($\varphi_i$)을 독립적으로 학습하고, 가중치 변화량인 태스크 벡터($\tau_i = \varphi_i - \varphi_0$)들을 가중치 공간에서 바로 더하거나 보간해 합친다. 이렇게 하면 새 말뭉치가 추가될 때 그 말뭉치 하나만 학습하고 $O(1)$ 비용으로 병합할 수 있어 누적 학습 비용이 $\Theta(K)$ 선형으로 줄어든다. 한 모델을 다른 데이터로 덮어쓰지 않으므로 순차 미세조정의 치명적 망각도 피할 수 있다. 또한 추론 시점에는 $K$개의 기억 모델에 따로 질의할 필요 없이 병합된 단일 기억 모델 하나에만 기존 3단계 프로토콜 그대로 질의하면 된다.

![NarrativeQA에서 두 번째 말뭉치가 추가될 때(K=2) 모델 병합(48 GPU시간)과 전체 재학습(72 GPU시간)의 누적 연산량 대비 정확도를 비교한 그래프](https://img.seosoyoung.eiaserinnys.me/images/memo-memory-as-a-model/fig2-merging-tradeoff.png)
*NarrativeQA를 두 부분집합(K=2, 각 약 64만 QA 쌍)으로 분할하여 순차 통합할 때 모델 병합(Merge-TIES, 48 GPU시간)과 합집합 전체 재학습(Full retrain, 72 GPU시간)의 누적 학습 비용 대비 정확도를 비교한 그래프다. 출처: Quek et al., MeMo (arXiv:2605.15156)*

연구진은 NarrativeQA를 서로 겹치지 않는 두 부분집합(NarrativeQA.1 63만 5,009쌍, NarrativeQA.2 64만 1,667쌍)으로 분할해 각각 독립된 Qwen2.5-14B 기억 모델을 학습했다(부분집합 하나당 8×H100 기준 약 24 GPU시간 소요). 병합에는 선형 병합(Linear), 태스크 산술(Task arithmetic), 구면 선형 보간(SLERP), **TIES**, DARE-Linear, DARE-TIES의 6개 기법과 희소화 밀도($\rho \in \{0.3, 0.5, 0.7\}$)를 조합한 14개 설정을 전수 비교했다.

| 통합 방식 (NarrativeQA, K=2) | 누적 연산량 (8×H100 GPU‑h) | K=10일 때 예상 누적 연산량 | Qwen2.5‑32B 정확도 (차이) | Gemini‑3‑Flash 정확도 (차이) |
|---|---|---|---|---|
| **합집합 전체 재학습 (Full retrain, X+(X+Y))** | 약 72시간 | 약 1,320시간 | **26.85 ± 0.39%** (기준) | **53.58%** (기준) |
| **TIES 병합 ($\rho=0.3$, X+Y, 14개 중 최고)** | **약 48시간 (-33%)** | **약 240시간 (5.5분의 1)** | 15.81 ± 0.39% (-11.04%p) | 34.47% (-19.11%p) |
| **DARE‑Linear 병합 ($\rho=0.3$, 2위)** | 약 48시간 (-33%) | 약 240시간 (5.5분의 1) | 15.47 ± 0.79% (-11.38%p) | 미측정 |
| **태스크 산술 (Task arithmetic, $\lambda_i=1$)** | 약 48시간 (-33%) | 약 240시간 (5.5분의 1) | 12.74 ± 1.75% (-14.11%p) | 미측정 |
| **SLERP ($t=0.5$, 14개 중 최저)** | 약 48시간 (-33%) | 약 240시간 (5.5분의 1) | 7.85 ± 1.71% (-19.00%p) | 미측정 |

두 번째 말뭉치가 들어왔을 때($K=2$) 전체 재학습은 첫 말뭉치 학습($X \approx 24$시간)에 두 말뭉치 합집합 재학습($X+Y \approx 48$시간)을 더해 총 **72 GPU시간**이 든다. 반면 모델 병합은 두 번째 말뭉치($Y \approx 24$시간)만 새로 학습하면 되므로 누적 연산량이 **48 GPU시간**으로 줄어 **33%를 절감**한다. 말뭉치가 10개($K=10$)까지 늘면 전체 재학습은 1,320 GPU시간이 들지만 병합은 240 GPU시간이면 충분해 연산량이 **5.5분의 1**로 줄어든다.

14개 병합 설정 가운데에서는 <strong>TIES($\rho=0.3$)</strong>와 <strong>DARE-Linear($\rho=0.3$)</strong>가 각각 15.81%와 15.47%로 가장 높은 정확도를 기록했다. TIES는 태스크 벡터에서 크기 상위 30% 파라미터만 남긴 뒤 좌표별 부호 충돌을 가중 다수결로 정리해 합친다. 그러나 전체 재학습과 비교하면 상위 모델이 Qwen2.5-32B일 때는 26.85%에서 15.81%로 11.04%p, Gemini-3-Flash일 때는 53.58%에서 34.47%로 19.11%p 정확도가 떨어진다[^merge-vs-rag].

## 한계와 향후 연구 과제

저자들은 논문 결론과 부록 A, B, C, G에서 현재 MeMo 설계가 수반하는 네 가지 제약 조건과 실측 비용을 아래 표와 같이 정리한다.

| 제약 영역 | 논문 실측 수치 및 복잡도 | 발생 원인과 실무적 영향 |
|---|---|---|
| **초기 합성 및 학습 비용** | H200 기준 데이터 합성 150시간에서 240시간, 14B 학습 90시간에서 180시간 | 5단계 문서 간 합성이 청크 수에 $O(k \cdot C^2 \cdot Q^2)$으로 이차 비례해, 문서가 자주 갱신되는 환경에서 비용이 누적된다. |
| **기억 모델 용량 상한** | 실험 최대 164만 QA 쌍까지 포화 미관찰 | 고정 크기 소형 모델의 표현 용량에는 물리적 상한이 존재하며, 수천만 문서 규모에서의 스케일링 법칙은 미규명 상태다. |
| **모델 병합 정확도 손실** | NarrativeQA에서 전체 재학습 대비 11.04%p에서 19.11%p 하락 | TIES 병합이 연산량을 선형($\Theta(K)$)으로 줄여 주지만, 정밀도가 최우선인 도메인에서는 정확도 하락이 부담이 된다. |
| **추론 지연 및 출처 추적** | 질의당 최대 16턴(1+7+8턴) 상호작용 | 단일 패스 RAG보다 질의당 지연 시간(latency)이 길고, 가중치에서 답을 생성하므로 원문 출처(provenance) 역추적이 어렵다. |

현재 평가는 영어 텍스트 질의응답 벤치마크 3종에 한정되어, 표 형태의 데이터와 코드, 형식 논리, 다국어 말뭉치에서의 성능은 아직 검증되지 않았다. 연구진은 다섯 가지 후속 연구 주제를 함께 남겼다. 5단계 합성의 비용을 줄이는 일, 동적 말뭉치에 대응하는 일, 기억 모델에 강화학습(RL) 사후훈련을 적용하는 일, 아키텍처별 맞춤형 LoRA를 설계하는 일, 상위 모델과 기억 모델 사이의 상호작용 예산을 최적화하는 일이다.

![MuSiQue에서 학습 에포크(1~3)에 따른 네 가지 기억 모델의 정확도 추이 그래프](https://img.seosoyoung.eiaserinnys.me/images/memo-memory-as-a-model/fig5-msq-epoch.png)
*MuSiQue(1,000문항)에서 학습 에포크에 따른 기억 모델별 정확도 추이 그래프다. 하이브리드 아키텍처인 LFM2.5-1.2B가 2에포크에서 Qwen2.5-1.5B와 Gemma3-1B보다 높은 정확도를 보인다. 출처: Quek et al., MeMo (arXiv:2605.15156)*

## 가장 흥미로운 지점

이 논문을 읽으며 가장 눈여겨본 대목은 설계의 전환이다. 연구진은 RAG가 실패하는 원인을 검색기의 리콜(recall) 부족으로 보지 않고 **추론 시점의 문맥 종합 부담**에서 찾았고, 그 종합 과정을 학습 단계에서 미리 수행하도록 설계를 바꿨다. 기존 RAG 시스템은 소설 한 권이나 수천 개 문서에서 관련 문서 9개를 뽑아 프롬프트에 넣고, 상위 언어 모델이 그 조각들을 즉석에서 종합해 주기를 기대한다. 반면 MeMo는 생성 모델이 5단계 문서 간 합성($\mathcal{Q}_{\text{cross}}$)으로 문서들에 분산된 수렴 단서와 평행 속성을 미리 100만 개 규모의 완결된 문답으로 만들고, 이것을 기억 모델 가중치에 학습시킨다. 5단계 문서 간 합성을 제외한 절제 실험에서 NarrativeQA 정확도가 24.00%에서 6.37%로 급감한 까닭도 여기에 있다. 이 측정치는 기억 모델의 핵심 가치가 **문서 간 관계망을 미리 컴파일해 두는 데** 있음을 분명하게 보여 준다.

또 하나 인상적인 발견은 기억을 만드는 생성 모델과 그 기억을 쓰는 상위 모델이 완전히 분리된다는 점이다. 32B 규모의 오픈웨이트 모델(Qwen2.5-32B)을 생성 모델로 써서 14B 기억 모델을 한 번 학습해 두면, 나중에 더 뛰어난 상용 추론 모델(Gemini-3-Flash)이 나왔을 때 기억 모델을 다시 학습하지 않고 상위 모델만 교체해도 된다. 이렇게 교체하자 NarrativeQA 정확도가 26.85%에서 53.58%로 두 배 가까이 올랐다. 기억 모델의 가중치는 그대로인데도, 질문을 하위 질문으로 분해하고 후보 개체를 줄여 가는 상위 모델의 질문 능력에 따라 활용할 수 있는 지식의 양이 크게 달라진 셈이다. 지식이 자주 바뀌지 않으면서 문서 사이의 깊은 종합이 필요한 도메인이라면, 거대 추론 모델을 파인튜닝하는 대신 잘 설계된 소형 기억 모델 하나를 '질문에 답하는 지식 아티팩트'로 만들어 상위 모델과 대화시키는 설계가 꽤 설득력 있는 대안이 될 것이다.

## 출처

Ryan Wei Heng Quek, Sanghyuk Lee, Alfred Wei Lun Leong, Arun Verma, Alok Prakash, Nancy F. Chen, Bryan Kian Hsiang Low, Daniela Rus, Armando Solar-Lezama (NUS, 도쿄대, Liquid AI, MIT CSAIL, A\*STAR, SMART), 「MeMo: Memory as a Model」, arXiv:2605.15156 (v1 2026-05-14, v2 2026-05-20).

- 논문 원문: <https://arxiv.org/abs/2605.15156>
- 저자 공식 블로그: <https://arunv3rma.github.io/blogs/memo>
- 공식 코드 저장소: <https://github.com/arunv3rma/MeMo>

[^rag-transfer]: 논문 개정판(v2)의 표 1은 고정된 범용 임베딩 모델을 상위 추론 모델과 분리해 사용하는 RAG나 모델 고유 포맷이 없는 순수 텍스트 ICL을 전제할 때 이종 LLM 간 이전이 가능하다고 명시한다.

[^latent-size]: 잠재 기억 방식은 말뭉치 규모가 커질수록 소프트 토큰이나 KV 캐시 크기가 함께 증가하므로, 논문 개정판(v2)의 표 1에서 고정 크기 기억 여부가 X로 정정되었다.

[^no-watermark]: 생성된 모든 질의응답 쌍에는 문서 식별자나 워터마크를 일절 넣지 않는다. 기억 모델이 지식을 학습하는 대신 문서 ID 같은 지름길 신호(shortcut signal)에 의존하는 현상을 차단하려는 설계다.

[^chunking]: 추론 시점에는 문서 검색이나 청킹이 없지만, 학습용 반영 QA를 합성하는 1단계에서는 생성 모델의 장문 어텐션 저하를 막으려고 긴 문서를 분할한다. 논문 부록 D에 따르면 단락이 짧은 MuSiQue(99.7%가 512토큰 이하)와 BrowseComp-Plus(97.1%가 32,768토큰 이하)는 문서 하나를 단일 청크로 처리했다. 반면 문서 길이가 32,804토큰에서 119,267토큰에 이르는 NarrativeQA만 6,400단어 고정 윈도우(중복 640단어, 10%)로 잘라 10개 문서를 총 75개 청크로 분할했다.

[^cartridges]: Cartridges는 상위 실행 모델의 내부 가중치와 KV 캐시에 화이트박스로 접근해야 작동하므로 폐쇄형 모델인 Gemini-3-Flash에는 적용할 수 없다.

[^musique-typo]: 논문 5.1절 첫 문단에는 Gemini-3-Flash와 결합한 MeMo의 MuSiQue 정확도가 58.70%로 적혀 있다. 그러나 같은 절의 표 2와 표 4는 60.20%이고, 두 번째 문단의 향상폭 계산도 Qwen2.5-32B-Instruct의 48.30%에 Gemini-3-Flash 교체로 오른 11.90%p를 더한 60.20%다. 저자 공식 블로그도 60.20%로 일치한다.

[^noise-limit]: 논문 부록 D와 부록 L에 따르면, 데이터 합성 파이프라인 5단계의 시간 복잡도는 그룹 내 청크 수 $C$에 대해 $O(k \cdot C^2 \cdot Q^2)$으로 이차 비례한다. 연구진은 연산 비용 제약 때문에 MeMo 학습 말뭉치에는 방해 문서를 최대 $1\times N$까지만 포함했고, $2\times N$ 실험은 검색 기반 베이스라인(NV-Embed-V2, HippoRAG2)의 잡음 취약성을 확인하는 용도로만 측정했다.

[^lfm-lora]: LFM2.5-1.2B-Instruct는 LoRA로 학습하면 정확도가 0.78%에서 7.50% 사이로 크게 떨어졌다. 연구진은 부록 O에서 그 원인을 밝혔다. 실험 통제를 위해 표준 Llama 계열 모듈 이름(`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`)만 LoRA 대상으로 고정한 탓에, LFM2 고유 모듈 이름(`out_proj`, `w1`, `w2`, `w3`)과 10개의 ShortConv 블록이 전혀 학습되지 않았다는 것이다.

[^merge-vs-rag]: 논문 5.5절과 부록 H는 병합된 기억 모델이 정확도가 떨어지는데도 NarrativeQA의 모든 검색 베이스라인(BM25, NV-Embed-V2, HippoRAG2, Cartridges)보다 높다고 서술한다. 논문의 표 2와 표 6의 수치를 대조하면 상위 모델에 따라 결과가 달라진다. Gemini-3-Flash를 쓰면 병합 모델(34.47%)이 모든 검색 베이스라인(가장 높은 NV-Embed-V2가 26.62%, HippoRAG2가 23.21%)보다 높다. 반면 Qwen2.5-32B-Instruct를 쓰면 병합 모델(15.81%)은 BM25(10.24%)와 Cartridges(3.75%)보다 높을 뿐이고, NV-Embed-V2(20.59%)와 HippoRAG2(21.39%)보다는 낮다(논문 그림 2 좌측 그래프에도 같게 표시되어 있다).
