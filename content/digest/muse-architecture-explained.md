---
title: "Muse Architecture Explained: Agent Loops, Dedicated VMs, Memory, and Background Work"
date: 2026-12-15T11:30:00+09:00
tags: ["Meta", "AI 에이전트", "하네스", "컨텍스트 관리", "메모리"]
categories: ["에이전트와 코딩"]
subjects: ["하네스와 에이전트 설계"]
summary: "CodePick의 기술 가이드를 정리한다. 메타의 개인 에이전트 제품 Muse(muse.ai)가 전용 VM 안의 하네스 Hatch와 메모리, 외부 추론 인프라, 셀 바깥으로 분리된 상태와 권한 서비스를 어떻게 조합해 장기 작업을 수행하는지 분석한 글이다. 공개 문서와 채팅 관찰로 확인된 구조와 아직 확인되지 않은 범위를 구분했다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/muse-architecture-explained/02-cover.png"
  alt: "치비 서소영이 작은 책상 위 투명한 유리 상자(전용 VM) 안에 중첩된 내부 상자와 하늘색 톱니바퀴를 살피며, 유리 상자 밖 구름 노드로 갔다가 돌아오는 하늘색 순환 화살표를 손가락으로 따라가는 라인아트 일러스트"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/muse-architecture-explained/02-cover.png"
---

## 3줄 요약

1. 메타(Meta)의 개인 에이전트 제품 **Muse**(muse.ai)의 아키텍처 해설이다. 기술 가이드 사이트 CodePick이 2026년 9월 24일에 공개했다. 메타 공식 문서에 더해, Muse가 보고한 내부 문서, 도구 스키마, 실행 메타데이터까지 종합했다. 이 보고는 9월 23일 메인 채팅에서 승인된 질의로 받은 것이다.
2. Muse는 모델(Muse Spark) 단독으로 작동하는 채팅 도구가 아니다. 사용자별 전용 VM 안에 `systemd-nspawn` 런타임 셀을 두고 에이전트 루프 제어기 **Hatch**를 실행한다. 모델 추론 요청은 프록시를 통해 VM 바깥 인프라로 나가며, 상태 저장과 권한 판정(Sentinel, `hatch-authd`) 역시 런타임 셀 바깥의 격리 서비스가 처리한다.
3. CodePick은 에이전트를 설계할 때 이력, 영구 메모리, 현재 컨텍스트를 구분해 다루라고 강조한다. 백그라운드 작업의 완료 단계(트리거, 실행, 인계, 사용자 수신)를 각각 추적하고, 실행 요청, 승인, 실행 결과도 분리하라고 말한다. 원문 작성자는 VM에 직접 로그인하지 않았고 전체 실행 로그도 보지 못했다. 이 때문에 인그레스, 스케줄링, 복구 정책처럼 아직 확인되지 않은 부분은 따로 밝혔다.

## Muse를 이해하는 기본 모형

Muse Spark가 추론을 담당하는 언어 모델이라면, 개인 제품인 **Muse**(muse.ai)는 모델에 하네스, 전용 컴퓨팅 환경, 도구, 상태 저장소, 권한 체계를 결합한 시스템이다.[^api]

Muse는 모델에 작업 자료를 전달해 판단을 받는다. 그러면 하네스 **Hatch**가 다음 단계를 실행하고, 그 결과를 다시 모델에 돌려준다. 여기에 메모리, 영속 상태, 백그라운드 실행이 더해져 하나의 작업이 여러 대화에 걸쳐 이어진다.

시스템을 살필 때 염두에 둘 질문은 세 가지다.

1. **누가 작업을 진행하는가**: 모델은 현재 보이는 자료를 바탕으로 판단을 내리고, Hatch는 실행을 조율해 다음 입력을 준비한다.
2. **무엇이 대화 밖에서도 유지되는가**: 파일, 메모리, 실행 상태는 추론 요청 한 번이 끝난 뒤에도 남는다. 반면 현재 컨텍스트에는 그중 추려 낸 자료만 들어간다.
3. **실제 동작은 언제 일어나는가**: 모델이 도구 호출을 요청해도 그 시점에 바로 실행되지는 않는다. 필요한 권한 승인을 거치고 실행까지 끝나야 작업이 완료된다.

이 분석은 2026년 9월 23일 관찰 자료와 9월 24일 재확인한 공식 문서를 토대로 한다.[^scope]

## 아키텍처: 메타 백엔드 안의 전용 VM

