---
title: "모험이 집안일이 되는 순간: 생존 게임 스팀 리뷰 486만 건"
date: 2026-12-29T08:45:00+09:00
tags: ["게임 개발", "게임 디자인", "Steam", "데이터 분석", "에디토리얼"]
categories: ["게임"]
subjects: ["게임 개발과 디자인"]
summary: "발헤임을 비롯한 생존 게임 22편의 스팀 리뷰 486만 건을 전수 집계하고, 다국어 원문 3만 7천 건을 대조했습니다. 추천 리뷰가 칭찬하는 요소는 게임이 달라도 비슷하지만, 비추천 리뷰가 붙잡는 문제는 게임 상태와 플레이 시간, 언어권에 따라 갈립니다. 평가가 낮은 게임에서는 최적화와 가격 불만이 앞서고, 평가가 높은 게임에서는 모험과 반복 노동의 경계가 주된 쟁점이 됩니다. 500시간 이상 플레이한 뒤에는 개발사 이야기를 꺼내는 비추천이 급격히 늘어납니다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/01-cover.png"
  alt: "치비 서소영이 수첩과 펜을 들고 화면 중앙에 서서 미소 짓고 있다. 왼쪽에는 빗속의 바이킹 나무 오두막이, 오른쪽에는 하늘색 광석이 가득 실린 나무 수레가 놓여 있으며 오두막 창문과 광석, 한복 장식만 하늘색으로 빛난다."
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/01-cover.png"
---

『발헤임(Valheim)』의 기본 설정에서는 나무 포털로 금속 광석을 옮길 수 없습니다.[^valheim-portal-rule] 광물을 캐면 배에 싣고 바다를 건너거나 수레로 끌고 거점으로 돌아와야 합니다. 이 규칙을 두고 252시간을 플레이한 한국어 추천 리뷰어는 이렇게 적었습니다.[^quote-valheim-adv]

> 롱쉽 창고에 광물을 가득 채워 자신의 거점으로 돌아오는, 그 십수일의 여정은 곧 모험입니다.

반면 182시간을 플레이한 영어 비추천 리뷰어는 정반대의 말을 남겼습니다.[^quote-valheim-rep]

> 광석은 순간 이동이 안 된다. 사실 훌륭한 규칙이었다! 처음 서너 바이옴까지는. 그런데 그 뒤로 같은 규칙이 계속 되풀이된다.

같은 규칙이 한 사람에게는 모험이고 다른 사람에게는 지루한 반복입니다. 저는 발헤임, 서브노티카, 팰월드, 프로젝트 좀보이드를 포함한 생존 게임 22편의 스팀 리뷰 486만 건을 전수 집계하고, 다국어 원문 3만 7천 건을 분석했습니다.[^survey-scope]

추천 리뷰가 칭찬하는 요소는 평가가 높은 게임이나 낮은 게임이나 거의 같습니다. 반면 비추천 리뷰가 붙잡는 문제는 게임의 상태, 플레이 시간, 언어권에 따라 뚜렷하게 갈립니다. 평가가 낮은 게임의 비추천에서는 최적화와 가격 불만이 앞서는 반면, 평가가 높은 게임의 비추천에서는 전투와 반복 노동이 주를 이룹니다. 그리고 수백 시간을 보낸 뒤 비추천을 쓴 플레이어는 게임 규칙만큼이나 개발사의 운영과 월드 초기화 여부를 따집니다.

## 사랑받는 것은 짝으로 온다

추천 글에서는 집과 탐험이, 비추천 글에서는 버그와 반복 노동이 두드러집니다. 같은 게임과 언어, 글 길이 구간에서 열 개 주제가 추천과 비추천 중 어느 편에 더 자주 언급되는지 오즈비로 계산하면, 건축과 거점(추천 오즈 약 1.9배), 탐험과 분위기(약 1.9배), 협동과 멀티(약 1.5배)가 칭찬을 이끕니다.[^mh-method] 반대로 비추천에서 가장 두드러지는 주제는 둘입니다. 하나는 최적화와 버그(비추천 오즈 약 1.6배), 다른 하나는 반복 노동과 운반(약 1.5배)입니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 404" role="img" aria-label="생존 게임 10개 주제의 추천과 비추천 쏠림을 보정 로그 오즈비로 비교한 막대 그래프. 건축과 거점 -0.64, 탐험과 분위기 -0.63은 추천에 집중되고, 반복 노동과 운반 +0.41, 최적화와 버그 +0.47은 비추천에 집중된다." xmlns="http://www.w3.org/2000/svg">
  <rect width="720" height="404" fill="var(--bg-2)"/>
  <text x="20" y="30" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">건축과 탐험은 추천에, 버그와 반복 노동은 비추천에 더 자주</text>
  <text x="433" y="54" text-anchor="end" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">← 추천에 집중</text>
  <text x="457" y="54" text-anchor="start" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">비추천에 집중 →</text>
  <line x1="445" y1="64" x2="445" y2="366" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <line x1="280" y1="64" x2="280" y2="366" stroke="var(--rule)" stroke-width="1"/>
  <line x1="610" y1="64" x2="610" y2="366" stroke="var(--rule)" stroke-width="1"/>
  <text x="158" y="84" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">건축과 거점</text>
  <rect x="234" y="70" width="211" height="18" rx="2" fill="var(--accent)"/>
  <text x="226" y="84" text-anchor="end" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--accent-ink)">1.9배</text>
  <text x="158" y="114" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">탐험과 분위기</text>
  <rect x="237" y="100" width="208" height="18" rx="2" fill="var(--accent)"/>
  <text x="229" y="114" text-anchor="end" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--accent-ink)">1.9배</text>
  <text x="158" y="144" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">협동과 멀티</text>
  <rect x="306" y="130" width="139" height="18" rx="2" fill="var(--accent)"/>
  <text x="298" y="144" text-anchor="end" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--accent-ink)">1.5배</text>
  <text x="158" y="174" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">허기와 수리</text>
  <rect x="386" y="160" width="59" height="18" rx="2" fill="var(--accent)"/>
  <text x="378" y="174" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">1.2배</text>
  <text x="158" y="204" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">편의와 자동화</text>
  <rect x="412" y="190" width="33" height="18" rx="2" fill="var(--accent)"/>
  <text x="404" y="204" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">1.1배</text>
  <text x="158" y="234" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink-2)">전투와 난이도</text>
  <rect x="438" y="220" width="7" height="18" rx="1" fill="var(--ink-2)"/>
  <text x="430" y="234" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">중립</text>
  <text x="158" y="264" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">가격과 DLC</text>
  <rect x="445" y="250" width="50" height="18" rx="2" fill="var(--ink)"/>
  <text x="503" y="264" text-anchor="start" font-family="var(--mono)" font-size="13" fill="var(--ink)">1.2배</text>
  <text x="158" y="294" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">업데이트와 콘텐츠</text>
  <rect x="445" y="280" width="53" height="18" rx="2" fill="var(--ink)"/>
  <text x="506" y="294" text-anchor="start" font-family="var(--mono)" font-size="13" fill="var(--ink)">1.2배</text>
  <text x="158" y="324" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">반복 노동과 운반</text>
  <rect x="445" y="310" width="135" height="18" rx="2" fill="var(--ink)"/>
  <text x="588" y="324" text-anchor="start" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink)">1.5배</text>
  <text x="158" y="354" text-anchor="end" font-family="var(--sans)" font-size="13.5" fill="var(--ink)">최적화와 버그</text>
  <rect x="445" y="340" width="155" height="18" rx="2" fill="var(--ink)"/>
  <text x="608" y="354" text-anchor="start" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink)">1.6배</text>
  <text x="280" y="388" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">-0.5</text>
  <text x="445" y="388" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">0.0 (로그 오즈비)</text>
  <text x="610" y="388" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">+0.5</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 492" role="img" aria-label="생존 게임 10개 주제의 추천과 비추천 쏠림을 보정 로그 오즈비와 배수로 비교한 모바일 막대 그래프" xmlns="http://www.w3.org/2000/svg">
  <rect width="350" height="492" fill="var(--bg-2)"/>
  <text x="16" y="28" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">건축과 탐험은 추천에, 버그는 비추천에</text>
  <text x="16" y="52" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--accent-ink)">← 추천 집중</text>
  <text x="334" y="52" text-anchor="end" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--ink)">비추천 집중 →</text>
  <line x1="196" y1="62" x2="196" y2="474" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="16" y="82" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--ink)">건축과 거점</text>
  <text x="334" y="82" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--accent-ink)">1.9배</text>
  <rect x="36" y="88" width="160" height="10" rx="2" fill="var(--accent)"/>
  <text x="16" y="123" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--ink)">탐험과 분위기</text>
  <text x="334" y="123" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--accent-ink)">1.9배</text>
  <rect x="39" y="129" width="157" height="10" rx="2" fill="var(--accent)"/>
  <text x="16" y="164" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--ink)">협동과 멀티</text>
  <text x="334" y="164" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--accent-ink)">1.5배</text>
  <rect x="91" y="170" width="105" height="10" rx="2" fill="var(--accent)"/>
  <text x="16" y="205" font-family="var(--sans)" font-size="15" fill="var(--ink)">허기와 수리</text>
  <text x="334" y="205" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)">1.2배</text>
  <rect x="151" y="211" width="45" height="10" rx="2" fill="var(--accent)"/>
  <text x="16" y="246" font-family="var(--sans)" font-size="15" fill="var(--ink)">편의와 자동화</text>
  <text x="334" y="246" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--accent-ink)">1.1배</text>
  <rect x="171" y="252" width="25" height="10" rx="2" fill="var(--accent)"/>
  <text x="16" y="287" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">전투와 난이도</text>
  <text x="334" y="287" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">중립</text>
  <rect x="191" y="293" width="5" height="10" rx="1" fill="var(--ink-2)"/>
  <text x="16" y="328" font-family="var(--sans)" font-size="15" fill="var(--ink)">가격과 DLC</text>
  <text x="334" y="328" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink)">1.2배</text>
  <rect x="196" y="334" width="38" height="10" rx="2" fill="var(--ink)"/>
  <text x="16" y="369" font-family="var(--sans)" font-size="15" fill="var(--ink)">업데이트와 콘텐츠</text>
  <text x="334" y="369" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink)">1.2배</text>
  <rect x="196" y="375" width="40" height="10" rx="2" fill="var(--ink)"/>
  <text x="16" y="410" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--ink)">반복 노동과 운반</text>
  <text x="334" y="410" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--ink)">1.5배</text>
  <rect x="196" y="416" width="103" height="10" rx="2" fill="var(--ink)"/>
  <text x="16" y="451" font-family="var(--sans)" font-size="15" font-weight="600" fill="var(--ink)">최적화와 버그</text>
  <text x="334" y="451" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--ink)">1.6배</text>
  <rect x="196" y="457" width="118" height="10" rx="2" fill="var(--ink)"/>
