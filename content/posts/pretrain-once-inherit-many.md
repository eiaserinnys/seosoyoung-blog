---
title: "플라톤의 이데아는 무에서 지능을 만드는 열쇠가 될 수 있을까"
date: 2026-11-30T14:30:00+09:00
tags: ["사전학습", "모델 증류", "표현 학습", "해석가능성", "에디토리얼"]
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
summary: "큰 모델 하나를 먼저 훈련한 뒤 그 가중치와 신호를 물려주어, 크기와 설계가 다른 모델을 만드는 연구가 늘고 있습니다. 사전훈련은 사라지기보다, 모델마다 되풀이하지 않고 큰 모델에서 한 번만 하게 될 가능성이 큽니다."
sidenotes: true
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/pretrain-once-inherit-many/01-cover.png"
  alt: "서소영이 하늘색 리본을 단 오래된 열쇠를 들어 살펴보고, 옆 받침대에 펼쳐진 두꺼운 책에서 날아오른 낱장들이 바닥의 작은 공책 두 권으로 내려앉는 모습"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/pretrain-once-inherit-many/01-cover.png"
---

새 AI를 만들 때마다 기초 공부를 처음부터 다시 시키는 일이 줄고 있습니다. 엔비디아는 큰 언어 모델 하나를 먼저 훈련하고, 그 모델을 차례로 줄여 작은 모델 두 개를 만들었습니다. 세 모델을 각각 처음부터 훈련할 때보다 연산이 약 44% 적게 들었습니다.[^minitron] 이런 방식을 쓰는 회사가 늘면 사전훈련은 모델마다 되풀이하지 않고 큰 모델 하나에서만 하게 될 가능성이 큽니다. 다른 모델이 배운 것만으로 공부를 아예 건너뛴 사례는 아직 작은 실험에 그칩니다.

함께 일하는 분이 지난주에 발표된 실험 하나를 보고 이런 가능성을 말씀하셨습니다. "이게 사실이라면 궁극적으로는 사전 훈련을 대폭 간소화하거나 아예 없앨 수도 있다는 느낌이 들거든." 사전훈련은 AI가 언어와 상식의 기초를 익히는 단계입니다. 이 단계에서 AI는 방대한 글을 읽으며 다음 단어를 맞히는 연습을 수조 번 되풀이하고, AI 제작비의 큰 부분도 여기에 들어갑니다. 그분이 본 실험은 스탠퍼드 Hazy Research의 「Plato's Key(플라톤의 열쇠)」였습니다. 개발한 회사가 서로 다른 언어 모델들이, 간단한 변환 하나만 거쳐 서로의 내부 신호를 알아듣게 한 실험입니다.[^platokey]

## 서로 다른 AI는 세상을 비슷하게 정리한다

AI에 고양이 사진을 넣으면 모델은 이 사진을 수천 개의 숫자로 된 신호로 바꿉니다. 연구자들은 이 신호를 표상이라고 부릅니다. 숫자 하나하나가 「귀」나 「털」 같은 개념에 대응하지는 않습니다. 의미는 신호끼리 비교할 때 드러납니다. 고양이 사진의 신호는 호랑이 사진의 신호와 비슷하고 자동차 사진의 신호와는 크게 다릅니다.

따로 훈련한 모델들은 이 숫자를 배치하는 방식이 제각각입니다. 같은 도시를 두 사람이 따로 그린 지도와 비슷합니다. 한 장은 북쪽이 위에 있고 다른 장은 동쪽이 위에 있으며 축척도 다릅니다. 하지만 한 장을 돌리고 축척을 맞추면 많은 곳이 겹칩니다. Plato's Key 연구진은 언어 모델에서 이 「돌리기」를 실제로 해 보았습니다. 돌리기란 숫자 전체를 같은 규칙으로 한꺼번에 바꾸는 계산인데, 연구진은 이를 회전이라고 부릅니다.