메타는 자사 백엔드에 사용자별 전용 VM을 두고, VM 안의 `systemd-nspawn`[^nspawn] 런타임 셀에서 **Hatch**를 실행한다. 모델 추론을 할 때는 프록시를 거쳐 VM 바깥의 추론 인프라를 호출한다. 외부 텔레메트리 경로도 갖추고, VM을 지속적으로 백업한다.

격리는 두 겹이다. 먼저 사용자별 전용 **VM**이 있고, 그 안에 다시 **런타임 셀**이 있다. 컨테이너인 런타임 셀에서 프로세스 목록을 조회하면 이 컨테이너에 노출된 환경만 보인다. 따라서 특정 서비스가 컨테이너 프로세스 목록에 나타나지 않는다고 해서, 그 서비스가 다른 물리 머신에서 실행된다고 단정할 수는 없다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 626" role="img" aria-label="사용자 클라이언트, 메타 백엔드 외부 추론과 플랫폼 기능, 사용자별 전용 VM 내부의 런타임 셀과 격리 서비스, 외부 커넥터로 이어지는 Muse 아키텍처 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d1-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d1-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="626" fill="var(--bg-2)"/>
  <rect x="160" y="16" width="400" height="58" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="176" y="40" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">사용자 기기 클라이언트</text>
  <text x="176" y="61" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">목표와 제약 조건, 실행 결과, 승인 응답</text>
  <rect x="20" y="96" width="680" height="422" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="34" y="118" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">메타 호스팅 백엔드</text>
  <rect x="36" y="130" width="322" height="62" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="50" y="154" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">VM 외부: 모델 추론 인프라</text>
  <text x="50" y="176" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">컨텍스트 입력 → 답변 또는 도구 요청</text>
  <rect x="374" y="130" width="310" height="62" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="388" y="154" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">플랫폼 기능</text>
  <text x="388" y="176" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">VM 호스팅, 지속 백업, 텔레메트리</text>
  <rect x="36" y="218" width="648" height="284" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="50" y="241" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">사용자별 전용 VM</text>
  <rect x="50" y="254" width="390" height="234" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="64" y="276" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">런타임 셀 (systemd-nspawn)</text>
  <rect x="64" y="288" width="362" height="72" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="78" y="314" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">Hatch: 에이전트 루프 제어기</text>
  <text x="78" y="338" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">컨텍스트 구성 → 도구 실행 → 결과 수집</text>
  <rect x="64" y="396" width="174" height="76" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="76" y="423" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">메모리와 파일</text>
  <text x="76" y="446" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">참고 자료와 산출물</text>
  <rect x="252" y="396" width="174" height="76" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="264" y="423" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">도구와 서브태스크</text>
  <text x="264" y="446" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">내용, 상태, 오류</text>
  <rect x="454" y="254" width="216" height="234" fill="var(--bg-2)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="468" y="276" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">셀 외부 격리 서비스</text>
  <rect x="468" y="288" width="188" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="480" y="314" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">추론 프록시와 안전</text>
  <text x="480" y="338" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">외부 모델 추론 호출</text>
  <rect x="468" y="396" width="188" height="76" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="480" y="423" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">상태와 권한 서비스</text>
  <text x="480" y="446" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">PostgreSQL, Sentinel</text>
  <path d="M 160 45 L 12 45 L 12 324 L 60 324" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1-arr-ink)" marker-end="url(#d1-arr-ink)"/>
  <path d="M 197 192 L 197 205 L 624 205 L 624 284" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-start="url(#d1-arr-acc)" marker-end="url(#d1-arr-acc)"/>
  <line x1="426" y1="324" x2="464" y2="324" stroke="var(--accent)" stroke-width="1.5" marker-start="url(#d1-arr-acc)" marker-end="url(#d1-arr-acc)"/>
  <line x1="151" y1="360" x2="151" y2="392" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1-arr-ink)" marker-end="url(#d1-arr-ink)"/>
  <line x1="339" y1="360" x2="339" y2="392" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1-arr-ink)" marker-end="url(#d1-arr-ink)"/>
  <text x="245" y="382" font-family="var(--sans)" font-size="13" fill="var(--ink-2)" text-anchor="middle">결과 → 다음 컨텍스트</text>
  <line x1="426" y1="434" x2="464" y2="434" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1-arr-ink)" marker-end="url(#d1-arr-ink)"/>
  <rect x="130" y="548" width="460" height="62" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="146" y="573" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">외부 웹사이트와 커넥터</text>
  <text x="146" y="595" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">콘텐츠와 실행 결과 반환</text>
  <path d="M 562 472 L 562 544" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1-arr-ink)" marker-end="url(#d1-arr-ink)"/>
  <text x="548" y="534" font-family="var(--sans)" font-size="13" fill="var(--ink-2)" text-anchor="end">제어 대상 동작은 권한 승인 필요</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 1184" role="img" aria-label="클라이언트, 메타 백엔드 외부 추론과 플랫폼 기능, 사용자 전용 VM 내부의 런타임 셀과 격리 서비스, 외부 커넥터를 세로로 정리한 Muse 아키텍처 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d1m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d1m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="1184" fill="var(--bg-2)"/>
  <rect x="20" y="16" width="322" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="45" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">사용자 기기 클라이언트</text>
  <text x="34" y="71" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">목표와 제약, 결과, 승인 응답</text>
  <rect x="20" y="108" width="322" height="942" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="34" y="134" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">메타 호스팅 백엔드</text>
  <rect x="30" y="148" width="290" height="74" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="44" y="177" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">플랫폼 기능</text>
  <text x="44" y="203" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">VM 호스팅, 지속 백업, 텔레메트리</text>
  <rect x="30" y="234" width="290" height="74" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="44" y="263" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--accent-ink)">VM 외부: 모델 추론 인프라</text>
  <text x="44" y="289" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">컨텍스트 → 답변 또는 도구 요청</text>
  <rect x="26" y="328" width="296" height="708" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="40" y="356" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">사용자별 전용 VM</text>
  <rect x="44" y="370" width="250" height="368" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="54" y="396" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">런타임 셀 (systemd-nspawn)</text>
  <rect x="52" y="410" width="222" height="82" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="62" y="440" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">Hatch: 에이전트 루프 제어기</text>
  <text x="62" y="470" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">컨텍스트 구성과 결과 수집</text>
  <line x1="82" y1="492" x2="82" y2="540" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1m-arr-ink)" marker-end="url(#d1m-arr-ink)"/>
  <text x="94" y="523" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">결과 → 다음 컨텍스트</text>
  <rect x="52" y="544" width="222" height="74" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="62" y="573" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">메모리와 파일</text>
  <text x="62" y="599" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">참고 자료와 산출물</text>
  <rect x="52" y="644" width="222" height="74" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="62" y="673" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">도구와 서브태스크</text>
  <text x="62" y="699" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">내용, 상태, 오류</text>
  <rect x="44" y="758" width="250" height="262" fill="var(--bg-2)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="54" y="784" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">셀 외부 격리 서비스</text>
  <rect x="52" y="800" width="222" height="82" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="62" y="830" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">추론 프록시와 안전</text>
  <text x="62" y="860" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">외부 모델 추론 호출</text>
  <rect x="52" y="914" width="222" height="82" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="62" y="944" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">상태와 권한 서비스</text>
  <text x="62" y="974" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">PostgreSQL, Sentinel</text>
  <path d="M 20 53 L 8 53 L 8 451 L 48 451" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1m-arr-ink)" marker-end="url(#d1m-arr-ink)"/>
  <path d="M 320 271 L 333 271 L 333 854 L 278 854" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-start="url(#d1m-arr-acc)" marker-end="url(#d1m-arr-acc)"/>
  <path d="M 274 438 L 308 438 L 308 828 L 278 828" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-start="url(#d1m-arr-acc)" marker-end="url(#d1m-arr-acc)"/>
  <path d="M 274 470 L 284 470 L 284 681 L 278 681" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1m-arr-ink)" marker-end="url(#d1m-arr-ink)"/>
  <path d="M 52 681 L 35 681 L 35 955 L 48 955" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1m-arr-ink)" marker-end="url(#d1m-arr-ink)"/>
  <line x1="163" y1="996" x2="163" y2="1090" stroke="var(--ink-2)" stroke-width="1.5" marker-start="url(#d1m-arr-ink)" marker-end="url(#d1m-arr-ink)"/>
  <text x="175" y="1078" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">승인된 동작만 실행</text>
  <rect x="20" y="1094" width="322" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="1123" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">외부 웹사이트와 커넥터</text>
  <text x="34" y="1149" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">콘텐츠와 실행 결과 반환</text>
</svg>
<figcaption>메타 호스팅 백엔드의 구성: 전용 VM, VM 바깥의 추론 인프라, 셀 바깥 격리 서비스가 맡는 역할 (출처: CodePick 원문 도식을 한국어로 재구성).</figcaption>
</figure>

시스템을 이루는 다섯 구성 요소는 각기 다른 책임을 맡는다. 이는 메타의 Agent frameworks 문서가 설명하는 역할 분담과 일치한다. Hatch의 내부 모듈에 일대일로 대응하는 목록이라기보다 이해를 돕기 위한 개념상의 분류다.

| 구성 요소 | 담당하는 역할 |
| --- | --- |
| 클라이언트 | 목표와 수정 지시 전달, 결과 수신, 권한 승인 응답 |
| 모델 | 현재 주어진 자료를 보고 답변을 생성하거나 도구 호출 제안 |
| Hatch(하네스) | 입력 컨텍스트 구성, 도구 호출 전달, 결과 수집, 다음 반복 진행 |
| 도구와 작업 파일 | 호출 인자를 실행 결과, 산출물, 재사용 자료로 변환 |
| 상태와 권한 서비스 | 진행 상태 기록, 통제 대상 동작의 실행 허용 여부 판정 |

## 작업 하나가 에이전트 루프를 거치는 과정

사용자가 "개발자 도구 3종의 배포 방식을 비교해 보고서를 써 달라"고 요청했다고 가정하자. CodePick은 운영 로그를 그대로 옮기는 대신, 전형적인 작업 흐름을 네 단계로 풀어 설명한다.

먼저 런타임이 이번 추론 요청에 넣을 **현재 입력**(컨텍스트)을 조립한다. 사용자의 목표, 관련 이력, 확보된 근거, 제약 조건, 호출 가능한 도구 정의가 모두 이 입력에 포함된다. 모델이 판단할 수 있는 범위는 이 입력에 담긴 자료로 한정된다. 작업 디렉터리에 파일이 저장되어 있더라도, 그 내용이 이번 컨텍스트에 들어오지 않았다면 모델은 그 파일을 읽지 못한 것이다.

입력이 준비되면 **모델이 판단**을 내린다. 모델은 외부 출처를 추가로 조회하는 도구 호출을 제안하거나, 이미 정보가 충분하다고 판단해 최종 답변을 내놓는다. 도구 호출은 "이 인자로 이 작업을 수행하겠다"는 의사를 밝힌 것이다. 모델이 도구 호출을 생성했다고 해서 웹 페이지가 수집되었거나 보고서 파일이 만들어졌다는 뜻은 아니다.

도구 호출이 나오면 런타임이 **실행과 관찰**을 맡는다. 모델의 요청을 도구로 보내거나, 실행을 통제하는 서비스에 넘긴다. 반환값에는 웹 페이지 본문, 생성된 파일 경로, 성공 상태가 담길 수도 있고, 반대로 권한 거부, 시간 초과, 오류가 담길 수도 있다.

마지막으로 **실행 결과를 다음 반복에 반영**한다. 모델은 다음 판단을 추측에 맡기지 말고, 방금 돌아온 **실제 반환값**을 근거로 내려야 한다. 실패했다면 다른 출처를 찾거나 접근법을 바꾸고, 정보가 빠졌으면 사용자에게 묻고, 자료가 다 모였으면 보고서를 마무리한다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 250" role="img" aria-label="목표와 제약에서 시작해 VM 내부 Hatch 컨텍스트 구성, VM 외부 모델 추론, 답변 또는 도구 실행과 결과 반환으로 이어지는 에이전트 루프 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d2-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d2-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="250" fill="var(--bg-2)"/>
  <rect x="20" y="24" width="150" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="34" y="52" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">1. 목표와 제약</text>
  <text x="34" y="75" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">사용자 요청 입력</text>
  <line x1="170" y1="60" x2="202" y2="60" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2-arr-ink)"/>
  <rect x="206" y="24" width="212" height="72" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="220" y="52" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">2. Hatch 컨텍스트 조립</text>
  <text x="220" y="75" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">전용 VM 내부에서 입력 구성</text>
  <line x1="418" y1="60" x2="450" y2="60" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d2-arr-acc)"/>
  <rect x="454" y="24" width="246" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="468" y="52" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">3. 모델 추론 (VM 외부)</text>
  <text x="468" y="75" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">답변 생성 또는 도구 호출 제안</text>
  <line x1="577" y1="96" x2="577" y2="152" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2-arr-ink)"/>
  <text x="588" y="130" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">충분하면 답변</text>
  <rect x="454" y="156" width="246" height="72" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="468" y="184" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">최종 답변 전달 및 대기</text>
  <text x="468" y="207" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">클라이언트에 결과 반환</text>
  <path d="M 480 96 L 480 124 L 312 124 L 312 152" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d2-arr-acc)"/>
  <text x="396" y="117" font-family="var(--sans)" font-size="13" fill="var(--accent)" text-anchor="middle">도구 요청 시</text>
  <rect x="206" y="156" width="212" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="220" y="184" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">4. 도구 실행과 관찰</text>
  <text x="220" y="207" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">실제 결과, 거부, 오류 수집</text>
  <path d="M 206 192 L 176 192 L 176 124 L 240 124 L 240 100" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d2-arr-acc)"/>
  <text x="164" y="164" font-family="var(--sans)" font-size="13" fill="var(--accent)" text-anchor="end">반환값을</text>
  <text x="164" y="183" font-family="var(--sans)" font-size="13" fill="var(--accent)" text-anchor="end">다음 컨텍스트로</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 584" role="img" aria-label="목표 입력부터 Hatch 컨텍스트 조립, 외부 모델 추론, 최종 답변 또는 도구 실행과 피드백 순환을 세로로 정리한 에이전트 루프 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="d2m-arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="d2m-arr-acc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="584" fill="var(--bg-2)"/>
  <rect x="24" y="16" width="292" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="38" y="45" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">1. 목표와 제약</text>
  <text x="38" y="70" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">사용자 요청 입력</text>
  <line x1="170" y1="88" x2="170" y2="116" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2m-arr-ink)"/>
  <rect x="24" y="120" width="292" height="74" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="38" y="149" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--accent-ink)">2. Hatch 컨텍스트 조립</text>
  <text x="38" y="175" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">전용 VM 내부에서 입력 구성</text>
  <line x1="170" y1="194" x2="170" y2="222" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d2m-arr-acc)"/>
  <rect x="24" y="226" width="292" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="38" y="255" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">3. 모델 추론 (VM 외부)</text>
  <text x="38" y="281" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">답변 생성 또는 도구 호출 제안</text>
  <line x1="170" y1="300" x2="170" y2="334" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d2m-arr-acc)"/>
  <text x="182" y="322" font-family="var(--sans)" font-size="15.5" fill="var(--accent)">도구 요청 시</text>
  <rect x="24" y="338" width="292" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="38" y="367" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">4. 도구 실행과 관찰</text>
  <text x="38" y="393" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">실제 결과, 거부, 오류 수집</text>
  <path d="M 24 375 L 10 375 L 10 157 L 20 157" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#d2m-arr-acc)"/>
  <text x="24" y="438" font-family="var(--sans)" font-size="15.5" fill="var(--accent)">← 반환값을 다음 컨텍스트로</text>
  <path d="M 316 263 L 336 263 L 336 525 L 320 525" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#d2m-arr-ink)"/>
  <text x="316" y="472" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)" text-anchor="end">충분하면 답변</text>
  <rect x="24" y="488" width="292" height="74" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="38" y="517" font-family="var(--sans)" font-size="16" font-weight="700" fill="var(--ink)">최종 답변 전달 및 대기</text>
  <text x="38" y="543" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">클라이언트에 결과 반환</text>
