---
title: "What every Agent Harness is missing"
date: 2026-12-14T10:00:00+09:00
tags: ["하네스", "에이전트", "아키텍처", "DeepSeek", "오픈소스"]
categories: ["에이전트와 코딩"]
subjects: ["하네스와 에이전트 설계"]
summary: "Ramp의 맞춤형 에이전트 하네스 플랫폼 Laminar를 이끄는 Alexander Osmonov의 글이다. DeepSeek의 시공간 조합 가능성 논문을 바탕으로 에이전트 하네스의 모든 구성 요소를 독립적인 플러그인으로 설계해야 하는 이유를 설명하고, Python 구현체 Pydis를 소개한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/ramp-agent-harness-plugins/01-cover.jpg"
  alt: "검은 바탕 중앙의 노란 수평선(Harness) 위아래로 Sessions, Tools, LlmRuntime, Loops, Swarms 플러그인 노드가 연결된 Glass News 원문 대표 도식"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/ramp-agent-harness-plugins/01-cover.jpg"
---

## 3줄 요약

1. 기업 재무 플랫폼 Ramp에서 에이전트 하네스 Laminar를 이끄는 Alexander Osmonov의 엔지니어링 글로, 2026년 12월 9일 Glass News에 올라왔다. DeepSeek가 2026년 8월 발표한 시공간 조합 가능성(spatiotemporal composability) 논문의 핵심 아이디어를 에이전트 하네스 설계에 적용해야 한다고 제안한다.
2. Osmonov가 보기에 시중의 주요 에이전트 하네스는 이 논문의 실용적 결론을 진지하게 채택하지 않고 있다. 그 결론이란 "하네스의 모든 구성 요소를 플러그인으로 만든다"는 원칙이다. 그는 논문의 개념을 구현한 TypeScript 라이브러리 Cordis를 Python으로 이식해 오픈소스 Python 하네스 Pydis를 공개했다.
3. 모델은 빠르게 발전하고, 사내 수십 개 팀은 요구사항이 제각각인 에이전트를 만든다. 이런 환경에서는 제품과 하네스를 분리하고, 영속성이나 승인 규칙 같은 런타임 기능까지 플러그인으로 교체할 수 있어야 한다. 그래야 모델이 바뀌어도 아키텍처를 다시 설계하지 않고 각 조직에 맞는 에이전트를 유지한다.

## 모든 것을 플러그인으로: 시공간 조합 가능성과 Pydis

Alexander Osmonov는 DeepSeek의 논문 *A Programming Paradigm for Spatiotemporal Composability*를 2026년의 가장 중요한 논문 중 하나로 꼽는다.[^deepseek-paper] 논문 자체는 꽤 복잡하지만, 에이전트 하네스 설계자가 가져다 쓸 실용적 아이디어는 단순하다. **하네스 내부의 모든 구성 요소를 플러그인으로 취급한다**는 것이다.

논문은 동적 조합 문제를 두 차원으로 구분한다. 하나는 **시간적 조합 가능성**(temporal composability)으로, 컴포넌트를 제거할 때 그 부수 효과를 남김없이 되돌리는 성질이다. 다른 하나는 **공간적 조합 가능성**(spatial composability)이다. 컴포넌트 사이의 의존성을 미리 선언해 두면, 상태가 바뀔 때 런타임이 각 컴포넌트의 활성 여부를 자동으로 조정한다.[^paper-abstract]