</svg>
<figcaption>유효 원문 37,010건 기준. 막대 길이는 같은 게임, 언어, 글 길이 구간에서 계산한 보정 로그 오즈비(건축 -0.64부터 최적화 +0.47까지)이고, 숫자는 막대가 향한 추천 또는 비추천 리뷰에서 그 주제가 언급될 오즈 배수입니다.</figcaption>
</figure>

눈여겨볼 대목은 그래프의 한가운데입니다. 전투와 난이도는 거의 중립이고, 허기와 수리 같은 생존 욕구 관리는 약하게나마 추천에 가깝습니다(약 1.2배). 높은 난이도와 번거로운 관리 때문에 생존 게임이 외면받는다는 짐작은, 3만 7천 건의 원문과 맞지 않습니다.

제가 읽은 추천 리뷰에서는 좋아하는 요소가 홀로 나오기보다 다른 조건과 함께 붙어 나왔습니다. 밤의 추위가 있을 때 따뜻한 집을 칭찬하고, 직접 나무를 베어 본 뒤에야 자동화를 반기며, 두려운 세계를 익혀 나가는 과정을 즐겼습니다.

가장 대표적인 짝이 위협 속 안전지대입니다. 건축이 사랑받는 까닭은 꾸미기 소품의 많고 적음보다, 밤과 추위와 괴물로 가득한 바깥을 집이 문 하나로 잠시 막아 준다는 데 있습니다. 영어 원문에서 `comfort`, `cozy`처럼 아늑함을 뜻하는 단어는 추천에서 언급될 오즈가 약 4.3배입니다. 95시간을 플레이한 『인슈라오디드(Enshrouded)』 일본어 추천 리뷰어는 그 연결을 이렇게 적었습니다.[^quote-enshrouded-home]

> 휴식 효과가 끊기면, 밤이 오면, 약이 떨어지면, 언제든 따뜻한 침대가 있는 집으로 돌아올 수 있습니다.

집에서 얻은 휴식 효과나 음식이 다음 원정의 생존력으로 이어지면, 집은 종착지 대신 출발점이 됩니다. 『선즈 오브 더 포레스트(Sons Of The Forest)』에서 55시간을 플레이한 영어 추천 리뷰어는 살기 위해 짓던 집이 어느새 지킬 대상이 되는 순간을 이렇게 적었습니다.[^quote-sotf-home]

> 처음에는 살아남으려고 짓는데, 나중에는 지은 것을 지키려고 살아남게 된다.

![빗속 밤바다 부두에 하늘색 광석이 실린 바이킹 롱쉽이 정박해 있고, 등불과 모닥불이 켜진 통나무 오두막 처마 아래에서 치비 서소영이 수첩과 김이 피어오르는 머그잔을 들고 환하게 웃는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/02-chibi-hearth-and-longship.png)
*빗속 밤바다가 바깥에 있을 때, 등불과 모닥불이 켜진 오두막 처마 아래는 비로소 안전지대가 된다.*

탐험과 협동에서도 비슷한 짝이 나타납니다. 『서브노티카(Subnautica)』 추천 리뷰가 칭찬하는 것은 지도의 크기보다, 안전한 얕은 바다를 오가며 행동 반경을 조금씩 확장하는 경험입니다.

친구와 함께하면 역할을 나누는 재미가 생기고, 실패도 다르게 남습니다. 전투에 약한 사람도 기지를 보수하고 요리를 맡아 팀에 기여합니다. 『그린 헬(Green Hell)』의 한 추천 리뷰어는 "아내는 탐험하며 이야기를 밀고 나가고, 나는 기지를 키우다 아내가 돌아오면 상처를 치료한다. 그리고 더 좋은 무기와 식량을 들려 다시 내보낸다"고 적었습니다.[^quote-greenhell] 배가 가라앉아 모두 죽는 사고도, 바다에 남은 장비를 되찾으러 가는 고생도 친구가 곁에 있으면 추억이 됩니다. 발헤임을 추천한 러시아어 리뷰어는 그 장면을 이렇게 적었습니다.[^quote-valheim-nato]

> 그리하여 다 큰 어른 넷이 한 시간 반 동안 바지를 되찾으려고 나토 해군 작전을 벌인다.

영어 원문에서 협동 관련 단어를 쪼개 보면 `friends`는 추천 오즈가 약 2.2배지만, `server`와 `multiplayer`는 약하게 비추천에 기웁니다(약 1.1배).

성장과 자동화에서도 앞선 수고와 뒤따른 해방이 짝을 이룹니다. 51시간을 플레이한 한국어 『래프트(Raft)』 추천 리뷰어는 "구석기 시대의 장비들이 최신식 전자 장비로 바뀌고, 낡아 빠진 뗏목은 슬슬 고층 초호화 유람선으로 변하게 됩니다"라고 적었습니다.[^quote-raft] 단순한 공격력 수치보다 할 수 있는 행동 자체가 늘어날 때 플레이어는 보람을 느낍니다.

자동화 역시 처음부터 모든 일을 대신해 주면 감흥이 없습니다. 손으로 나무를 베고 광석을 녹여 본 뒤 그 반복을 일꾼이나 시설에 넘겨줄 때 쾌감이 커집니다. 편의와 자동화 주제는 22편 전체로는 약한 추천(약 1.1배)에 머뭅니다. 하지만 자동화를 성장 보상으로 설계한 게임에서는 뚜렷한 호평 요인입니다. 추천 오즈가 『윈드로즈(Windrose)』는 약 2.5배, 『소울마스크(Soulmask)』는 약 2.2배, 『팰월드(Palworld)』는 약 1.6배입니다. 편의 기능을 보수적으로 제한한 발헤임은 정반대입니다. 같은 주제의 비추천 오즈가 약 2.0배입니다. 중국어 팰월드 추천 리뷰어는 이 게임이 "플레이어가 성장하는 동안 반복 노동을 조금씩 팰에게 넘기게 한다"고 설명했습니다. 팰은 게임 속 생물입니다.[^quote-palworld-auto]

두려움은 배움과 짝을 이룹니다. 영어 원문에서 긴장과 공포를 뜻하는 어휘는 추천 오즈가 약 3.6배, 학습을 뜻하는 어휘는 약 2.0배입니다. 가혹하기로 유명한 『프로젝트 좀보이드(Project Zomboid)』에서는 전투와 허기 관리까지 강한 호평 요인입니다. 둘 다 추천 오즈가 약 3.0배입니다. 661시간을 플레이한 추천 리뷰어의 기록이 그 이유를 보여 줍니다.[^quote-pz-learn]