</svg>
<figcaption>전용 VM 내부의 Hatch와 VM 외부 추론을 오가며 실제 실행 결과를 다음 컨텍스트에 반영하는 에이전트 루프 (출처: CodePick 원문 흐름도를 한국어로 재구성).</figcaption>
</figure>

이 구조는 메타의 Tool calling 문서가 보여 주는 요청, 실행, 결과 반환 패턴과 논리적으로 같다. 단, 루프는 피드백 구조를 설명하는 그림일 뿐, 모든 작업을 하나의 대기열에 넣어 차례로 처리하라는 규칙은 아니다. 작업 하나가 여러 번의 반복을 거칠 수도 있고, 독립적인 하위 과제를 병렬로 실행할 수도 있다.

## 메모리, 이력, 컨텍스트는 역할이 다르다

에이전트는 정보를 이력, 영구 메모리, 현재 컨텍스트라는 세 가지 형태로 다룬다. 이전 대화와 실행 기록 원본이 **이력**(history)이고, 미래 작업에 쓰려고 추려 둔 정보가 **영구 메모리**(persistent memory)다. 반면 지금 모델에 보내는 이번 요청에 직접 담긴 자료가 **현재 컨텍스트**(current context)에 해당한다.

메타의 제품 설계 소개 글은 사용자가 직접 열어 보고 편집할 수 있는 메모리 파일을 언급한다. CodePick의 조사 때 Muse가 보고한 문서와 도구 설명을 보면, 정보를 변환하는 방식은 네 가지다.