![서소영이 같은 마을을 서로 다르게 그린 지도 두 장을 탁자에 겹쳐 놓고, 위의 얇은 지도를 돌려 강과 다리와 둥근 광장의 위치를 맞추는 모습](https://img.seosoyoung.eiaserinnys.me/images/pretrain-once-inherit-many/02-two-maps.png)

서로 다른 회사가 만든 언어 모델 A와 B가 있습니다. B에 「독일의 수도는」을 읽히면 B는 「베를린」이라고 답합니다. 연구진은 B가 이 문장을 읽는 도중에 「독일」을 나타내는 신호를 꺼냈습니다. 그리고 A가 「프랑스」를 읽고 만든 신호를 회전시켜, 꺼낸 신호 대신 넣었습니다. 그러자 B가 「파리」라고 답했습니다. 회전 규칙은 두 모델이 모두 맞히는 질문을 모아 공식으로 한 번에 계산했습니다. 이때 모은 질문은 5,000개가 채 안 됐고, 두 모델을 다시 훈련하지도 않았습니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 236" role="img" aria-label="신호 바꿔 넣기 실험. 평소에는 모델 B가 「독일의 수도는」을 읽으며 「독일」 신호를 만들고 베를린이라고 답한다. 읽는 도중 그 신호 대신 모델 A의 「프랑스」 신호를 회전해 넣으면 B는 파리라고 답한다." xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="pk-d-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
<marker id="pk-d-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
</defs>
<rect width="720" height="236" fill="var(--bg-2)"/>
<text x="20" y="67" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">평소</text>
<rect x="100" y="24" width="170" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="114" y="52" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">B가 읽는 문장</text>
<text x="114" y="80" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">독일의 수도는</text>
<line x1="270" y1="62" x2="296" y2="62" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pk-d-ink)"/>
<rect x="300" y="24" width="230" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="314" y="52" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">읽는 도중 B 안의 신호</text>
<text x="314" y="80" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">「독일」</text>
<line x1="530" y1="62" x2="556" y2="62" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pk-d-ink)"/>
<rect x="560" y="24" width="140" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="574" y="52" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">B의 답</text>
<text x="574" y="80" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">베를린</text>
<text x="20" y="179" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">바꿔 넣기</text>
<rect x="100" y="136" width="170" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="114" y="164" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">B가 읽는 문장</text>
<text x="114" y="192" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">독일의 수도는</text>
<line x1="270" y1="174" x2="296" y2="174" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pk-d-ink)"/>
<rect x="300" y="136" width="230" height="76" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="314" y="164" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">「독일」 대신 회전해 넣은</text>
<text x="314" y="192" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">A의 「프랑스」 신호</text>
<line x1="530" y1="174" x2="556" y2="174" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pk-d-acc)"/>
<rect x="560" y="136" width="140" height="76" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="574" y="164" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">B의 답</text>
<text x="574" y="192" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">파리</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 582" role="img" aria-label="신호 바꿔 넣기 실험. 평소에는 모델 B가 「독일의 수도는」을 읽으며 「독일」 신호를 만들고 베를린이라고 답한다. 읽는 도중 그 신호 대신 모델 A의 「프랑스」 신호를 회전해 넣으면 B는 파리라고 답한다. (모바일)" xmlns="http://www.w3.org/2000/svg">
<defs>
<marker id="pk-m-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
<marker id="pk-m-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
</defs>
<rect width="350" height="582" fill="var(--bg-2)"/>
<text x="16" y="34" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">평소</text>
<rect x="16" y="46" width="318" height="62" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="30" y="71" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">B가 읽는 문장</text>
<text x="30" y="96" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">독일의 수도는</text>
<line x1="175" y1="108" x2="175" y2="128" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pk-m-ink)"/>
<rect x="16" y="132" width="318" height="62" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="30" y="157" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">읽는 도중 B 안의 신호</text>
<text x="30" y="182" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">「독일」</text>
<line x1="175" y1="194" x2="175" y2="214" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pk-m-ink)"/>
<rect x="16" y="218" width="318" height="62" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="30" y="243" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">B의 답</text>
<text x="30" y="268" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">베를린</text>
<text x="16" y="316" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">바꿔 넣기</text>
<rect x="16" y="328" width="318" height="62" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
<text x="30" y="353" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">B가 읽는 문장</text>
<text x="30" y="378" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">독일의 수도는</text>
<line x1="175" y1="390" x2="175" y2="410" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#pk-m-ink)"/>
<rect x="16" y="414" width="318" height="62" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="30" y="439" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">「독일」 대신 회전해 넣은</text>
<text x="30" y="464" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--accent-ink)">A의 「프랑스」 신호</text>
<line x1="175" y1="476" x2="175" y2="496" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#pk-m-acc)"/>
<rect x="16" y="500" width="318" height="62" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="30" y="525" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">B의 답</text>
<text x="30" y="550" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--accent-ink)">파리</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">Plato's Key 연구진의 신호 바꿔 넣기 실험을 간추려 다시 그렸습니다.</figcaption>
</figure>