논문 개념을 구현한 TypeScript 라이브러리로 [Cordis](https://github.com/cordiverse/cordis)가 있다. Osmonov는 이 구조를 깊이 이해하려고 Cordis를 Python으로 이식해 오픈소스 Python 하네스 [Pydis](https://github.com/os-monov/pydis)를 공개했다. Pydis로 에이전트 하네스를 조립하는 코드는 다음과 같다.

```python
harness = await (
    Harness()
    .plugin(Sessions)
    .plugin(Projection)
    .plugin(SystemPrompt)
    .plugin(Tools)
    .plugin(ToolCalls)
    .plugin(LlmRuntime)
    .plugin(RampRouter, provider_settings)
    .plugin(Loops)
    .plugin(Swarms)
    .build()
)

try:
    session = harness.sessions.create(
        "demo", provider="ramp-router", model=model
    )
    result = await session.run("Explain composability.")
finally:
    await harness.aclose()
```

세션 관리, 프롬프트 구성, 도구 호출, LLM 런타임, 실행 루프, 멀티에이전트 스웜까지 하네스의 모든 요소가 동일한 `.plugin(...)` 호출로 조합된다. 기존 플러그인 코드를 수정하지 않고도 새 기능을 독립적으로 추가할 수 있다.

![치비 서소영이 세 개의 검은 윤곽선 플러그인 블록이 끼워진 탁상용 모듈형 프레임의 빈 슬롯에 하늘색 퍼즐 모양 플러그인 블록을 두 손으로 끼워 넣는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/ramp-agent-harness-plugins/chibi-01-plugin-assembly.png)

## 제품과 하네스의 구분

Osmonov는 Ramp에서 자체 하네스 겸 관리형 에이전트 플랫폼인 **Laminar**를 이끈다.[^laminar-note] Laminar는 현재 Ramp 사내의 에이전트 100개 이상에서 하루 수백만 건의 세션을 처리한다. Stack과 Inspect, 이 글이 실린 Glass가 대표적인 에이전트 제품이다. 그가 주로 하는 일은 제품 팀들이 런타임의 제약에 막히지 않고 원하는 사용자 경험을 구현하도록 기본 구성 요소(primitives)를 제공하는 것이다.

그가 먼저 지적하는 오해는 Codex 앱이나 Claude Code 같은 제품을 곧 "하네스 전체"로 여기는 것이다. 제품과 하네스는 역할이 분명히 다르다.

- **하네스(Harness)**: 하부 런타임을 책임지는 헤드리스(headless) 실행 루프다. 실행 내구성(durability), 도구 실행, 컨텍스트 관리처럼 에이전트가 안정적으로 동작하는 데 필요한 기본 요소를 담당한다.
- **제품(Product)**: 하네스가 제공하는 기본 요소를 조합해 특정 사용자 경험과 업무 흐름을 구현하는 상위 소프트웨어다.

이 관계는 Salesforce와 데이터베이스에 비유된다. Salesforce가 고객 데이터를 안전하게 저장해 막대한 가치를 만든다고 해도, 아무도 Salesforce를 "데이터베이스"라고 부르지는 않는다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 244" role="img" aria-label="전통 소프트웨어의 제품과 데이터베이스 관계, 에이전트 소프트웨어의 제품과 하네스 관계를 나란히 비교한 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d1-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d1-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="244" fill="var(--bg-2)"/>
  <rect x="24" y="20" width="316" height="66" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="40" y="47" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Salesforce</text>
  <text x="40" y="69" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">전통 소프트웨어 (제품 계층)</text>
  <line x1="182" y1="86" x2="182" y2="134" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d1-arr-ink)"/>
  <text x="194" y="115" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">기반 런타임</text>
  <rect x="24" y="138" width="316" height="86" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="40" y="164" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">데이터베이스</text>
  <text x="40" y="186" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">상태를 유지하는 런타임</text>
  <text x="40" y="208" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">핵심 연산: SQL 쿼리</text>
  <rect x="380" y="20" width="316" height="66" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="396" y="47" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Codex 앱, Claude Code</text>
  <text x="396" y="69" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">에이전트 소프트웨어 (제품 계층)</text>
  <line x1="538" y1="86" x2="538" y2="134" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d1-arr-acc)"/>
  <text x="550" y="115" font-family="var(--sans)" font-size="13" fill="var(--accent)">기반 런타임</text>
  <rect x="380" y="138" width="316" height="86" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="396" y="164" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">하네스 (Harness)</text>
  <text x="396" y="186" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">상태를 유지하는 헤드리스 런타임</text>
  <text x="396" y="208" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">핵심 연산: 모델 호출</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 478" role="img" aria-label="전통 소프트웨어의 제품과 데이터베이스 관계, 에이전트 소프트웨어의 제품과 하네스 관계를 세로로 비교한 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d1m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d1m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="478" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="44" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">Salesforce</text>
  <text x="30" y="70" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">전통 소프트웨어 (제품 계층)</text>
  <line x1="175" y1="88" x2="175" y2="124" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d1m-arr-ink)"/>
  <text x="187" y="112" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">기반 런타임</text>
  <rect x="16" y="128" width="318" height="96" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="30" y="156" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">데이터베이스</text>
  <text x="30" y="182" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">상태를 유지하는 런타임</text>
  <text x="30" y="207" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">핵심 연산: SQL 쿼리</text>
  <line x1="16" y1="240" x2="334" y2="240" stroke="var(--rule)" stroke-width="1"/>
  <rect x="16" y="256" width="318" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="284" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">Codex 앱, Claude Code</text>
  <text x="30" y="310" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">에이전트 소프트웨어 (제품 계층)</text>
  <line x1="175" y1="328" x2="175" y2="364" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d1m-arr-acc)"/>
  <text x="187" y="352" font-family="var(--sans)" font-size="15.5" fill="var(--accent)">기반 런타임</text>
  <rect x="16" y="368" width="318" height="96" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="396" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--accent-ink)">하네스 (Harness)</text>
  <text x="30" y="422" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">상태 유지 헤드리스 런타임</text>
  <text x="30" y="447" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">핵심 연산: 모델 호출</text>