| 방식 | 변환 내용 | 목적과 정보 손실 |
| --- | --- | --- |
| 이력 압축 | 긴 이력 → 요약문과 최근 항목 유지 | 현재 작업을 이어가기 위한 조치이며 세부 내용 일부가 생략됨 |
| 메모리 통합 | 대화와 경험 → 장기 보존 정보와 노트 | 미래 작업을 지원하는 용도이며 원본 대화록 전체를 보관하지는 않음 |
| 온디맨드 스킬 읽기 | 짧은 설명 → 상세 지침 | 필요할 때 절차와 제약을 불러옴. 스킬을 읽는다고 권한이 생기지는 않음 |
| 지연 도구 로딩 | 네임스페이스 개요 → 전체 스키마 | 도구 호출 형식을 알려 줄 뿐 스키마 자체가 실행 코드는 아님 |

예를 들어 사용자가 "보고서를 쓸 때는 공식 출처를 선호한다"고 말했다고 하자. 이 발언 자체는 이력에 남고, 여기서 추려 낸 선호 사항은 메모리로 정리된다. 그러나 다음번 보고서를 쓸 때 이 선호가 추론에 반영되려면, 관련 자료가 다시 **현재 컨텍스트**에 포함되어야 한다. "저장되어 있음", "검색 가능함", "이번 턴에 로드됨"은 서로 다른 상태다. "메모리에 그 정보가 들어 있다"는 주장과 "모델이 이번 턴에 그 정보를 보았다"는 주장은 서로 다른 근거가 필요하다.