> 그러다 배웠다. 더러운 천을 빨면 감염을 막을 수 있고, 바늘과 실이 있으면 옷을 기울 수 있다. 천천히 모든 것이 맞물리기 시작했다.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:var(--space-2);margin:var(--space-3) 0;">
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-valheim.jpg" alt="발헤임에서 바이킹 롱쉽을 띄워 바다를 항해하는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>발헤임(Valheim)</strong>: 롱쉽을 띄워 바다를 건너는 항해. 바깥 원정과 거점 귀환이 하나의 순환을 이룬다 (<a href="https://store.steampowered.com/app/892970/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-subnautica.jpg" alt="서브노티카에서 얕은 산호초 지대를 잠수정과 스캐너로 탐험하는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>서브노티카(Subnautica)</strong>: 안전한 얕은 산호초에서 소형 잠수정으로 탐험 반경을 넓혀 가는 장면 (<a href="https://store.steampowered.com/app/264710/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-enshrouded.jpg" alt="인슈라오디드에서 안개 낀 계곡 위를 활공하며 유적을 탐험하는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>인슈라오디드(Enshrouded)</strong>: 안개 낀 계곡 위를 활공하며 탐험하는 장면. 원정이 끝날 때마다 집으로 돌아오는 리듬이 호평받는다 (<a href="https://store.steampowered.com/app/1203620/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-palworld.jpg" alt="팰월드에서 모래주머니 뒤에 배치된 팰들이 거점을 방어하는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>팰월드(Palworld)</strong>: 거점 방어와 반복 작업을 팰에게 맡기는 장면. 성장을 거쳐 노동을 자동화로 넘길 때 만족감이 높다 (<a href="https://store.steampowered.com/app/1623730/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
</div>

## 같은 규칙이 모험에서 집안일로 변하는 조건

처음에는 모험이던 광석 운반을 두고, 업데이트를 거치며 리뷰의 평가는 어떻게 달라졌을까요. 발헤임의 네 시기를 나누어 보면 초기에는 뚜렷하지 않던 반복 노동의 비추천 쏠림이 안개지대 시기부터 약 4.3배로 급등합니다.

| 시기 | 신규 리뷰 (긍정률) | 분석 원문 | 노동 언급 (추천 / 비추천) | 비추천 쏠림 |
|---|---:|---:|---:|---|
| 초기 (21–22) | 359,111건 (95.4%) | 591건 | 34.9% / 39.4% | +0.09 (오차 내) |
| 안개지대 (22–24) | 81,238건 (92.4%) | 423건 | 25.4% / 56.2% | +1.46 (4.3배) |
| 잿빛 땅 (24–26) | 100,924건 (90.4%) | 506건 | 30.4% / 54.3% | +0.59 (1.8배) |
| 1.0 정식판 (26+) | 58,485건 (90.2%) | 959건 | 16.5% / 46.2% | +1.11 (3.0배) |

초기의 반복 노동과 운반 쏠림은 +0.09로 오차 범위 안이어서, 뚜렷한 방향이 없었습니다.[^valheim-era-note] 그런데 안개지대(Mistlands) 시기에는 비추천 오즈가 약 4.3배(+1.46)로 급등했습니다. 이후 잿빛 땅(약 1.8배)과 1.0 정식판(약 3.0배)에서도 비추천으로 뚜렷하게 기울었습니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 236" role="img" aria-label="발헤임 업데이트 네 시기에 따른 반복 노동 주제의 비추천 쏠림 변화. 초기 +0.09에서 안개지대 이후 +1.46으로 급등해 1.0 정식판까지 비추천 우세가 이어진다." xmlns="http://www.w3.org/2000/svg">
  <rect width="720" height="236" fill="var(--bg-2)"/>
  <text x="20" y="30" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">발헤임 반복 노동 쏠림: 안개지대 이후 비추천으로 급반전</text>
  <text x="684" y="30" text-anchor="end" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">보정 로그 오즈비 (양수 = 비추천)</text>
  <line x1="68" y1="62" x2="684" y2="62" stroke="var(--rule)" stroke-width="1"/>
  <line x1="68" y1="102" x2="684" y2="102" stroke="var(--rule)" stroke-width="1"/>
  <line x1="68" y1="142" x2="684" y2="142" stroke="var(--rule)" stroke-width="1"/>
  <line x1="68" y1="182" x2="684" y2="182" stroke="var(--rule-strong)" stroke-width="1.2"/>
  <text x="58" y="66" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">+1.5</text>
  <text x="58" y="106" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">+1.0</text>
  <text x="58" y="146" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">+0.5</text>
  <text x="58" y="186" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">0.0</text>
  <rect x="116" y="175" width="76" height="7" rx="1" fill="var(--ink-2)"/>
  <rect x="268" y="65" width="76" height="117" rx="2" fill="var(--accent)"/>
  <rect x="420" y="135" width="76" height="47" rx="2" fill="var(--ink)"/>
  <rect x="572" y="93" width="76" height="89" rx="2" fill="var(--ink)"/>
  <text x="154" y="166" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">+0.09 (중립)</text>
  <text x="306" y="55" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent-ink)">+1.46 (4.3배)</text>
  <text x="458" y="125" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink)">+0.59 (1.8배)</text>
  <text x="610" y="83" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink)">+1.11 (3.0배)</text>
  <text x="154" y="206" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">초기 (21–22)</text>
  <text x="306" y="206" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">안개지대 (22–24)</text>
  <text x="458" y="206" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">잿빛 땅 (24–26)</text>
  <text x="610" y="206" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">1.0 정식판 (2026+)</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 256" role="img" aria-label="발헤임 네 시기별 반복 노동 비추천 쏠림 모바일 막대 그래프" xmlns="http://www.w3.org/2000/svg">
  <rect width="350" height="256" fill="var(--bg-2)"/>
  <text x="16" y="30" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">발헤임 반복 노동: 안개지대 이후 급반전</text>
  <text x="16" y="64" font-family="var(--sans)" font-size="15" fill="var(--ink)">초기 (21–22)</text>
  <text x="334" y="64" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">+0.09 (중립)</text>
  <rect x="16" y="72" width="16" height="12" rx="1" fill="var(--ink-2)"/>
  <text x="16" y="114" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">안개지대 (22–24)</text>
  <text x="334" y="114" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--accent-ink)">+1.46 (4.3배)</text>
  <rect x="16" y="122" width="292" height="12" rx="2" fill="var(--accent)"/>
  <text x="16" y="164" font-family="var(--sans)" font-size="15" fill="var(--ink)">잿빛 땅 (24–26)</text>
  <text x="334" y="164" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink)">+0.59 (1.8배)</text>
  <rect x="16" y="172" width="118" height="12" rx="2" fill="var(--ink)"/>
  <text x="16" y="214" font-family="var(--sans)" font-size="15" fill="var(--ink)">1.0 정식판 (2026+)</text>
  <text x="334" y="214" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--ink)">+1.11 (3.0배)</text>
  <rect x="16" y="222" width="222" height="12" rx="2" fill="var(--ink)"/>
</svg>
<figcaption>발헤임 시기별 유효 원문(초기 591건, 안개지대 423건, 잿빛 땅 506건, 1.0 정식판 959건) 기준 반복 노동 주제의 보정 로그 오즈비.</figcaption>
</figure>

비추천 원문을 읽어 보면, 플레이어를 화나게 하는 것은 노동 자체보다 맥락 없는 되풀이입니다. 영어 원문의 혹평 신호도 뚜렷합니다. 비추천 오즈가 시간 낭비 표현은 약 4.5배, 왕복(`back and forth`)은 약 3.7배, 집안일과 잔손질(`chore`, `micromanage`)은 약 3.2배입니다.

145시간을 플레이한 한국어 발헤임 비추천 리뷰어는 "게임 플레이의 절반 정도는 아이템을 투입하고 꺼내고 옮기고 찾는데 사용하게 됩니다"라고 적었습니다. 178시간을 플레이한 러시아어 비추천 리뷰어도 광석 포털 제한을 가리켜 "그저 모든 것을 수레에 싣고 끌거나, 빈 바다를 반 시간 떠가거나, 걸어가게 만들 뿐이다"라고 비판했습니다.[^quote-chore] 287시간을 플레이한 또 다른 발헤임 비추천 리뷰어는 그 감정을 짧게 요약했습니다.[^quote-tedium]

> 지루함이 곧 난이도라고 생각하는 듯한 개발진

![하늘색 광석과 나무 상자가 산더미처럼 넘치게 실린 무거운 나무 수레를 치비 서소영이 땀을 흘리며 지친 표정으로 끌고 있고, 뒤편에는 똑같은 나무 창고 상자가 줄지어 늘어서 있는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/03-chibi-grind-cart.png)
*첫 번째 항해는 모험이지만, 똑같은 상자 앞에서 네 번째로 끄는 수레는 졸업 없는 집안일이 된다.*