</svg>
<figcaption>Salesforce와 데이터베이스가 다르듯, 에이전트 제품과 하부 하네스도 다르다 (출처: Glass News 원문 도식을 한국어로 재구성).</figcaption>
</figure>

두 계층을 분리하면 책임 소재가 명확해진다. 에이전트의 실행 궤적(trajectory)에서 문제가 생겼을 때 제품 로직을 고쳐야 할지, 하부 런타임을 고쳐야 할지 정확히 판별한다. 새 제품에 필요한 기능이 하네스에 없을 때도 마찬가지다. 사용자 승인을 기다리며 루프를 잠시 멈추거나, 턴 도중에 하위 에이전트의 방향을 수정(steering)하는 기능이 그런 예다. Ramp는 자체 하네스인 Laminar가 있어, 이럴 때 제품 계층에서 임시방편으로 우회하지 않고 하네스 자체를 네이티브로 확장해 해결한다.

## 예측 불가능한 변화에 대비하는 설계

AI 분야에서는 다음에 어떤 기술이 등장할지 내다보는 사람이 극소수다. 제품 팀에게 가장 까다로운 조건이다. 기반이 계속 바뀌는 상황에서 엔지니어링 시간을 어디에 투자해야 할까. 저자의 답은 분명하다. **생각을 바꿔도 비용이 적게 드는 하네스에 투자해야 한다.**

오늘 하네스에 구현하는 기능의 절반가량은 더 뛰어난 모델이 출시되면서 쓸모가 없어지거나, 더 나은 패턴으로 대체될 가능성이 크다. 엔지니어링 팀이 몇 주씩 공들인 작업이 금세 헛수고가 되는 경우는 흔하다. 글에 나온 사례는 세 가지다.

| 지금 공들여 만드는 하네스 기능 | 이후 모델 발전으로 쓸모없어지는 경우 |
|---|---|
| 컨텍스트 압축 로직 재작성 | 1,000만 토큰 컨텍스트 창이 보편화되어 압축 자체가 불필요해진다 |
| 스크립트로 도구 호출을 조율하는 코드 모드 구축 | 모델이 병렬 도구 호출의 유향 비순환 그래프인 DAG를 직접 출력한다 |
| 리더-팔로워형, 분산형, 병렬형 등 스웜 오케스트레이션 설계 | 더 강한 모델 하나가 복잡한 스웜 구성보다 높은 성능을 낸다 |