관찰에서 확인된 구체적인 기록도 있다. Muse는 트리거 정보와 압축 전후 토큰 수를 담은 `compaction_checkpoint` 레코드 7건을 보고했다. 이 기록은 샘플 환경에 압축 체크포인트가 존재한다는 점을 확인해 준다. 레코드에 모델 필드가 빠져 있어, 압축 전용 모델을 별도로 두는지나 임계값을 고정해 두었는지는 확인하지 못했다.

보고된 인터페이스에는 메모리를 검색하는 `memory_search`와 지정한 채팅의 메시지를 읽는 `chat.read_messages`가 별도로 마련되어 있었다. 클라이언트에는 별도의 채팅 검색 화면이 제공된다. 따라서 `chat.read_messages`가 지정한 채팅을 읽는 기능이라는 이유로 제품 전체에 채팅 검색 기능이 없다고 볼 수는 없다. 또한 이 관찰은 9월 23일 환경의 단면일 뿐, 공개된 고정 인터페이스 규약은 아니다. 어떤 벡터 데이터베이스나 원격 인덱스, 검색 알고리즘을 쓰는지도 알려 주지 않는다.

## 백그라운드 작업은 완료 단계가 여럿이다

앱을 닫은 뒤에도 작업이 이어지려면 서버 측 실행, 진행 상태 기록, 결과를 되돌려 줄 경로가 필요하다. 메타의 설계 소개 글은 예약 실행과 이벤트 기반 작업을 설명하면서, 결과가 나왔을 때 사용자에게 알림을 보낼지 판단하는 단계를 함께 언급한다.