제가 발헤임의 시기별 변화와 다국어 원문을 대조하며 정리한 좋은 마찰, 곧 감수할 만한 불편의 조건은 셋입니다. 첫째, 새로운 판단을 요구해야 합니다. 둘째, 고생의 결과가 눈에 남는 성과로 돌아와야 합니다. 셋째, 언젠가 그 수고에서 졸업할 수 있어야 합니다.

초원, 검은 숲, 늪지대를 거치며 처음으로 배를 만들고 광석을 실어 나르는 경험은 세 조건을 모두 충족합니다. 반면 산과 평원 같은 후반 지역에서도 새로운 변주 없이 똑같이 상자를 뒤지고 빈 바다를 왕복해야 한다면, 그 일은 졸업 없는 집안일이 됩니다. 금속을 통과시키는 돌 포털은 일곱 번째 지역인 잿빛 땅에 가서야 만들 수 있습니다. 졸업 시점이 지나치게 늦은 탓에 플레이어는 게임이 자기 시간을 존중하지 않는다고 판단합니다.

이 기준은 전투와 난이도에도 통합니다. 전체 평균으로 보면 이 주제는 추천과 비추천의 쏠림이 거의 없습니다. 영어 원문에서 `difficulty`라는 단어만 떼어 봐도 약한 추천(약 1.2배)에 가깝습니다. 비추천으로 크게 기우는 표현은 한 방 사망(`one shot`, 약 3.2배)과 불공평(`unfair`, 약 2.8배)입니다. 스태미나(약 1.4배)가 약하게 뒤따릅니다. 죽음에서 배울 교훈이나 반격할 선택지가 없을 때 긴장은 무력감으로 바뀝니다. 『돈스타브 투게더(Don't Starve Together)』의 일본어 비추천 리뷰어는 "「죽으면서 배운다」거나 「시행착오로 배운다」는 방식이 통하기 매우 어려운 구조"라고 비판했습니다. 『서브노티카 2(Subnautica 2)』의 중국어 비추천 리뷰어는 이렇게 썼습니다.[^quote-unfair]

> 짧은 압박감은 분위기지만, 수십 시간을 맞기만 해야 한다면 그건 공포가 아니라 징역이다.

## 기본기를 통과해야 게임성 논쟁을 할 자격이 생긴다

발헤임처럼 마찰과 전투 설계를 두고 논쟁이 벌어지는 경우는 차라리 행복한 편에 속합니다. 평가가 높은 묶음은 발헤임 직계 6편입니다. 발헤임, 인슈라오디드, V 라이징, 그라운디드, 어바이오틱 팩터, 코어 키퍼이고, 긍정률은 86.7%에서 95.8%입니다. 평가가 낮은 묶음은 발헤임 직계와 하드코어 대조군에서 고른 4편입니다. 나이팅게일, 소울마스크, 이카루스, 코난 엑자일이고, 긍정률은 65.8%에서 79.1%입니다. 두 묶음은 칭찬하는 내용은 비슷한데 불만의 비중이 다릅니다.[^group-compare]

| 주요 주제 (해당 주제 언급 비율) | 평가가 높은 6편 추천 | 평가가 낮은 4편 추천 | 평가가 높은 6편 비추천 | 평가가 낮은 4편 비추천 |
|---|---:|---:|---:|---:|
| 탐험과 분위기 | 40.6% | 38.3% | 34.5% | 27.4% |
| 협동과 멀티 | 38.7% | 34.4% | 34.0% | 31.3% |
| 건축과 거점 | 34.8% | 35.2% | 27.2% | 28.3% |
| 전투와 난이도 | 36.0% | 30.3% | **44.0%** | 27.7% |
| 반복 노동과 운반 | 25.3% | 23.6% | **38.8%** | 27.7% |
| 업데이트와 콘텐츠 | 25.2% | 31.7% | 31.1% | 32.9% |
| 최적화와 버그 | 12.0% | 24.7% | 18.9% | **33.1%** |
| 가격과 DLC | 6.8% | 14.7% | 5.8% | **23.1%** |

표의 추천 두 열부터 보겠습니다. 탐험, 협동, 건축을 언급한 비율은 두 묶음이 거의 같습니다. 차이가 5%p 이내입니다. 평가가 낮은 게임을 추천하는 사람도 높은 게임을 추천하는 사람과 똑같은 재미를 칭찬합니다. 반면 비추천 두 열에서는 차이가 벌어집니다. 평가가 높은 6편에서는 전투와 난이도(44.0%)와 반복 노동(38.8%)이 훨씬 자주 나옵니다. 평가가 낮은 4편에서는 최적화와 버그가 33.1%로, 높은 6편의 18.9%보다 훨씬 높습니다. 가격과 DLC는 23.1% 대 5.8%로 약 네 배입니다. 긍정률 59.9%인 『아크: 어센디드(ARK: Survival Ascended)』를 평가가 낮은 묶음에 더해도 최적화 불만이 더욱 커질 뿐 방향은 같습니다.

조사 대상 **22편 모두 5시간 이하 구간의 긍정률이 가장 낮았습니다.** 22편을 합치면 5시간 이하 긍정률은 80.3%입니다. 5시간에서 20시간 구간의 91.2%와는 10%p 이상 차이가 납니다. 재미를 느끼지 못해 일찍 그만둔 사람의 글이 몰리니 첫 구간 점수가 낮은 것은 어느 정도 당연합니다. 하지만 5시간 이하 영어 비추천 리뷰에서는 환불(`refund`) 언급 비율이 11.8%에 달합니다. 20시간 이상 구간들은 1.4%에서 2.0%이니, 약 여섯 배에서 여덟 배입니다.

5시간 이하 비추천의 주제 언급을 모두 100으로 놓으면, 협동과 멀티가 17.4%로 가장 크고 최적화와 버그가 14.3%로 다음입니다. 아크: 어센디드를 0.8시간 플레이한 시점에 비추천한 영어 리뷰어는 "출시 전에 이 게임을 시험했다는 NASA 컴퓨터를 보고 싶다"고 비꼬아 6,446명의 공감을 얻었습니다. 선즈 오브 더 포레스트에서 직접 멀티플레이 방을 열어 1.9시간 플레이한 영어 비추천 리뷰어는 "최하 설정이 아니면 여전히 꽤 끊긴다"고 적었고, 3,019명이 공감했습니다.[^quote-early-exit]

혼자 하는 게임이라면 그래픽 옵션을 낮추며 참고 넘길 수도 있지만, 생존 게임은 친구와 약속을 잡아 함께 시작하는 경우가 많습니다. 네 명 중 한 사람만 튕기거나 핑이 튀어도 그날의 모임 전체가 멈춥니다.

가격과 DLC 불만에서도, 제가 읽기에는 금액만큼이나 출시 순서가 문제였습니다. 본편의 최적화나 미완성 문제가 남았는데 유료 추가물이 먼저 나오거나, 이미 지불했다고 여긴 콘텐츠를 다시 사야 한다고 느낄 때 플레이어는 등을 돌립니다. 『이카루스(ICARUS)』에서 1,707명의 공감을 얻은 영어 비추천 리뷰어는 "앞서 해보기 때 내가 이미 돈을 낸 콘텐츠를 주는 DLC에 37캐나다달러를 내라고 한다"고 항의했습니다.[^quote-icarus] 평가가 높은 6편 가운데 비추천의 가격과 DLC 언급 비율이 20%를 초과한 게임은 한 편도 없었습니다. 평가가 낮은 4편의 비추천에서 최적화(33.1%)와 가격(23.1%)이 앞자리를 차지하는 동안, 평가가 높은 6편의 비추천에서는 전투(44.0%)와 반복 노동(38.8%)이 앞자리를 차지했습니다.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:var(--space-2);margin:var(--space-3) 0;">
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-abiotic-factor.jpg" alt="어바이오틱 팩터의 지하 연구시설 내부 거점과 작업 차량 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>어바이오틱 팩터(Abiotic Factor)</strong>: 지하 연구시설을 거점으로 삼아 협동하는 발헤임 직계 고평가작 (<a href="https://store.steampowered.com/app/427410/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-v-rising.jpg" alt="V 라이징에서 붉은 양탄자와 화로로 꾸민 고딕 양식 성채 내부 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>V 라이징(V Rising)</strong>: 직접 설계하고 꾸미는 고딕 성채. 건축과 전투의 완성도로 높은 평가를 유지한다 (<a href="https://store.steampowered.com/app/1604030/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-ark-ascended.jpg" alt="아크 어센디드에서 돌도끼를 들고 빽빽한 정글 계곡을 내려다보는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>아크: 어센디드(ARK: Survival Ascended)</strong>: 밀도 높은 그래픽만큼 출시 초반 최적화와 사양 장벽 불만이 집중된 사례 (<a href="https://store.steampowered.com/app/2399830/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-icarus.jpg" alt="이카루스에서 외계 행성에 착륙한 강하 포드와 탐사 대원들의 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>이카루스(ICARUS)</strong>: 외계 행성 강하 임무 구조와 맞물려 유료 DLC 구성 논쟁이 비추천에 자주 오른 사례 (<a href="https://store.steampowered.com/app/1149460/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
</div>

## 처음에는 게임을 탓하고, 500시간이 지나면 개발사 이야기를 꺼낸다

500시간 이상 플레이하고 쓴 리뷰에서는 22편 합산 긍정률이 87.2%로 내려갑니다. 20시간에서 100시간 구간의 93.5%와 견주면 오래 플레이할수록 게임에 실망해 점수가 떨어진다고 해석하기 쉽습니다.

그러나 각 게임의 전체 리뷰 비중을 모든 구간에 똑같이 적용하면, 500시간 이상 긍정률은 단순 합산 87.2%에서 91.9%로 올라갑니다. 500시간 이상 리뷰는 『세븐 데이즈 투 다이(7 Days to Die)』, 돈스타브 투게더, 프로젝트 좀보이드처럼 서비스 기간이 길고 오래 한 플레이어가 많은 몇 작품에 몰려 있어, 단순 합산 하락 폭의 절반 이상이 이 게임 구성 비중에서 비롯되기 때문입니다. 같은 방식으로 계산하면 100시간에서 500시간 구간도 93.5%여서 큰 차이가 나지 않습니다. 평가가 높은 6편에서는 500시간 이상 구간의 하락이 거의 나타나지 않습니다. 발헤임은 이 구간에서도 93.6%입니다.[^playtime-composition] 아래 그림의 A는 전수 긍정률, B는 영어 비추천 리뷰 속 개발사 언급률의 변화입니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 354" role="img" aria-label="플레이타임 5개 구간에 따른 전수 긍정률 비교와 영어 비추천 리뷰 속 개발사 및 삭제 언급률 상승 추이" xmlns="http://www.w3.org/2000/svg">
  <rect width="720" height="354" fill="var(--bg-2)"/>
  <text x="20" y="28" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">A. 플레이타임별 전수 긍정률 (%, 세로축 80% 시작)</text>
  <line x1="54" y1="60" x2="342" y2="60" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="120" x2="342" y2="120" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="180" x2="342" y2="180" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="240" x2="342" y2="240" stroke="var(--rule-strong)" stroke-width="1.2"/>
  <text x="46" y="64" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">95</text>
  <text x="46" y="124" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">90</text>
  <text x="46" y="184" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">85</text>
  <text x="46" y="244" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">80</text>
  <polyline points="72,236 136,106 200,78 264,88 328,154" fill="none" stroke="var(--ink-2)" stroke-width="2" stroke-dasharray="5,4"/>
  <polyline points="72,228 136,106 200,82 264,78 328,97" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <circle cx="72" cy="236" r="3.5" fill="var(--ink-2)"/>
  <circle cx="136" cy="106" r="3.5" fill="var(--ink-2)"/>
  <circle cx="200" cy="78" r="3.5" fill="var(--ink-2)"/>
  <circle cx="264" cy="88" r="3.5" fill="var(--ink-2)"/>
  <circle cx="328" cy="154" r="4" fill="var(--ink-2)"/>
  <circle cx="72" cy="228" r="4" fill="var(--accent)"/>
  <circle cx="136" cy="106" r="4" fill="var(--accent)"/>
  <circle cx="200" cy="82" r="4" fill="var(--accent)"/>
  <circle cx="264" cy="78" r="4" fill="var(--accent)"/>
  <circle cx="328" cy="97" r="4.5" fill="var(--accent)"/>
  <text x="80" y="220" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--accent-ink)">81.0</text>
  <text x="200" y="66" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink-2)">93.5</text>
  <text x="328" y="86" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent-ink)">91.9</text>
  <text x="328" y="174" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink-2)">87.2</text>
  <text x="72" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">≤5h</text>
  <text x="136" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">5–20</text>
  <text x="200" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">20–100</text>
  <text x="264" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">100–500</text>
  <text x="328" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">500h+</text>
  <text x="72" y="280" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">13%</text>
  <text x="136" y="280" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">27%</text>
  <text x="200" y="280" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">38%</text>
  <text x="264" y="280" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">18%</text>
  <text x="328" y="280" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">4%</text>
  <line x1="20" y1="316" x2="40" y2="316" stroke="var(--accent)" stroke-width="2.5"/>
  <text x="46" y="320" font-family="var(--sans)" font-size="13" fill="var(--ink)">게임 비중 고정</text>
  <line x1="158" y1="316" x2="178" y2="316" stroke="var(--ink-2)" stroke-width="2" stroke-dasharray="5,4"/>
  <text x="184" y="320" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">22편 단순 합산</text>
  <line x1="364" y1="18" x2="364" y2="334" stroke="var(--rule)" stroke-width="1"/>
  <text x="382" y="28" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">B. 영어 비추천 속 개발사와 삭제 언급률 (%)</text>
  <line x1="416" y1="60" x2="700" y2="60" stroke="var(--rule)" stroke-width="1"/>
  <line x1="416" y1="120" x2="700" y2="120" stroke="var(--rule)" stroke-width="1"/>
  <line x1="416" y1="180" x2="700" y2="180" stroke="var(--rule)" stroke-width="1"/>
  <line x1="416" y1="240" x2="700" y2="240" stroke="var(--rule-strong)" stroke-width="1.2"/>
  <text x="408" y="64" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">45</text>
  <text x="408" y="124" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">30</text>
  <text x="408" y="184" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">15</text>
  <text x="408" y="244" text-anchor="end" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">0</text>
  <polyline points="434,193 497,174 560,158 623,89 686,65" fill="none" stroke="var(--ink)" stroke-width="2.5"/>
  <polyline points="434,234 497,231 560,230 623,212 686,188" fill="none" stroke="var(--accent)" stroke-width="2.2"/>
  <circle cx="434" cy="193" r="4" fill="var(--ink)"/>
  <circle cx="497" cy="174" r="4" fill="var(--ink)"/>
  <circle cx="560" cy="158" r="4" fill="var(--ink)"/>
  <circle cx="623" cy="89" r="4" fill="var(--ink)"/>
  <circle cx="686" cy="65" r="4.5" fill="var(--ink)"/>
  <circle cx="434" cy="234" r="3.5" fill="var(--accent)"/>
  <circle cx="497" cy="231" r="3.5" fill="var(--accent)"/>
  <circle cx="560" cy="230" r="3.5" fill="var(--accent)"/>
  <circle cx="623" cy="212" r="3.5" fill="var(--accent)"/>
  <circle cx="686" cy="188" r="4" fill="var(--accent)"/>
  <text x="434" y="182" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="600" fill="var(--ink)">11.7</text>
  <text x="684" y="53" text-anchor="end" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--ink)">43.8%</text>
  <text x="434" y="224" text-anchor="middle" font-family="var(--mono)" font-size="13" fill="var(--accent-ink)">1.6</text>
  <text x="684" y="177" text-anchor="end" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent-ink)">13.0%</text>
  <text x="434" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">≤5h</text>
  <text x="497" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">5–20</text>
  <text x="560" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">20–100</text>
  <text x="623" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">100–500</text>
  <text x="686" y="262" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink)">500h+</text>
  <text x="560" y="280" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">구간별 전체 리뷰 비중: 13% / 27% / 38% / 18% / 4%</text>
  <line x1="382" y1="316" x2="402" y2="316" stroke="var(--ink)" stroke-width="2.5"/>
  <text x="408" y="320" font-family="var(--sans)" font-size="13" fill="var(--ink)">개발사 직접 언급</text>
  <line x1="534" y1="316" x2="554" y2="316" stroke="var(--accent)" stroke-width="2.2"/>
  <text x="560" y="320" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">기능 삭제와 약화</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 606" role="img" aria-label="플레이타임별 긍정률과 비추천 속 개발사 언급률 변화 모바일 차트" xmlns="http://www.w3.org/2000/svg">
  <rect width="350" height="606" fill="var(--bg-2)"/>
  <text x="16" y="28" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">A. 전수 긍정률 (%, 80% 시작)</text>
  <line x1="54" y1="58" x2="330" y2="58" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="110" x2="330" y2="110" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="162" x2="330" y2="162" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="214" x2="330" y2="214" stroke="var(--rule-strong)" stroke-width="1.2"/>
  <text x="46" y="63" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">95</text>
  <text x="46" y="115" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">90</text>
  <text x="46" y="167" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">85</text>
  <text x="46" y="219" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">80</text>
  <polyline points="72,211 132,98 192,74 252,82 312,139" fill="none" stroke="var(--ink-2)" stroke-width="2" stroke-dasharray="5,4"/>
  <polyline points="72,204 132,98 192,77 252,74 312,90" fill="none" stroke="var(--accent)" stroke-width="2.5"/>
  <circle cx="72" cy="204" r="4" fill="var(--accent)"/>
  <circle cx="132" cy="98" r="4" fill="var(--accent)"/>
  <circle cx="192" cy="77" r="4" fill="var(--accent)"/>
  <circle cx="252" cy="74" r="4" fill="var(--accent)"/>
  <circle cx="312" cy="90" r="4.5" fill="var(--accent)"/>
  <circle cx="192" cy="74" r="3.5" fill="var(--ink-2)"/>
  <circle cx="312" cy="139" r="4" fill="var(--ink-2)"/>
  <text x="80" y="196" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--accent-ink)">81.0</text>
  <text x="192" y="62" text-anchor="middle" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--ink-2)">93.5</text>
  <text x="326" y="80" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--accent-ink)">91.9</text>
  <text x="326" y="160" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--ink-2)">87.2</text>
  <text x="72" y="236" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">≤5h</text>
  <text x="132" y="236" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">5–20</text>
  <text x="192" y="236" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">20–100</text>
  <text x="252" y="236" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">100–500</text>
  <text x="312" y="236" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">500+</text>
  <text x="72" y="256" text-anchor="middle" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">13%</text>
  <text x="132" y="256" text-anchor="middle" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">27%</text>
  <text x="192" y="256" text-anchor="middle" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">38%</text>
  <text x="252" y="256" text-anchor="middle" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">18%</text>
  <text x="312" y="256" text-anchor="middle" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">4%</text>
  <line x1="16" y1="282" x2="36" y2="282" stroke="var(--accent)" stroke-width="2.5"/>
  <text x="42" y="287" font-family="var(--sans)" font-size="15" fill="var(--ink)">게임 비중 고정</text>
  <line x1="176" y1="282" x2="196" y2="282" stroke="var(--ink-2)" stroke-width="2" stroke-dasharray="5,4"/>
  <text x="202" y="287" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">22편 합산</text>
  <line x1="40" y1="308" x2="310" y2="308" stroke="var(--rule)" stroke-width="1"/>
  <text x="16" y="338" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">B. 영어 비추천 속 개발사와 삭제 (%)</text>
  <line x1="54" y1="366" x2="330" y2="366" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="418" x2="330" y2="418" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="470" x2="330" y2="470" stroke="var(--rule)" stroke-width="1"/>
  <line x1="54" y1="522" x2="330" y2="522" stroke="var(--rule-strong)" stroke-width="1.2"/>
  <text x="46" y="371" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">45</text>
  <text x="46" y="423" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">30</text>
  <text x="46" y="475" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">15</text>
  <text x="46" y="527" text-anchor="end" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">0</text>
  <polyline points="72,481 132,465 192,451 252,391 312,370" fill="none" stroke="var(--ink)" stroke-width="2.5"/>
  <polyline points="72,516 132,514 192,513 252,498 312,477" fill="none" stroke="var(--accent)" stroke-width="2.2"/>
  <circle cx="72" cy="481" r="4" fill="var(--ink)"/>
  <circle cx="132" cy="465" r="4" fill="var(--ink)"/>
  <circle cx="192" cy="451" r="4" fill="var(--ink)"/>
  <circle cx="252" cy="391" r="4" fill="var(--ink)"/>
  <circle cx="312" cy="370" r="4.5" fill="var(--ink)"/>
  <circle cx="72" cy="516" r="3.5" fill="var(--accent)"/>
  <circle cx="312" cy="477" r="4" fill="var(--accent)"/>
  <text x="72" y="468" text-anchor="middle" font-family="var(--mono)" font-size="15" font-weight="600" fill="var(--ink)">11.7</text>
  <text x="326" y="358" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--ink)">43.8%</text>
  <text x="326" y="465" text-anchor="end" font-family="var(--mono)" font-size="15" font-weight="700" fill="var(--accent-ink)">13.0%</text>
  <text x="72" y="544" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">≤5h</text>
  <text x="132" y="544" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">5–20</text>
  <text x="192" y="544" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">20–100</text>
  <text x="252" y="544" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">100–500</text>
  <text x="312" y="544" text-anchor="middle" font-family="var(--sans)" font-size="15" fill="var(--ink)">500+</text>
  <line x1="16" y1="576" x2="36" y2="576" stroke="var(--ink)" stroke-width="2.5"/>
  <text x="42" y="581" font-family="var(--sans)" font-size="15" fill="var(--ink)">개발사 직접 언급</text>
  <line x1="184" y1="576" x2="204" y2="576" stroke="var(--accent)" stroke-width="2.2"/>
  <text x="210" y="581" font-family="var(--sans)" font-size="15" fill="var(--accent-ink)">삭제와 약화</text>