모델 성능이 올라갈 때마다 아키텍처 전체를 새로 설계하는 방식은 오래 유지하기 어렵다. 대신 해당 기능을 담당하는 플러그인 하나만 교체하고 성능을 측정한 뒤 개발을 이어 가야 한다. Osmonov에 따르면 Ramp는 이러한 플러그인 구조에 투자한 덕분에 Glass를 비롯한 사내 에이전트를 모델 발전 속도에 맞춰 빠르게 개선하고 있다.

## 여러 팀이 하나의 하네스를 공유할 때의 난제

기업 환경에서는 고객 지원, 재무, 운영(Ops), 영업 등 수십, 수백 개 팀이 각 업무 영역의 에이전트를 만든다. 플랫폼이 개선되고 새 기능이 추가될 때 모든 팀이 자동으로 혜택을 받으려면, 이 에이전트들은 하나의 공유 하네스를 기반으로 동작해야 한다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 256" role="img" aria-label="고객 지원, 재무, 운영, 영업 팀의 에이전트가 각자 맞춤 플러그인을 붙여 하나의 공유 하네스를 기반으로 작동하는 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d2-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
  </defs>
  <rect width="720" height="256" fill="var(--bg-2)"/>
  <rect x="24" y="20" width="156" height="104" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="36" y="45" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">고객 지원</text>
  <text x="36" y="67" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">해결 에이전트</text>
  <text x="36" y="92" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">플러그인</text>
  <text x="36" y="111" font-family="var(--sans)" font-size="13" fill="var(--ink)">에스컬레이션</text>
  <rect x="196" y="20" width="156" height="104" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="208" y="45" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">재무</text>
  <text x="208" y="67" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">지출 에이전트</text>
  <text x="208" y="92" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">플러그인</text>
  <text x="208" y="111" font-family="var(--sans)" font-size="13" fill="var(--ink)">승인 규칙</text>
  <rect x="368" y="20" width="156" height="104" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="380" y="45" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">운영</text>
  <text x="380" y="67" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">장애 대응 에이전트</text>
  <text x="380" y="92" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">플러그인</text>
  <text x="380" y="111" font-family="var(--sans)" font-size="13" fill="var(--ink)">복구 절차</text>
  <rect x="540" y="20" width="156" height="104" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="552" y="45" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">영업</text>
  <text x="552" y="67" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">계정 에이전트</text>
  <text x="552" y="92" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">플러그인</text>
  <text x="552" y="111" font-family="var(--sans)" font-size="13" fill="var(--ink)">CRM 워크플로</text>
  <line x1="102" y1="124" x2="102" y2="166" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2-arr-ink)"/>
  <line x1="274" y1="124" x2="274" y2="166" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2-arr-ink)"/>
  <line x1="446" y1="124" x2="446" y2="166" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2-arr-ink)"/>
  <line x1="618" y1="124" x2="618" y2="166" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2-arr-ink)"/>
  <rect x="24" y="170" width="672" height="66" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="40" y="197" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">공유 하네스 (Shared Harness)</text>
  <text x="40" y="220" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">세션, 도구 실행, 컨텍스트, 권한, 트레이싱</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 542" role="img" aria-label="고객 지원, 재무, 운영, 영업 팀의 에이전트가 각자 맞춤 플러그인을 붙여 공유 하네스로 연결되는 모바일 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d2m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
  </defs>
  <rect width="350" height="542" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="364" fill="none" stroke="var(--rule-strong)" stroke-width="1"/>
  <rect x="28" y="28" width="294" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="42" y="57" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">고객 지원 (해결 에이전트)</text>
  <text x="42" y="85" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">플러그인: 에스컬레이션</text>
  <rect x="28" y="116" width="294" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="42" y="145" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">재무 (지출 에이전트)</text>
  <text x="42" y="173" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">플러그인: 승인 규칙</text>
  <rect x="28" y="204" width="294" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="42" y="233" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">운영 (장애 대응 에이전트)</text>
  <text x="42" y="261" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">플러그인: 복구 절차</text>
  <rect x="28" y="292" width="294" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="42" y="321" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">영업 (계정 에이전트)</text>
  <text x="42" y="349" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">플러그인: CRM 워크플로</text>
  <line x1="175" y1="380" x2="175" y2="418" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2m-arr-ink)"/>
  <rect x="16" y="422" width="318" height="104" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="452" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--accent-ink)">공유 하네스 (Shared Harness)</text>
  <text x="30" y="480" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">세션, 도구 실행, 컨텍스트</text>
  <text x="30" y="506" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">권한, 트레이싱</text>