백그라운드 작업이 제대로 끝났는지 점검할 때는 네 가지를 각각 확인해야 한다.

| 단계 | 확인할 질문 |
| --- | --- |
| 트리거 | 예약 시각이 도래했거나 관련 이벤트가 발생했는가 |
| 실행 | 실행 인스턴스가 생성됐는가, 어떤 상태 값을 보고했는가 |
| 인계 | 메인 에이전트가 후속 조치를 취할 수 있는 결과를 전달받았는가 |
| 사용자 수신 | 알림 발송이 결정되었고 사용자 기기까지 전달이 완료되었는가 |

이 네 단계는 어디에서 문제가 생겼는지 찾기 위한 점검 틀이다. 조사에서는 `succeeded`로 기록된 cron 작업 3건, 성공한 메모리 통합 실행 1건, 워커 식별자가 연결된 서브태스크 완료 인계 5건이 확인되었다. 이 샘플들은 실행과 인계가 동작한 사례이기는 하지만, 예약 트리거부터 사용자 알림 도달까지 하나로 이은 추적 기록(joined trace)은 아니다.

마찬가지로 인계 중복을 확인하는 테이블 한 곳에 일치하는 행이 없어도, 다른 메시지 경로까지 기록이 없다고 볼 수는 없다. 연결 키가 없으면 중간에 무슨 일이 있었는지 알 수 없다.

### 서브에이전트는 무엇을 물려받고 시작하는가

Muse가 보고한 `subagent.spawn` 스키마에 따르면, 일반 서브태스크는 부모 대화록(transcript)을 물려받고 시작한다. 그 뒤 부모와 자식 에이전트는 각자 독립적으로 진행하고, 런타임이 자식의 결과를 부모에게 돌려준다. 대화록 스냅샷을 어디까지 자르는지, 어떤 규칙으로 정리하는지는 명확히 확인되지 않았으며, 부모와 자식이 하나의 컨텍스트를 실시간으로 함께 고쳐 쓴다는 증거도 없다. 핵심은 **배경을 물려받아도 이후의 진행 상황은 별도로 전달해야 한다**는 점이다. 자식이 부모의 초기 자료를 알고 시작했다고 해서, 부모가 자식의 이후 행동을 자동으로 알게 되지는 않는다.