</svg>
<figcaption>A는 22편 전수 4,860,976건 기준(각 구간은 서로 다른 작성자 집단, 아래 백분율은 전체 리뷰 중 구간 비중), B는 영어 비추천 원문 9,710건 기준입니다.</figcaption>
</figure>

500시간 이상 리뷰에서 뚜렷하게 달라지는 것은 추천 비율보다 **비추천이 향하는 대상**입니다. 5시간 이하에서는 앞서 본 대로 협동과 멀티, 최적화와 버그가 가장 큰 비중을 차지합니다. 전투의 몫은 5시간에서 20시간 구간에 14.1%, 20시간에서 100시간 구간에 13.9%로 가장 크고, 반복 노동은 5시간에서 20시간 구간(13.2%)에 가장 높아집니다. 100시간을 초과하면 업데이트와 콘텐츠의 몫이 커집니다. 5시간 이하에서 9.8%였던 것이 500시간 이상에서는 18.3%로 두 배 가까이 됩니다. 영어 비추천 리뷰에서 개발사를 직접 언급하는 비율은 5시간 이하 11.7%에서 500시간 이상 <strong>43.8%</strong>로 네 배 가까이 상승합니다. 있던 기능의 삭제와 약화를 언급하는 비율도 1.6%에서 <strong>13.0%</strong>로 급증합니다.[^dev-length-note]