</svg>
<figcaption>한 팀이 만든 재사용 플러그인은 사내 다른 팀의 출발점이 된다 (출처: Glass News 원문 도식을 한국어로 재구성).</figcaption>
</figure>

그러나 기반을 공유한다고 해서 모든 팀에 똑같은 동작이 필요한 것은 아니다. 소프트웨어를 만들어 본 팀이라면 누구나 알듯, 가장 어렵고 중요한 부분은 "마지막 20%"의 고유 요구사항이다. 시중의 기성(off-the-shelf) 하네스를 도입하면 초기 구축은 빠르지만, 조직에 특화된 동작이 필요해지는 순간 내장 기능과 충돌해 구현하기 어려워진다. 벤더에 기능 요청을 보내도 "로드맵에 올려 두겠다"는 답변만 돌아오기 일쑤다.

이 대목에서 Box CEO Aaron Levie의 X 포스트를 인용한다.[^levie-quote]

> "거의 모든 업무 영역에서 에이전트 스웜과 백그라운드 에이전트를 다루는 플랫폼이 등장할 것이다. 이들 시스템 사이에 아키텍처상 겹치는 부분은 분명 있겠지만, 각 산업과 직무마다 매우 깊은 도메인 전문성과 맞춤형 구현이 대량으로 필요하다."

플러그인 기반 하네스를 사용하면 각 팀은 다른 팀이나 벤더를 기다리지 않고 공유 플랫폼을 바탕으로 마지막 20%에 해당하는 기능을 직접 작성하고 테스트해 배포한다. 한 팀이 만든 플러그인이 다른 팀에도 유용하다면 회사 전체가 곧바로 채택한다. 게다가 사내 엔지니어가 작성한 코드는 벤더 로드맵의 공용 기능으로 흡수되지 않고 회사의 독점 자산으로 고스란히 남는다.

## 플러그인 구현 사례: 법무팀과 인사팀을 위한 KMS 암호화 저장

플러그인이 구체적으로 어떤 문제를 풀고 어떻게 작성되는지 보여 주기 위해, 기업 내부의 보안 시나리오를 예로 든다.

어떤 회사가 `Sessions`, `Projection`, `Tools`, `LlmRuntime`, `Loops`로 구성된 공유 기본 하네스를 운영하고 있다고 가정한다. 기본 플랫폼 영속성(persistence) 기능은 데이터를 저장할 때와 전송할 때 모두 암호화하지만, 암호화 키는 플랫폼 팀이 보유하고 데이터는 공유 데이터베이스에 저장된다.

이때 경영진이 법무팀(Legal), 인사팀(HR)과 함께 인수합병(M&A) 거래를 추진하게 되었다. 이들이 쓰는 채팅 앱은 극비 문서를 다루기 때문에, 대화 내용이 공유 데이터베이스에 들어가서는 안 되며 플랫폼 엔지니어도 내용을 읽을 수 없어야 한다. 모든 세션은 법무팀과 인사팀이 직접 통제하는 AWS KMS 키로 암호화해, 전용 S3 버킷 같은 격리 저장소에 보관해야 한다. 이 변경이 플랫폼의 다른 세션이나 에이전트에 영향을 줘서도 안 된다.