## 권한은 실행과 분리된 별도 체계다

메타는 PostgreSQL, `hatch-authd`, Sentinel, 통제 대상 커넥터 워커, 브라우저 브로커를 런타임 셀 바깥에 배치한다. 이 가운데 Sentinel이 권한이 있는지 판정하고, 사용자 승인이 필요한 경우 클라이언트와 직접 승인 요청을 주고받는다.

앞선 보고서 사례를 다시 보자. 보고서를 작성하는 동작과 완성된 보고서를 누군가에게 발송하는 동작은 별개다. 모델이 발송 요청을 생성한 뒤에도 실행은 승인 대기 중이거나, 거부되었거나, 오류가 났을 수 있다. 후속 기록은 이 차이를 그대로 보존해야 한다.

![치비 서소영이 투명 유리 칸막이로 나뉜 낮은 나무 책상 뒤에 앉아, 왼쪽의 접힌 제안서 종이와 오른쪽의 봉투, 하늘색 체크 승인 도장, 하늘색 자물쇠를 살피며 유리 칸막이에 한 손을 대고 관문을 점검하는 라인아트 일러스트](https://img.seosoyoung.eiaserinnys.me/images/muse-architecture-explained/chibi-02-permission-gate.png)

엔지니어링 관점에서 다음 세 가지는 효력이 서로 다르다.

- **모델 출력**: 수행하려는 동작을 제안하는 의사 표현이다.
- **권한 상태**: 통제 대상 동작이 승인되었는지를 나타낸다.
- **실행 결과**: 어떤 일이 일어났는지를 남긴 기록이다.

이 세 가지를 대화 문장 하나로 뭉뚱그리면 의도와 승인, 완료를 혼동하기 쉽다. CodePick은 이 셋을 구분하는 것을 Muse 아키텍처에서 얻을 수 있는 중요한 설계 교훈으로 꼽는다.

## 자기 개선이 이후 작업에 영향을 미치는 경로

관찰 자료로 뒷받침되는 자기 개선 경로는 네 단계다. 먼저 **과제 경험**이 축적되면, 그 결과를 바탕으로 **메모리나 스킬 문서를 개정**한다. 개정된 문서가 **이후 작업의 컨텍스트**에 들어가면 에이전트의 **행동이 달라진다**.

성공적인 절차를 스킬 문서에 적어 두면 비슷한 과제가 다시 들어왔을 때 유용한 지침이 된다. 눈으로 확인할 수 있는 변화는 우선 에이전트가 읽는 문서와 메모리에서 생긴다. 메모리 통합 실행이 성공했다고 보고되어도, 파일이 바뀌었는지는 산출물을 직접 열어 확인해야 한다. 또 사용자 전용 VM에서 실행되는 자기 개선 작업이 기반 모델의 가중치를 서비스 중에 갱신한다는 증거는 이번 조사에서 나오지 않았다.

## 아직 확인되지 않은 범위

원문은 과잉 추론을 막으려고, 관찰한 단서로 어디까지 해석할 수 있는지를 표로 정리했다.

| 관찰 내용 또는 주장 | 근거가 뒷받침하는 해석 |
| --- | --- |
| 컨테이너 프로세스 목록에 특정 서비스가 없음 | 컨테이너 가시성이 제한되어 있을 뿐이며, 그 서비스가 VM 외부에 있다는 증거는 아님 |
| 압축 레코드나 관련 바이너리 문자열이 존재함 | 구현 단서는 있지만, 실제로 쓰이는 모델, 임계값, 라우팅 방식은 알 수 없음 |
| 메모리 검색이 관련 내용을 반환함 | 검색 기능이 존재한다는 뜻일 뿐, 인덱스 저장소와 검색 알고리즘은 확인되지 않음 |
| 클린업 레코드가 평균 90분 간격으로 나타남 | 레코드 간격 측정값일 뿐이며, 부팅 기록 대조 없이는 VM 재부팅 주기로 볼 수 없음 |
| 백그라운드 실행이 성공함 | 실행 상태가 성공으로 보고되었을 뿐, 메모리 변경이나 사용자 전달을 보장하지 않음 |
| VM 백업이 존재함 | 실행 중이던 작업이 무엇이든 손실 없이 복구된다거나 정확히 한 번만 실행된다는 보장은 아님 |

이 밖에 인그레스, 푸시 전달, VM 스케줄링 구조도 이번 자료만으로는 확인되지 않았다. 재시도, 중복 제거, 복구의 전체 규칙도 그렇고, 메모리 인덱스와 압축 정책도 마찬가지다.

## 에이전트 개발자가 점검할 네 가지 질문

마지막으로 원문은 에이전트를 만드는 사람이 자기 시스템을 점검할 질문 네 가지를 제시한다.

1. **한 번의 반복을 추적할 수 있는가**: 특정 턴의 모델 입력, 제안된 도구 호출, 실제 반환값, 루프를 계속 진행한 이유를 각각 찾아낼 수 있어야 한다.
2. **정보의 형태를 구분하고 있는가**: 원본 실행 기록, 요약문, 영구 메모리, 현재 입력 컨텍스트는 쓰임새가 다르므로 구분해 관리하는 편이 맞다.
3. **비동기 작업의 완료 단계가 구분되어 있는가**: 실행 성공, 메인 에이전트의 결과 수신, 사용자 기기 전달을 각각 관찰할 수 있어야 한다.
4. **권한 승인 상태가 독립되어 있는가**: 모델이 쓴 문장 하나를 실행 요청, 승인, 완료 증거로 한꺼번에 취급해서는 안 된다.

Muse는 역할을 이렇게 분담해 장기 작업을 수행하도록 설계된 시스템이다. 이 구조에서 모델은 그때그때의 판단에 집중하고, 런타임은 행동과 피드백을 잇는다. 과거 정보를 다음 작업으로 넘기는 일은 정보 관리 체계가, 실행 범위를 통제하는 일은 권한 서비스가 각각 담당한다.

## 가장 흥미로운 지점

이 해설에서 내가 배운 것은 아키텍처 자체보다 **증거를 다루는 태도**였다. 에이전트 제품이 나오면 채팅 질의나 프로세스 목록에서 얻은 단서 몇 개로 전체 인프라가 어떻다고 단정하는 글이 흔히 나온다. CodePick은 반대다. 컨테이너에서 서비스가 안 보여도 VM 밖에 있다고 보지 않고, 클린업(cleanup) 레코드가 평균 90분 간격이어도 VM 재부팅 주기로 해석하지 않는다. 관찰한 것과 추측한 것을 끝까지 구분해 쓴 덕분에, 독자는 무엇을 믿고 무엇을 유보해야 할지 알 수 있다.

설계 면에서는 두 가지 구분이 인상적이다. 하나는 정보의 "저장됨, 검색 가능함, 이번 턴에 로드됨"을 구분해 보는 것이고, 다른 하나는 "모델 출력, 권한 상태, 실행 결과"를 분리해 보는 것이다. 에이전트가 복잡해지면, 장애의 상당수는 모델의 지능이 모자라서라기보다 서로 다른 상태를 하나로 여기는 데서 생긴다고 나는 본다. 메모리에 적어 두었으니 모델이 알 것이다, 백그라운드 작업이 성공했으니 사용자도 결과를 받았을 것이다. 이런 가정이 왜 틀릴 수 있는지를 이 해설은 시스템 구조로 보여 준다.

## 출처

CodePick, 2026년 9월 24일 발행.

- 원문: <https://codepick.dev/en/guides/muse-architecture/>
- 참고 공식 문서:
  - 메타 Muse 안전 아키텍처: <https://research.meta.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse>
  - 메타 Muse 제품 설계 소개: <https://introducing.muse.ai/>
  - Meta Model API Agent frameworks: <https://dev.meta.ai/docs/agent-frameworks>
  - Meta Model API Tool calling: <https://dev.meta.ai/docs/tool-calling>
- 치비 서소영 삽화 두 장은 「느낌적인 느낌을 숫자로 옮기는 일」의 라인아트를 참조해 `gpt-image-2.6-flare`로 생성했다.

[^api]: 메타가 공개한 Model API 예제는 에이전트 패턴을 이해하는 데 참고가 되지만, 개인 제품 Muse의 내부 프로토콜 문서와는 별개다.
[^scope]: 배포 구조 설명은 메타가 제품을 출시하며 공식 발표한 아키텍처를 따랐다. 내부 문서, 도구 스키마, 실행 메타데이터는 Muse 메인 채팅에서 승인된 질의를 거쳐 Muse가 직접 보고한 내용이다. 원문 작성자는 VM에 직접 로그인하지 않았고, 전체 실행 로그도 확보하지 않았다.
[^nspawn]: 리눅스 systemd에 포함된 경량 컨테이너 실행 도구로, 가상 머신 안에 한 번 더 격리된 실행 공간을 구성할 때 쓴다.