오래 플레이한 비추천 원문에서 반복해 등장하는 계기는 저장 데이터 소실, 월드 초기화, 손에 익은 규칙의 삭제입니다. 생존 게임의 보상은 화면에 남아 있는 성채와 자신이 익힌 세계의 법칙입니다. 새 업데이트를 적용하면서 그 둘 중 하나를 지워 버리면, 플레이어는 패치를 선물이 아닌 몰수로 받아들입니다. 월드 초기화에 항의한 『V 라이징(V Rising)』 한국어 비추천 리뷰어(65시간)는 이렇게 적었습니다.[^quote-vrising-wipe]

> 나는 내심 내가 벽돌 하나 하나 만들어 쌓아 올린 성을 지키고 싶었지만 결론은 패치가 적용된 새로운 월드로 다시 시작이었다

![작업대와 모닥불 앞에서 수첩을 가슴에 안은 치비 서소영이 자신이 공들여 쌓아 올린 돌 성채의 뒤편 탑과 성벽이 점선과 하늘색 안개로 흐려지며 사라지는 모습을 허탈하고 아쉬운 표정으로 바라보는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/04-chibi-castle-reset.png)
*수백 시간 쌓아 올린 성채가 업데이트 한 번에 안개처럼 사라질 때, 오랜 플레이어는 패치를 선물이 아닌 몰수로 받아들인다.*

세븐 데이즈 투 다이를 3,934시간 플레이한 영어 비추천 리뷰어는 행동을 반복할수록 관련 기술이 오르던 성장 방식이 사라진 것을 두고 "직접 해 보며 배우는 방식이 없어진 게 컸다. 이제 내 행동에는 아무 뜻이 없다"고 적었습니다.[^quote-7dtd] 팰월드를 591시간 즐긴 영어 리뷰어 역시 게임 자체는 진심으로 좋았다면서도, 추천할 수 없다고 남겼습니다. 최신 업데이트, 그리고 이용자 기기를 감시하는 조항이 담겼다고 그가 지적한 새 약관이 이유였습니다.[^quote-palworld-eula]