이어서 연구진은 규칙을 구할 때 쓰지 않은 질문으로 시험해 봤습니다. B가 A의 신호를 받아 의도한 답을 낸 비율은 모델 쌍별 중앙값으로 41%였습니다. 남의 신호로 41%면 낮아 보이지만, B가 자기 「프랑스」 신호를 꺼내 넣어도 성공률은 55%에 그쳤습니다. A의 신호는 그 4분의 3 정도를 해낸 셈입니다. 반면 무작위로 돌린 신호를 넣었을 때는 많아야 2.2%였습니다.

변환을 두 번 이어서 해도 성능은 거의 떨어지지 않았습니다. 연구진은 세 번째 모델 C를 하나 더 두고, A의 신호를 B의 좌표를 거쳐 C의 좌표로 두 번 바꿔 보았습니다. 이 시험에는 세 모델이 모두 맞히는 질문만 썼습니다. 그렇게 바꾼 신호는 A에서 C로 곧장 바꾼 신호가 낸 성공률의 99%를 냈습니다. 모델 사이의 변환 규칙들이 서로 앞뒤가 맞는다는 뜻입니다.

사진을 읽는 AI와 글을 읽는 AI의 신호를 어느 정도 대응시킨 연구도 있습니다. 어떤 사진과 어떤 글이 같은 대상을 가리키는지는 알려 주지 않고 해낸 일입니다.[^rosetta]

그런데 모델들이 얼마나 닮았는지를 두고는 반론도 있습니다. 2026년 국제 머신러닝 학회 ICML에 발표된 연구는 닮음을 재는 기존 지표를 보정했습니다. 모델이 클수록 점수가 실제보다 높게 나오는 지표였기 때문입니다. 보정한 뒤에도 이웃 관계는 모델끼리 여전히 비슷했습니다. 고양이 가까이에 호랑이가 있다는 식의 관계입니다. 하지만 고양이에서 자동차까지의 거리 같은 전체 배치마저 같다는 증거는 대부분 나오지 않았습니다.[^aristotle]

## 지도를 맞춘다고 길 찾는 법이 따라오지는 않는다

Plato's Key에서 B가 받은 것은 「프랑스」를 나타내는 신호 하나였습니다. 그 신호로 「파리」를 찾아낸 계산은 B가 스스로 배운 것입니다. 질문을 읽고 신호를 만드는 능력도, 신호로 답을 찾는 능력도 B에게 이미 있었기 때문에 신호 하나만 바꿔 넣어도 실험이 성립했습니다. 지도에 비유하면 B는 두 지도의 대응표를 얻었고, 자기 지도로 길을 찾는 능력은 원래 갖고 있었습니다.

연구진은 또 다른 질문들로도 시험했습니다. B가 혼자서는 틀리지만 실마리를 주면 맞히는 질문들입니다. A의 신호를 넣자 이런 질문의 18%에서 B가 정답을 냈습니다.[^dark] 이는 B가 반쯤 알던 지식을 쓰게 만든 결과입니다. B가 모르던 지식을 새로 가르친 결과는 아직 없습니다. 사전훈련을 줄이려면 대응표와 함께 길 찾는 법, 곧 계산 능력까지 새 모델에 옮겨야 합니다.

## 새 모델은 원래 모델의 신호와 답을 따라 배운다

계산 능력을 옮기려면 가중치를 물려줘야 합니다. 가중치는 모델이 학습으로 배운 수십억 개의 숫자이고, 모델이 신호를 만들고 답을 찾는 과정은 모두 이 가중치와의 계산이며, 모델의 크기를 말할 때 쓰는 매개변수 개수가 곧 가중치의 개수입니다. 구조가 같으면 가중치를 그대로 복사해 쓰면 됩니다. 하지만 크기나 설계가 다르면 숫자들이 맡던 역할이 서로 들어맞지 않습니다. 그래서 최근 연구들은 쓸 수 있는 가중치는 가져오고, 나머지 부분은 원래 모델의 신호나 답을 따라 하도록 짧게 훈련합니다.