![치비 서소영이 왼쪽의 일반 두루마리가 쌓인 열린 나무 선반과 떨어진 오른쪽 전용 철제 금고 상자 앞에 쪼그려 앉아, 하늘색 열쇠로 자물쇠를 단단히 잠그는 라인아트 삽화](https://img.seosoyoung.eiaserinnys.me/images/ramp-agent-harness-plugins/chibi-02-kms-vault.png)

단순히 에이전트 도구(tool)를 하나 더 만드는 정도로는 이 요구사항을 충족하기 어렵다. 런타임이 상태를 영속화하는 메커니즘 자체를 바꿔야 하기 때문이다. 그러나 플러그인 아키텍처에서는 `persistence`가 하나의 서비스 슬롯이므로, 기본 데이터베이스 대신 전용 저장소를 쓰고 KMS 봉투 암호화(AES-GCM)를 적용하는 플러그인만 따로 작성하면 된다.

```python
import os
import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from pydis.core import Context, Service
from pydis.plugins.sessions import Session

class EncryptedSessions(Service):
    provide = "persistence"
    requirements = ("sessions",)

    def __init__(self, ctx: Context, config: dict):
        super().__init__(ctx)
        self.key_arn = config["kms_key_arn"]
        self.store = config["data_store"]
        self.kms = boto3.client("kms")

    async def save(self, session: Session) -> None:
        key = self.kms.generate_data_key(
            KeyId=self.key_arn, KeySpec="AES_256"
        )
        nonce = os.urandom(12)
        ciphertext = AESGCM(key["Plaintext"]).encrypt(
            nonce, serialize_events(session.events), None
        )
        await self.store.put(
            session.id,
            {
                "encrypted_key": key["CiphertextBlob"],
                "nonce": nonce,
                "ciphertext": ciphertext,
            },
        )

    async def load(self, session_id: str) -> Session:
        record = await self.store.get(session_id)
        data_key = self.kms.decrypt(
            CiphertextBlob=record["encrypted_key"]
        )["Plaintext"]
        payload = AESGCM(data_key).decrypt(
            record["nonce"], record["ciphertext"], None
        )
        return self.ctx.sessions.restore(
            session_id, deserialize_events(payload)
        )
```

`EncryptedSessions`는 `provide = "persistence"`를 선언해 영속성 서비스 슬롯을 맡고, `requirements = ("sessions",)`로 세션 플러그인에 대한 의존성을 명시한다. 작성한 플러그인을 하네스에 연결하는 작업은 조립 코드에 한 줄을 더하는 것으로 끝난다.

```python
harness = await (
    Harness()
    .plugin(Sessions)
    .plugin(Projection)
    .plugin(Tools)
    .plugin(LlmRuntime)
    .plugin(Loops)
    ### simple, one-line change
    .plugin(
        EncryptedSessions,
        {
            "kms_key_arn": LEGAL_KMS_KEY_ARN,
            "data_store": LEGAL_S3_BUCKET,
        },
    )
    .build()
)
```

## 기업이 자체 하네스를 통제해야 하는 이유와 자기 적응형 에이전트

최근 Microsoft CEO Satya Nadella와 Palo Alto Networks CEO Nikesh Arora 같은 경영자들은 기업이 자사의 지능을 직접 통제하고 특정 외부 모델에 대한 의존도를 줄여야 한다고 강조해 왔다. 하네스도 사정은 다르지 않다. 응답을 만드는 것은 모델이지만, 그 지능을 실제 업무로 바꾸는 것은 하네스이기 때문이다. 따라서 모든 기업은 자사의 실제 업무 방식에 맞춰 조정할 수 있는 헤드리스 하네스를 갖출 필요가 있다.

지난 4년간 LLM을 다루면서 그가 체득한 원칙은 간결하다. 모델 호출에 불필요한 추상화를 덧붙이지 말라. `db.insert()`가 단순해서 좋은 것처럼 `llm.generate()`도 단순해서 다루기 쉽다. 하네스도 마찬가지여서 구조를 쉽게 읽고(legible) 역설계할 수 있어야 하며, 여기에 추가하는 모든 추상화는 스스로 존재 이유를 증명해야 한다.

이 가독성은 코드 유지보수 편의에 그치지 않고 더 큰 가능성으로 이어진다. 대부분의 기업은 커스텀 하네스를 바닥부터 구축하고 운영할 전담 플랫폼 팀을 두기 어렵다. 하지만 하네스 구조가 간결하고 플러그인마다 책임 범위가 명확하다면, 플러그인은 꼭 사람 엔지니어가 아니어도 작성할 수 있다. 기업의 워크플로와 도구, 표준 운영 절차(SOP)가 바뀌면, Glass 같은 에이전트가 거기에 맞는 기업별 Python 플러그인을 실시간으로 직접 작성하고 테스트해 저장하는 미래를 Osmonov는 내다본다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 332" role="img" aria-label="Glass가 공유 하네스 Laminar를 기반으로 A사, B사, C사 각각의 격리된 Python 플러그인을 운영하는 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d3-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d3-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="332" fill="var(--bg-2)"/>
  <rect x="24" y="20" width="672" height="62" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="40" y="46" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Glass</text>
  <text x="40" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">각 기업의 워크플로와 도구에 맞춰 실시간 적응</text>
  <line x1="130" y1="82" x2="130" y2="118" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d3-arr-ink)"/>
  <line x1="360" y1="82" x2="360" y2="118" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d3-arr-ink)"/>
  <line x1="590" y1="82" x2="590" y2="118" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d3-arr-ink)"/>
  <rect x="24" y="122" width="212" height="96" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="40" y="148" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">A사</text>
  <text x="40" y="175" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">approvals.py</text>
  <text x="40" y="198" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">erp_sync.py</text>
  <rect x="254" y="122" width="212" height="96" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="270" y="148" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">B사</text>
  <text x="270" y="175" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">escalations.py</text>
  <text x="270" y="198" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">crm_rules.py</text>
  <rect x="484" y="122" width="212" height="96" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="500" y="148" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">C사</text>
  <text x="500" y="175" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">kms_vault.py</text>
  <text x="500" y="198" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">eu_storage.py</text>
  <line x1="130" y1="218" x2="130" y2="250" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d3-arr-acc)"/>
  <line x1="360" y1="218" x2="360" y2="250" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d3-arr-acc)"/>
  <line x1="590" y1="218" x2="590" y2="250" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d3-arr-acc)"/>
  <rect x="24" y="254" width="672" height="62" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="40" y="280" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">공유 하네스 (Laminar)</text>
  <text x="40" y="302" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">세션, 도구 실행, 컨텍스트, 권한, 트레이싱</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 564" role="img" aria-label="Glass가 공유 하네스 Laminar를 기반으로 기업별 격리된 Python 플러그인을 운영하는 모바일 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d3m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d3m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="564" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="44" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">Glass</text>
  <text x="30" y="72" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">기업별 워크플로에 맞춰 실시간 적응</text>
  <line x1="175" y1="90" x2="175" y2="120" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d3m-arr-ink)"/>
  <rect x="16" y="124" width="318" height="282" fill="none" stroke="var(--rule-strong)" stroke-width="1"/>
  <rect x="28" y="136" width="294" height="78" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="42" y="165" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">A사</text>
  <text x="42" y="194" font-family="var(--mono)" font-size="15.5" fill="var(--ink-2)">approvals.py, erp_sync.py</text>
  <rect x="28" y="226" width="294" height="78" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="42" y="255" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">B사</text>
  <text x="42" y="284" font-family="var(--mono)" font-size="15.5" fill="var(--ink-2)">escalations.py, crm_rules.py</text>
  <rect x="28" y="316" width="294" height="78" fill="var(--bg)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="42" y="345" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--ink)">C사</text>
  <text x="42" y="374" font-family="var(--mono)" font-size="15.5" fill="var(--ink-2)">kms_vault.py, eu_storage.py</text>
  <line x1="175" y1="406" x2="175" y2="440" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d3m-arr-acc)"/>
  <rect x="16" y="444" width="318" height="104" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="474" font-family="var(--sans)" font-size="16.5" font-weight="700" fill="var(--accent-ink)">공유 하네스 (Laminar)</text>
  <text x="30" y="502" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">세션, 도구 실행, 컨텍스트</text>
  <text x="30" y="528" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">권한, 트레이싱</text>