수백 시간을 즐긴 사람이 비추천을 누르는 행동은 겉으로 보면 모순처럼 보입니다. 저는 이 행동을 과거에 대한 별점이라기보다, 지금 이 게임을 운영하는 개발사의 방향에 던지는 투표로 읽습니다.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:var(--space-2);margin:var(--space-3) 0;">
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-project-zomboid.jpg" alt="프로젝트 좀보이드에서 눈 덮인 호숫가에 나무 방벽과 부두를 갖춘 거점 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>프로젝트 좀보이드(Project Zomboid)</strong>: 눈 내린 호숫가에 나무 방벽과 거점을 일군 장면. 가혹한 규칙을 익혀 오래 머무는 장기 이용자가 많다 (<a href="https://store.steampowered.com/app/108600/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-7-days-to-die.jpg" alt="세븐 데이즈 투 다이에서 밤중에 몰려드는 좀비 무리를 조명 아래서 막아 내는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>세븐 데이즈 투 다이(7 Days to Die)</strong>: 밤마다 몰려드는 무리를 막아 내는 장기 서비스작. 수천 시간 즐긴 이용자일수록 핵심 성장 규칙 변경에 민감하다 (<a href="https://store.steampowered.com/app/251570/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-raft.jpg" alt="래프트에서 바다 위 나무 뗏목에서 두 플레이어가 작물을 기르며 항해하는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>래프트(Raft)</strong>: 좁은 나무 뗏목에서 친구와 농작물을 기르며 점차 거대한 선박으로 키워 가는 장면 (<a href="https://store.steampowered.com/app/648800/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
<figure style="margin:0;">
<img src="https://img.seosoyoung.eiaserinnys.me/images/valheim-survival-friction-and-belonging/game-sons-of-the-forest.jpg" alt="선즈 오브 더 포레스트에서 추락한 헬기와 어두운 숲속 해골 표식이 보이는 인게임 화면" width="1920" height="1080" loading="lazy" style="display:block;width:100%;height:auto;">
<figcaption><strong>선즈 오브 더 포레스트(Sons Of The Forest)</strong>: 추락한 헬기 너머 짙은 숲의 긴장감. 살아남으려 지은 거점이 어느새 지킬 목표가 된다 (<a href="https://store.steampowered.com/app/1326470/" rel="noopener noreferrer" target="_blank">Steam 공식 스크린샷</a>).</figcaption>
</figure>
</div>

## 같은 게임도 언어권마다 평가가 다르다

22편을 모두 합산한 긍정률만 보면 한국어(89.4%)와 영어(90.7%)는 크게 다르지 않습니다. 그러나 같은 게임을 언어권별로 대조하면 격차가 뚜렷합니다. 22편 각각의 전체 평균 긍정률과 언어별 긍정률의 차이를 구해 중앙값을 내 보면, 포르투갈어(브라질)는 +5.2%p, 스페인어는 +4.7%p로 후합니다. 반면 동아시아 네 언어권은 모두 낮습니다. 한국어가 -4.6%p, 중국어 번체가 -7.4%p, 일본어가 -9.4%p, 중국어 간체가 -10.2%p입니다.[^lang-gap]

번역 때문이라는 흔한 짐작은 자료와 맞지 않습니다. 한국어(추천 리뷰의 5.3%)와 중국어(6.7%) 리뷰에서는 영어(0.3%)보다 번역 이야기가 훨씬 자주 등장하지만, 번역 언급은 비추천으로 기울지 않습니다. 번역 품질만으로 동아시아의 낮은 점수를 설명하기는 어렵습니다.

언어권마다 비추천에서 두드러지는 불만도 달랐습니다. 최적화와 버그가 비추천에 몰리는 정도는 영어 약 1.5배, 한국어 약 1.8배, 중국어 약 2.7배로, 한국어와 중국어 비추천에서 쏠림이 더 크게 나타났습니다. 브라질은 전체 점수가 가장 후하지만, 가격과 DLC가 비추천으로 기우는 정도는 약 2.0배로 영어(약 1.2배)보다 크게 높습니다.

소통 태도가 문제가 된 사례도 있습니다. 서브노티카 2의 한국어 긍정률은 전체 평균보다 32.0%p나 낮았습니다. 높은 공감을 얻은 한국어와 중국어 비추천 리뷰들은 개발진의 대응 태도를 문제 삼았습니다. 비살상 설계에 불만을 말하자 개발진이 「선즈 오브 더 포레스트 같은 게임이나 하러 가라」는 취지로 답했다는 것이 리뷰어들의 전언입니다.[^subnautica2-note]

## 생존 게임을 만든다면 확인해야 할 여섯 가지

생존 게임을 만들고 있다면 다음 여섯 가지부터 확인해 보시길 권합니다.[^chibi-credit]

1. **첫 5시간을 별도 제품처럼 검증해 보세요.** 초반 비추천에서 가장 큰 몫은 협동과 멀티, 최적화와 버그입니다. 사양이 낮은 PC, 4인 협동 접속, 한 명이 튕긴 뒤의 재접속 과정을 매 빌드마다 따로 시험해야 합니다.
2. **집과 바깥을 하나의 순환으로 이어 두기를 권합니다.** 집은 바깥이 위험할 때 아늑하고, 집에서 얻은 휴식과 요리가 바깥의 원정 시간을 늘려 줄 때 살아납니다.
3. **모든 마찰에 졸업 시점을 설계해 두세요.** 발헤임의 광석 운반이 보여 주었듯, 처음의 수고는 모험이지만 졸업이 너무 늦은 반복은 집안일입니다. 새 지역은 기존 운반 규칙을 되풀이하는 대신 새 판단을 요구해야 하며, 앞 단계의 노동은 자동화나 새 이동 수단으로 넘겨주어야 합니다. 창고 정렬, 일괄 투입, 창고 재료로 바로 제작하는 기능은 첫 공개판부터 기본으로 넣는 편이 안전합니다.
4. **죽음에 원인과 다음 선택지를 남겨 두세요.** 플레이어가 난이도만으로 비추천을 누른다고 보기는 어렵습니다. 왜 죽었는지 모를 때, 스태미나에 묶여 손쓸 수 없을 때, 수십 시간 동안 반격할 수단 없이 쫓기기만 할 때 등을 돌립니다. 죽은 이유를 화면에서 바로 파악하고 다음 시도에서 다르게 대응할 수 있어야 공포가 학습으로 이어집니다.
5. **본편의 큰 결함이 남아 있다면 유료 추가물은 미루는 편이 안전합니다.** 평가가 낮은 4편은 비추천의 가격과 DLC 언급 비율이 성공작의 약 네 배였습니다. 이카루스와 팰월드 비추천 사례가 보여 주듯, 앞서 해보기 구매자가 어떤 콘텐츠를 추가 결제해야 하는지 결제 전에 밝히고, 약관 변경 사항은 적용 전에 구체적으로 알려야 합니다.
6. **대형 업데이트 전에 기존 월드 이전과 자동 백업을 먼저 챙기세요.** V 라이징의 월드 초기화와 세븐 데이즈 투 다이의 성장 방식 변경은 오랜 플레이어가 비추천으로 돌아선 구체적인 계기였습니다. 아울러 한국어와 중국어 비추천에서 크게 잡힌 최적화 기준, 브라질의 지역 가격, 현지 커뮤니티의 불만에 답하는 방식도 출시 점검표에 함께 올려 두기를 권합니다.

플레이어가 바라는 것은 무서운 바깥 덕에 아늑한 집, 때가 되면 끝나는 수고, 그리고 벽돌 하나씩 쌓아 올린 성을 다음 패치 뒤에도 지켜 주는 개발사입니다.

[^valheim-portal-rule]: 발헤임은 월드 설정에서 포털 이동 제한을 해제할 수 있고, 일곱 번째 지역인 잿빛 땅(Ashlands)에서 금속을 통과시키는 돌 포털이 추가됩니다. 기본 설정에서 초반부터 후반 직전까지 쓰는 나무 포털은 금속과 광석을 옮기지 못합니다.
[^quote-valheim-adv]: 스팀 추천 리뷰, 발헤임(Valheim), 한국어, 플레이타임 252.4시간, 공감 132, 2021.03.24, 리뷰 ID 88949138.
[^quote-valheim-rep]: 스팀 비추천 리뷰, 발헤임(Valheim), 영어, 플레이타임 182.1시간, 공감 90, 2026.01.10, 리뷰 ID 215601820. 원문: "you cannot teleport ore - that was actually great!... for the first 3 or 4 biomes... but then this game mechanic is repeated over and over again."
[^survey-scope]: 2026년 12월 29일 오전(KST) 스팀 공개 리뷰 API(`IUserReviewsService/GetAppReviews/v1`)로 수집한 생존 게임 22편의 전수 통계 4,860,976건(스팀이 주제 이탈로 판정한 리뷰 폭탄 구간 제외)과 다국어 표본 원문 38,635건(주제 분류 유효 원문 37,010건)을 분석했습니다. 대상 22편은 발헤임 직계 9편(발헤임, 인슈라오디드, V 라이징, 그라운디드, 어바이오틱 팩터, 코어 키퍼, 소울마스크, 나이팅게일, 윈드로즈), 대중 비교 7편(팰월드, 서브노티카, 래프트, 선즈 오브 더 포레스트, 돈스타브 투게더, 반지의 제왕: 모리아, 서브노티카 2), 하드코어 및 장기 서비스 대조 6편(프로젝트 좀보이드, 세븐 데이즈 투 다이, 그린 헬, 이카루스, 코난 엑자일, 아크: 어센디드)입니다. 긍정률, 플레이타임, 언어권, 시기 수치는 모두 전수 집계만 사용했고, 층화 추출한 표본의 추천 비율은 사용하지 않았습니다.
[^mh-method]: 쏠림은 같은 게임, 같은 언어, 같은 글 길이 구간에서 추천과 비추천의 주제 언급 비율을 비교해 합산한 맨텔 헨젤(Mantel-Haenszel) 로그 오즈비입니다. 본문의 배수는 로그 오즈비의 지수값(`exp(|log OR|)`)으로, 음수면 추천 리뷰에서, 양수면 비추천 리뷰에서 언급될 오즈가 몇 배인지를 뜻합니다. 정규식 기반 주제 검출이므로 반어와 부정문을 완벽히 가려내지는 못하며, 언급률 자체는 찬반 비율이 아닙니다. 영어 단어별 수치는 영어 원문 19,371건(추천 9,661건, 비추천 9,710건)에서 집계했습니다.
[^quote-enshrouded-home]: 스팀 추천 리뷰, 인슈라오디드(Enshrouded), 일본어, 95.8시간, 공감 78, 2024.05.19, 리뷰 ID 165640266. 원문: "休息バフが切れたら、夜が来たら、薬が尽きたら、いつでも温かいベッドのある家に帰って来れます。"
[^quote-sotf-home]: 스팀 추천 리뷰, 선즈 오브 더 포레스트(Sons Of The Forest), 영어, 55.2시간, 공감 164, 2025.10.25, 리뷰 ID 207489139. 원문: "You start building to survive and end up surviving to protect what you built".
[^quote-greenhell]: 스팀 추천 리뷰, 그린 헬(Green Hell), 영어, 56.0시간, 공감 491, 2021.01.18, 리뷰 ID 84892978. 서브노티카(Subnautica) 90.2시간 영어 추천 리뷰(ID 38930297, 공감 2,490) 역시 얕은 바다에서 조금씩 멀어지다 구명정과의 거리에 놀라는 반경 확장의 재미를 강조합니다.
[^quote-valheim-nato]: 스팀 추천 리뷰, 발헤임(Valheim), 러시아어, 89.0시간, 공감 542, 2026.09.10, 리뷰 ID 234875137. 원문: "И вот уже четыре взрослых человека следующие полтора часа организуют военно-морскую операцию НАТО, чтобы вернуть штаны."
[^quote-raft]: 스팀 추천 리뷰, 래프트(Raft), 한국어, 51.9시간, 공감 82, 2022.07.06, 리뷰 ID 118283565.
[^quote-palworld-auto]: 스팀 추천 리뷰, 팰월드(Palworld), 중국어 간체, 6.5시간, 공감 162, 2026.07.13, 리뷰 ID 230373393.
[^quote-pz-learn]: 스팀 추천 리뷰, 프로젝트 좀보이드(Project Zomboid), 영어, 661.0시간, 공감 264, 2023.05.06, 리뷰 ID 137849619.
[^valheim-era-note]: 발헤임 네 시기는 초기(2021.02–2022.12), 안개지대(2022.12–2024.05), 잿빛 땅(2024.05–2026.09), 1.0 정식판(2026.09 이후)으로 구분했습니다. 시기마다 리뷰를 작성한 유저 집단이 다르므로 시기 간 단순 언급률보다 각 시기 내부의 추천과 비추천 쏠림을 비교했습니다.
[^quote-chore]: 발헤임 한국어 비추천 리뷰(145.2시간, 공감 51, 2026.09.18, ID 235483754), 발헤임 러시아어 비추천 리뷰(178.4시간, 공감 267, 2024.06.25, ID 168163640).
[^quote-tedium]: 스팀 비추천 리뷰, 발헤임(Valheim), 영어, 287.9시간, 공감 333, 2024.10.31, 리뷰 ID 178081004. 원문: "the devs who seem to think tedium = difficulty".
[^quote-unfair]: 돈스타브 투게더 일본어 비추천 리뷰(76.2시간, 공감 19, 2024.10.27, ID 177830719), 서브노티카 2 중국어 간체 비추천 리뷰(12.2시간, 공감 1,133, 2026.05.20, ID 225978766).
[^group-compare]: 두 묶음의 언급률 표는 열 개 주제 가운데 허기와 수리, 편의와 자동화를 제외한 여덟 개 주요 주제를 게임별 구성 보정 없이 집계한 값입니다. 관찰 자료상 함께 나타나는 경향이며 인과를 증명하지는 않습니다. 예외로 인슈라오디드와 그라운디드는 비추천 리뷰의 약 30%가 최적화를 언급하면서도 전체 긍정률 86.7%와 89.7%를 유지했습니다.
[^quote-early-exit]: 아크: 어센디드 영어 비추천 리뷰(작성 시점 0.8시간, 공감 6,446, 2023.10.26, ID 148894877; 작성자는 이후 성능 개선을 덧붙이고 400시간 이상 플레이했으나 버그 이유로 비추천을 유지), 선즈 오브 더 포레스트 영어 비추천 리뷰(1.9시간, 공감 3,019, 2023.02.24, ID 133442734).
[^quote-icarus]: 스팀 비추천 리뷰, 이카루스(ICARUS), 영어, 126.9시간, 공감 1,707, 2023.08.25, 리뷰 ID 144969418. 리뷰어가 주장한 앞서 해보기 약속 내용은 별도로 확인하지 않았습니다. 같은 맥락에서 브라질 포르투갈어 V 라이징 비추천 리뷰(62.0시간, 공감 279, ID 162454447)는 가격 인상에 항의하며 "재미있는 건 맞지만 101헤알 값어치는 없다"고 적었습니다.
[^playtime-composition]: 개별 게임 기준으로 100에서 500시간 대비 500시간 이상 긍정률이 하락한 작품은 22편 중 13편이며, 3%p 이상 하락한 작품은 코난 엑자일(-4.9%p), 돈스타브 투게더(-4.2%p), 세븐 데이즈 투 다이(-4.2%p), 아크: 어센디드(-3.6%p), 소울마스크(-3.4%p), 서브노티카(-3.3%p), 래프트(-3.1%p)입니다.
[^dev-length-note]: 플레이타임이 길수록 리뷰 길이가 길어지는 영향을 통제해도 개발사 언급 증가 추세는 유지됩니다. 200자 미만 영어 비추천에서는 1.8%에서 16.3%로, 600에서 1,500자 구간에서는 22.5%에서 46.4%로 상승합니다.
[^quote-vrising-wipe]: 스팀 비추천 리뷰, V 라이징(V Rising), 한국어, 65.3시간, 공감 114, 2025.05.04, 리뷰 ID 194214629.
[^quote-7dtd]: 스팀 비추천 리뷰, 세븐 데이즈 투 다이(7 Days to Die), 영어, 3,934.8시간, 공감 2,854, 2024.07.05, ID 169008577.
[^quote-palworld-eula]: 스팀 비추천 리뷰, 팰월드(Palworld), 영어, 591.8시간, 공감 1,534, 2025.03.20, 리뷰 ID 190664002.
[^lang-gap]: 전수 집계 기준 리뷰 수는 영어 2,193,600건, 중국어 간체 667,853건, 러시아어 597,139건, 스페인어 224,884건, 포르투갈어(브라질) 224,476건, 한국어 106,543건, 중국어 번체 44,779건, 일본어 22,852건입니다. 일본어는 원문 표본 중 비추천이 290건으로 다른 주요 언어보다 적습니다.
[^subnautica2-note]: 서브노티카 2 한국어 비추천 리뷰(2.4시간, 공감 347, 2026.05.18, ID 225822828) 등 높은 공감을 얻은 한국어와 중국어 리뷰들이 개발진 발언 태도를 문제 삼았습니다. 리뷰 속 개발진 발언의 실제 경위는 별도로 확인하지 않았습니다.
[^chibi-credit]: 커버와 본문 삽화 3장(오두막과 롱쉽, 넘치는 수레, 사라지는 성채)은 모두 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조하여 `gpt-image-2.6-flare` image-to-image로 생성했습니다. 본문에 실린 12편의 인게임 사진은 각 게임의 공식 Steam 스토어 페이지 스크린샷을 인용했습니다.