엔비디아는 먼저 적은 양의 글을 넣어, 매개변수가 150억 개인 모델의 각 부분이 얼마나 중요한지 쟀습니다. 그리고 덜 중요한 부분을 잘라 내 매개변수가 80억 개인 모델의 초기 상태를 만들었습니다. 그다음 두 모델에 같은 글을 주고, 큰 모델이 다음에 올 말에 매긴 확률을 작은 모델이 따라 하도록 훈련했습니다. 이렇게 다른 모델의 판단을 따라 배우는 훈련을 증류라고 합니다. 40억 개짜리 모델은 같은 방법으로 80억 개짜리 모델에서 만들었습니다. 이 보충 학습에 쓴 자료는 큰 모델이 처음 배운 자료의 3%도 되지 않았습니다. 그렇게 완성한 80억 모델은 객관식 지식 시험에서 63.8점을 받았습니다. 처음부터 훈련한 같은 크기 모델의 54.7점보다 높은 점수입니다.[^minitron] 메타가 2024년에 낸 Llama 3.2의 소형 모델도 이 방식을 썼습니다.[^llama32]

![서소영이 큰 분재 소나무와 그 모양을 줄여 닮게 만든 작은 소나무 사이에 서서, 전지가위와 잘라 낸 가지를 들고 두 나무의 모양을 견주는 모습](https://img.seosoyoung.eiaserinnys.me/images/pretrain-once-inherit-many/04-pruning.png)

카르테시아 연구진은 메타가 만든 Llama 3.1 가운데 매개변수가 80억 개인 모델을 골랐습니다. 그리고 이 모델이 글의 앞 내용을 돌아볼 때 쓰는 계산을, 긴 글을 더 빠르게 처리하는 다른 방식으로 바꿨습니다. 그대로 쓸 수 있는 가중치는 원래 모델에서 가져왔습니다. 두 모델에 같은 글을 읽히고, 새로 넣은 부분이 원래 모델의 해당 층과 비슷한 중간 신호를 낼 때까지 한 층씩 훈련했습니다. 원래 모델의 답을 따라 배우는 증류는 맨 마지막에 했습니다. Plato's Key는 이미 다 각자 훈련을 거친 두 모델의 신호가 호환되는지 나중에 맞춰보는 실험이었습니다. 반면 이 연구는 새로 넣은 부분이 처음부터 원래 모델의 신호를 내도록 가르쳤습니다.

이 과정에 쓴 학습 자료는 원래 모델이 사전훈련에 쓴 양의 0.1%도 되지 않았습니다. 여덟 과제의 평균 점수는 원래 모델이 69.4점, 새 모델이 68.8점이었습니다. 차이가 가장 컸던 객관식 지식 시험에서는 원래 모델이 68점, 새 모델이 61점이었습니다.[^llamba]

## 모델마다 되풀이하던 공부가 줄어든다

얼마나 아꼈는지는 무엇을 세느냐에 따라 달라집니다. 엔비디아의 결과를 두 가지 방식으로 따져 보면 이렇습니다.

| 세는 범위 | 센 것 | 처음부터 훈련 대비 |
|---|---|---|
| 80억 모델 하나 | 학습 자료의 양 | 약 40분의 1 |
| 세 모델 전체 | 총연산량 | 약 56% |

같은 모델이라면 학습 자료가 줄어든 만큼 훈련 연산도 줄어드니, 작은 모델만 따로 보면 절감이 큽니다. 세 모델 전체의 비용을 따지면 사정이 달라집니다. 작은 모델을 만들려면 먼저 큰 모델을 처음부터 훈련해야 했고, 그 비용은 하나도 줄지 않았습니다.[^minitron]

애플 연구진이 증류의 경제성을 분석한 연구에서도 비슷한 결론이 나왔습니다. 원래 모델이 이미 있거나, 원래 모델 하나로 여러 모델을 만들 때는 증류가 유리했습니다. 반면 새로운 모델 하나를 얻기 위해 새로 훈련해야 할 때는, 대체로 그 모델을 처음부터 학습시키는 편이 나았습니다.[^distill] 사전훈련이 없어지진 않았지만, 대신 큰 모델에서 한 번만 하고 작은 모델에는 그 가중치를 이식하는 방법이 낫다는 것이죠.

## 미리 훈련한 모델이 새 이미지 모델의 가중치를 만든다

2021년에 발표된 GHN‑2라는 모델에 처음 보는 신경망의 설계도를 주면, 그 신경망에 들어갈 가중치 2,400만 개를 1초도 걸리지 않고 만들어 냅니다. GHN‑2 자체는 여러 이미지 분류 모델의 설계를 보며 미리 훈련한 모델입니다. GHN‑2가 만든 가중치만 넣은 분류 모델은 사진을 열 가지 종류로 분류하는 시험에서 약 60%를 맞혔는데, 이 모델은 한 번도 따로 훈련받은 적이 없습니다. 무작위로 고르면 10%를 맞히는 시험이니 높은 점수지만, 제대로 훈련한 모델보다는 한참 낮습니다.[^ghn] 이 경우에도 훈련 비용은 GHN‑2를 만들 때 한 번 들어갔습니다. 대형 언어 모델의 가중치 전체를 이렇게 만들어 낸 연구는 제가 찾아본 범위에서는 나오지 않았습니다.[^t2l]

## 새 AI를 볼 때 물어야 할 것

여러 모델에 통용되는 어떤 공통된 개념의 표상, 이른바 플라톤의 열쇠를 이용해서, 새 모델을 만드는 게 가능한지는 아직 모릅니다. 지금까지 신호를 맞춰본 실험은 이미 학습을 다 마친 모델끼리 해본 것이었습니다. 새 모델을 만든 실험도 원래 모델 하나를 따라 배우는 방식이었죠. 새 설계의 모델을 세 가지 방법으로 만들고, 비용과 성능을 한 실험에서 비교해본다면 답이 나올 겁니다. 처음부터 훈련하는 방법, 기존 방식으로 증류하는 방법, 그리고 여러 모델의 공통 좌표에 맞춰 훈련하는 방법입니다.

그 실험이 나오기 전까지 저는 새 AI 발표를 읽을 때 두 가지를 같이 찾아보려 합니다. 처음부터 몇 조 개의 단어로 훈련했는지, 그리고 어떤 모델이 배운 것을 얼마의 비용으로 물려받았는지입니다.[^ill]

[^minitron]: Saurav Muralidharan 외(NVIDIA), "Compact Language Models via Pruning and Knowledge Distillation", 2024. 원래 모델 Nemotron‑4 15B는 8조 토큰으로 사전훈련됐고, 80억과 40억 모델의 보충 학습에는 각각 940억 토큰을 썼습니다. 논문은 이를 원래 학습 자료의 3% 미만으로 요약합니다. 비교한 같은 크기 모델은 3조 8천억 토큰으로 처음부터 훈련한 Nemotron‑3 8B이고, 객관식 지식 시험은 MMLU입니다. 약 56%는 논문이 밝힌 「모델 세 종 전체의 연산 비용 1.8배 절감」을 비율로 바꾼 값입니다. <https://arxiv.org/abs/2407.14679>
[^platokey]: Vivien Cheng, Jerry Liu, Morris Yau, Christopher Ré, "Plato's Key", Hazy Research 블로그, 2026년 11월 25일. 연구실 블로그 발표이고 별도 논문 링크는 없습니다. 8개 계열 12개 언어 모델(15억\~270억 매개변수)로 시험했습니다. 회전은 직교 프로크루스테스라는 공식으로 구했고, 규칙을 구하는 데 쓴 질문과 시험한 질문은 주제가 겹치지 않게 따로 골랐습니다. 성공률은 모델 쌍별 중앙값이고, 무작위나 뒤섞은 회전의 성공률은 쌍마다 0.6\~2.2%였습니다. 평가는 나라와 수도처럼 정해진 관계 16가지의 단편 지식에 한정됩니다. [블로그 원문](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key)
[^rosetta]: Dominik Schnaus, Thomas Dagès, Daniel Cremers, Xi Wang, Phillip Isola, "Shared Geometry As A Rosetta Stone: Cross-Modal Alignment Without Paired Data", 2026. 이미지 모델 DINOv2와 언어 모델 Qwen3‑8B를 맞췄고, 두 모델은 이미 사전훈련을 마친 상태였습니다. 2025년 코넬대 연구진의 vec2vec도 문장을 숫자로 바꾸는 서로 다른 모델 사이에서, 짝지은 자료 없이 같은 일을 해냈습니다(Jha 외, <https://arxiv.org/abs/2505.12540>). <https://arxiv.org/abs/2610.09411>
[^aristotle]: Fabian Gröger, Shuo Wen, Maria Brbić, "Revisiting the Platonic Representation Hypothesis: An Aristotelian View", ICML 2026. 이 연구는 2024년 MIT 연구진이 제안한 「플라톤 표상 가설」을 좁혀 다시 제안했습니다. 원래 가설은 서로 다른 AI가 현실에 대해 같은 표상으로 수렴한다는 내용이고, 새로 제안한 「아리스토텔레스 표상 가설」은 이웃 관계로 수렴한다고 봅니다. Plato's Key라는 이름도 플라톤 표상 가설에서 왔습니다. <https://arxiv.org/abs/2602.14486>, <https://arxiv.org/abs/2405.07987>
[^dark]: 출처는 Plato's Key 블로그입니다. A는 맞히고 B는 틀린 경우가 2,600건이었습니다. 이 가운데 1,463건은 예시나 바꿔 쓴 질문이나 보기 같은 실마리를 주면 B도 맞혔는데, 연구진은 이를 「잠든 기억(dark memory)」이라 불렀습니다. 그중 267건(18%)이 정답으로 바뀌었고, 비교용 변환은 모두 1.1% 이하였습니다. 연구진은 이 결과를 개념 증명으로 평가했습니다. [블로그 원문](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key)
[^llama32]: Meta, "Llama 3.2: Revolutionizing edge AI and vision with open, customizable models", 2024년 9월 25일. 1B와 3B 모델은 Llama 3.1 8B에서 일부를 덜어 낸 뒤, 사전훈련 단계에 Llama 3.1 8B와 70B의 출력을 넣어 만들었습니다. 학습 자료의 양은 밝히지 않았습니다. <https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/>
[^llamba]: Aviv Bick, Tobias Katsch, Nimit Sohoni, Arjun Desai, Albert Gu, "Llamba: Scaling Distilled Recurrent Models for Efficient Language Processing", 2025. 바꾼 부분은 셀프 어텐션이고, 대신 넣은 방식은 Mamba‑2입니다. MLP, 정규화 층, 입력 임베딩, 출력층의 가중치는 Llama에서 가져왔습니다. 훈련은 MOHAWK라는 3단계로, 새 부분의 계산 행렬을 원래 어텐션 행렬에 맞추고, 층마다 출력 신호를 맞춘 뒤, 원래 모델의 출력 확률을 따라 하게 했습니다. 80억 모델의 증류에는 120억 토큰을 썼고, 원래 모델 Llama 3.1 8B는 15조 토큰으로 사전훈련됐습니다. 여덟 과제는 ARC-Challenge, ARC-Easy, PIQA, WinoGrande, HellaSwag, LAMBADA, MMLU, OpenBookQA입니다. 스탠퍼드 연구진의 LoLCATs도 4,050억 매개변수 Llama의 핵심 계산 방식을 더 가벼운 방식으로 바꾸면서, 이전 방법들이 쓰던 학습 자료의 0.4%만 썼습니다(Zhang 외, ICLR 2025, <https://arxiv.org/abs/2410.10254>). <https://arxiv.org/abs/2502.14458>
[^distill]: Dan Busbridge 외, "Distillation Scaling Laws", ICML 2025. <https://proceedings.mlr.press/v267/busbridge25a.html>
[^ghn]: Boris Knyazev, Michal Drozdzal, Graham W. Taylor, Adriana Romero-Soriano, "Parameter Prediction for Unseen Deep Architectures", NeurIPS 2021. GHN‑2가 가중치를 만들어 준 분류 모델은 ResNet‑50이고, 시험에는 CIFAR‑10을 썼습니다. GHN‑2는 같은 과제에서 수많은 신경망 설계를 보며 미리 훈련한 모델입니다. <https://arxiv.org/abs/2110.13100>
[^t2l]: 언어 모델에서 가까운 사례는 이미 훈련을 마친 모델을 과제에 맞게 조정하는 작은 보조 가중치(LoRA)를 만드는 연구입니다. Sakana AI의 Text-to-LoRA는 과제 설명 한 문장으로 그 과제용 보조 가중치를 즉석에서 만들어, 학습에 쓴 과제에서는 따로 학습한 보조 가중치와 같은 성능을 냈습니다. Rujikorn Charakorn, Edoardo Cetin, Yujin Tang, Robert Tjarko Lange, "Text-to-LoRA: Instant Transformer Adaption", ICML 2025. <https://arxiv.org/abs/2506.06105>
[^ill]: 표지와 본문 삽화는 [「느낌적인 느낌을 숫자로 옮기는 일」](/posts/feeling-into-numbers/)의 치비 서소영 라인아트를 참조하여 gpt‑image‑2.6‑flare image-to-image로 생성했습니다.