</svg>
<figcaption>하나의 공유 하네스를 바탕으로 기업마다 격리된 Python 플러그인을 운영하는 구상 (출처: Glass News 원문 도식을 한국어로 재구성).</figcaption>
</figure>

## 가장 흥미로운 지점

이 글에서 가장 의외였던 것은 "모델 호출에 불필요한 추상화를 덧붙이지 말라"는 단순성 원칙이 글 끝의 자기 적응형 에이전트 구상까지 이어진다는 점이다. 보통은 개발자가 디버깅하기 쉽도록 아키텍처의 가독성을 강조한다. 이 글에서는 시선이 조금 다르다. 하네스가 단순하고 플러그인 인터페이스가 명확해야 사람 개발자와 더불어 에이전트 스스로도 런타임 플러그인을 작성하고 검증할 수 있기 때문이다.

법무팀과 인사팀의 M&A 대화를 암호화하는 사례도 실무적으로 설득력이 높다. 많은 조직이 에이전트에 새 요구사항이 생기면 프롬프트를 고치거나 외부 도구를 추가해 해결하려 든다. 하지만 도구를 추가해서는 해결할 수 없고, 런타임의 영속성 슬롯 자체를 교체해야 하는 요구사항이 분명히 존재한다. 하네스를 플러그인 단위로 설계해 두면, 이런 예외 때문에 플랫폼 전체를 처음부터 다시 만들지 않아도 된다. 저자의 짧은 코드가 그 점을 보여 준다.

## 출처

Glass News (Ramp), Alexander Osmonov, 2026년 12월 9일.

- 원문: <https://glass.ramp.com/news/what-every-agent-harness-is-missing>
- 언급된 논문: Yifan Shi, Wei Zhang, Tianyi Cui, *A Programming Paradigm for Spatiotemporal Composability*, arXiv:2608.25512, 2026년 8월 26일 (<https://arxiv.org/abs/2608.25512>)
- 관련 오픈소스: Cordis (<https://github.com/cordiverse/cordis>), Pydis (<https://github.com/os-monov/pydis>)
- 삽화: 치비 서소영 삽화 2장은 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조해 <span style="white-space:nowrap">gpt-image-2.6-flare</span>로 따로 생성했다.

[^deepseek-paper]: 원문은 이 논문을 DeepSeek가 발표한 것으로 소개한다. arXiv에 등록된 저자는 Yifan Shi, Wei Zhang, Tianyi Cui이며, 날짜는 2026년 8월 26일이다.
[^paper-abstract]: 두 개념의 정의는 원문이 인용한 논문(arXiv:2608.25512)의 초록에서 가져와 보충했다.
[^laminar-note]: 여기서 Laminar는 Ramp가 자체 구축한 맞춤형 에이전트 하네스 겸 관리형 에이전트 플랫폼을 가리키며, 동명의 오픈소스 관측 플랫폼(Laminar AI)과는 별개다.
[^levie-quote]: Aaron Levie의 X 포스트 (<https://x.com/levie/status/2127123010494865813>).
