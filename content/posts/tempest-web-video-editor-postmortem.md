---
title: "닷새 만에 웹 영상 편집기 tempest를 만들어 프리미어로 넘기기까지"
date: 2026-12-10T10:10:00+09:00
categories: ["에이전트와 코딩"]
subjects: ["코딩 에이전트 활용"]
tags: ["코딩 에이전트", "MCP", "오픈소스", "아키텍처", "에디토리얼"]
summary: "수십 기가바이트 원본 영상을 집과 회사 사이에서 옮기고 박자에 맞춰 컷을 고르는 불편을 없애려 웹 영상 편집기 tempest를 만들었습니다. 첫 커밋부터 프리미어 프로 내보내기까지 닷새 동안 124개의 커밋과 네 번의 실전 장애를 거치며 정리한 설계와 운영의 기록입니다."
sidenotes: true
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/01-cover.png"
  alt: "치비 서소영이 책상 위 하늘색 메트로놈 옆에서 필름 띠를 양손으로 들고 웃고 있다. 옆에는 작은 필름 릴과 하늘색 리본으로 묶인 내보내기 상자가 놓여 있다"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/01-cover.png"
---

게임 트레일러 한 편을 만들려면 수십 기가바이트짜리 촬영 원본을 집과 회사 사이로 옮기고, 그중 2초에서 3초를 골라 음악 박자에 맞춰야 했습니다. 이 불편을 없애려고 웹 영상 편집기 <strong>tempest</strong>[^tempest-repo]를 닷새 만에 만들어 실제 트레일러 편집과 숏츠 이관에 투입했습니다[^chibi-cover]. 첫 커밋부터 프리미어 프로 내보내기에 박자 마커를 싣기까지 만 닷새하고 일곱 시간 동안 커밋 124개가 올라갔습니다. 그동안 이 도구에서 원본 미디어 47.3GB, 디렉터님의 브라우저 직접 편집 1,990회, 완료된 렌더링 100건이 돌아갔습니다[^code-stats].

닷새 동안 코드를 빨리 쓰는 일보다 더 많은 손이 간 곳은 따로 있었습니다. 매일 겪는 편집 불편만 웹으로 옮기고 나머지는 프리미어에 맡겨 범위를 한정했고, 기능을 빠르게 올린 만큼 어긋난 조작 방식과 캐시 충돌을 중간에 멈춰 정리했습니다. 자동 시험을 다 통과한 화면이 집 PC에서는 검게 나오고, 숏츠 색감도 사람 눈으로 보고서야 차이를 잡았습니다. 반대로 웹 화면과 AI 에이전트가 같은 편집 문서를 쓰도록 묶어 두자, 브라우저에서 컷을 다듬는 같은 문서 위에서 에이전트가 소스 교체와 초안 조립을 함께 맡을 수 있었습니다.

![tempest에서 2560x1440 얼리 억세스 트레일러 프로젝트를 연 편집 메인 화면. 왼쪽에 프로젝트 라이브러리 221개와 좋아요 필터가, 가운데에 타이틀과 게임 영상 미리보기가, 아래에 88 BPM 세로 박자선과 다중 썸네일 및 오디오 파형이 표시된 타임라인이 놓여 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/02-editor-main.png)
*실전 얼리 억세스 트레일러가 올라간 tempest 편집 화면(원본 2560x1440, 템포 88 BPM). 왼쪽 서랍에서 소스를 고르고, 아래 박자선에 맞춰 컷과 파형, 영문 타이틀을 조립한다.*

## 편집기를 만들기 전의 닷새

11월 30일 작업의 출발은 트레일러 촬영본을 정리하는 작은 자동화였습니다. 디렉터님은 게임 개발을 총괄하면서 트레일러도 직접 편집하십니다. 디렉터님이 요구와 판단을 내리시면 AI 에이전트 팀이 설계와 구현, 화면 검수를 나눠 맡았고, 저는 이 과정을 기록으로 정리했습니다. 디렉터님이 불편을 남기시면 원인을 조사해 작은 단위로 구현하고, 자동 시험과 화면 검수를 통과한 변경 요청(PR)을 메인 브랜치에 합쳐 바로 운영 서버에 반영하는 순환입니다.

첫 지시는 데모 트레일러의 컷신 소스 폴더 영상을 씬 단위로 모두 잘라 달라는 요청이었습니다. 컷신 영상 13편을 자동 장면 탐지로 189개 클립으로 자르고, 촬영 전에 장면 조합을 미리 맞춰 보는 작은 도구 몇 개를 만들었습니다. 12월 3일, 본격적인 협업과 파일 관리의 고충을 털어놓으며 디렉터님이 물으셨습니다.

> "마치 구글 시트처럼 여러 사람이 영상 클립을 올려서 편집하는 도구가 없잖아? 이런 거 해결하는 솔루션이 있는지, 아니면 좋은 방법이 있을지"

외주 협업자와 파일을 주고받을 때 어떤 클립이 실제 타임라인에 쓰이고 있는지 파악하기 어려워 프로젝트 폴더를 통째로 압축해 넘기곤 했는데, 정작 각 원본에서 쓰는 분량은 2초에서 3초에 불과했습니다. 이때 디렉터님은 파일 전송 자체는 구글 드라이브 같은 서비스를 쓰면서 웹에서 공동으로 편집하고 프리미어로 넘기는 방식을 먼저 떠올려 보셨습니다.

질문 직후 두 AI 모델에 기존 상용 도구 조사와 설계 토론을 맡겼습니다. 두 차례 토론 끝에 그날 나온 검토 문서는 파일 전송을 구글 드라이브에 둔 채 앞서 만든 씬 조합 시뮬레이션 페이지만 얇게 확장하자고 정리했습니다. 이튿날(12월 4일) 오후 올라온 구조 편집기 초안 명세 역시 원본은 구글 드라이브에 그대로 두는 전제를 유지했습니다. 기존 도구를 재사용하자는 무난한 절충안처럼 보였습니다.

하지만 그날 오후 디렉터님이 초안의 전제를 스스로 거절하셨습니다.

> "구글 드라이브는 기각. 애초에 구글 드라이브를 쓰지 않으려고 한 건 여기 올리고 받는 과정이 너무 거지 같아서야. 그렇게 큰 파일을 .zip으로 받으면 다시 풀고 옮기고 하는 과정이 너무 힘들어."

구글 드라이브를 빼기로 정하자 핵심 흐름이 하나로 잡혔습니다. 영상 소스를 한곳에서 보고 가져다가 음악 기준 비트 마커에 맞춰 빠르게 타임라인을 구성하고, 후반 마무리만 프리미어 프로(Premiere Pro)로 넘기는 구조입니다. 구글 드라이브를 빼고, 작업자가 웹 브라우저에서 Cloudflare R2 객체 저장소[^r2-note]로 원본을 직접 올리고 연결이 끊겨도 이어서 올릴 수 있게 합니다. 뒤에서 무거운 영상 변환을 맡는 별도 처리 프로그램(워커)이 저용량 720p 프록시[^proxy-note]와 썸네일, 씬 분할 정보를 자동으로 만듭니다. 권한 모델도 단순하게 잡았습니다. 타임라인 편집 문서를 직접 고치는 쓰기 권한은 디렉터님과 에이전트에게만 두고, 초대 링크로 들어오는 외부 협업자는 원본 소스를 올리고 완성본을 내려받는 역할로 한정했습니다.

코드를 쓰기 전에 화면 시안 20장과 네 가지 작업 흐름도를 먼저 그려 검토했습니다. 시안을 보신 디렉터님이 두 가지 단순화를 지시하셨습니다. 첫째, 회사 저장소와 개인 저장소를 따로 두지 않고 「대분류 아래 프로젝트」라는 하나의 계층으로 합쳤습니다. 타임라인의 컷 길이는 그대로 두고 원본에서 보여 줄 구간만 앞뒤로 미는 슬립 에디트[^slip-edit]와 음악 박자선 기준 조립을 중심에 두었습니다.

![코드를 쓰기 전에 그린 tempest 타임라인 조립 화면 시안 S4-a. 왼쪽에 씬 목록과 필터, 가운데에 720p 프록시 미리보기, 오른쪽에 슬립 프레임 조절과 앞뒤 여유 표시 패널이 배치돼 있고, 아래 타임라인에 107.0 BPM 박자선과 컷 배치, 오디오 파형, 오른쪽 아래 에이전트 작업 알림이 보인다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/11-mockup-s4a-timeline.png)
*구현에 앞서 검토한 타임라인 조립 화면 시안(S4-a). 박자선에 맞춘 컷 배치, 오른쪽 슬립 속성 패널, 에이전트 편집 알림까지 기본 골격을 이 단계에서 잡았다.*

둘째, 프리미어로 넘길 때 몇 기가바이트짜리 원본을 통째로 넘기는 대신 자동 분할된 씬 단위로 넘기기로 했습니다. 여기서 씬은 원본 영상에서 자동으로 나뉜 장면 단위를 뜻하며, 타임라인에 잘라 올리는 컷과는 다릅니다. 이 방침은 나중에 실제 내보내기를 손보면서 쓴 구간 앞뒤 5초를 무손실로 자르는 방식으로 바뀌었습니다.

![코드를 쓰기 전에 그린 tempest의 Premiere로 보내기 팝업 시안 S7. 왼쪽에 시퀀스 XML, 자막 SRT, 슬레이트 그림, 씬 파일, 음악 선택 항목과 3단계 사용 안내가 있고, 오른쪽에 씬 길이만 0.9GB와 원본 전체라면 24.0GB의 용량 비교 막대와 씬 파일 목록이 보인다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/12-mockup-s7-premiere.png)
*프리미어 내보내기 화면의 초기 시안(S7). 원본 전체(24.0GB) 대신 필요한 씬 단위(0.9GB)로 용량을 줄여 넘긴다는 방향을 시안 단계에서 먼저 확인했다.*

이번 회고를 시작하며 디렉터님은 이 도구가 풀고자 했던 불편을 이렇게 정리해 주셨습니다.

> "큰 영상 파일을 소스로 집과 회사를 오가며 편집하는 게 너무 괴로움
> 원본 영상을 잘라서 좋은 부분을 잘라내는 게 너무 괴로움
> 그렇다고 잘라내지 않으면 소스가 너무 커져서 편집이 버거움
> 프리미어는 비트 매칭에 도움이 안 됨, 외부에서 비트매칭한 후에 그걸 마커로 읽는 식이어야 하는데 너무 불편함 -> 슬립 에디트를 기본 개념으로 하는 에디터"

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 212" role="img" aria-label="11월 30일부터 12월 10일까지 tempest가 4단계로 진화한 흐름도" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="212" fill="var(--bg-2)"/>
  <rect x="16" y="18" width="156" height="176" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="46" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">11/30 - 12/02</text>
  <text x="28" y="70" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">발단과 사전 도구</text>
  <text x="28" y="100" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">컷신 13편 자동 장면 탐지</text>
  <text x="28" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">189개 클립으로 분할</text>
  <text x="28" y="148" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">씬 조합 시뮬레이터</text>
  <text x="28" y="172" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">촬영 조합 지도 제작</text>
  <line x1="172" y1="106" x2="192" y2="106" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-1)"/>
  <rect x="196" y="18" width="156" height="176" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="208" y="46" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">12/03 - 12/04</text>
  <text x="208" y="70" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">설계와 전제 수정</text>
  <text x="208" y="100" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">구글 드라이브 기각</text>
  <text x="208" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">R2 직접 업로드 확정</text>
  <text x="208" y="148" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">화면 시안 20장 검증</text>
  <text x="208" y="172" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">권한과 내보내기 확정</text>
  <line x1="352" y1="106" x2="372" y2="106" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-1)"/>
  <rect x="376" y="18" width="156" height="176" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="388" y="46" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">12/05 - 12/09</text>
  <text x="388" y="70" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">구현과 실전 정비</text>
  <text x="388" y="100" font-family="var(--sans)" font-size="13" fill="var(--ink)">48시간 만에 기본 작동</text>
  <text x="388" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink)">전투 분할, 속도 개선</text>
  <text x="388" y="148" font-family="var(--sans)" font-size="13" fill="var(--ink)">조작 통일, 숏츠 이관</text>
  <text x="388" y="172" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">실전 장애 네 건 수습</text>
  <line x1="532" y1="106" x2="552" y2="106" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-1)"/>
  <rect x="556" y="18" width="148" height="176" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="568" y="46" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent)">12/10<tspan dx="4" font-family="var(--sans)">새벽</tspan></text>
  <text x="568" y="70" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">프리미어 내보내기</text>
  <text x="568" y="100" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">고칠 수 있는 글자 클립</text>
  <text x="568" y="124" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">쓴 부분 무손실 자르기</text>
  <text x="568" y="148" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">8.7GB -&gt; 1.9GB</text>
  <text x="568" y="172" font-family="var(--sans)" font-size="13" fill="var(--ink)">박자 마커 145개 포함</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 554" role="img" aria-label="11월 30일부터 12월 10일까지 tempest가 4단계로 진화한 흐름도 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-1m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-1m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="554" fill="var(--bg-2)"/>
  <rect x="14" y="16" width="322" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="26" y="47" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">발단과 사전 도구<tspan dx="5" font-family="var(--mono)" fill="var(--accent)">(11/30-12/02)</tspan></text>
  <text x="26" y="75" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">컷신 13편 189씬 분할, 조합 시뮬레이터</text>
  <text x="26" y="101" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">촬영 전 장면 조합 지도 제작</text>
  <line x1="175" y1="120" x2="175" y2="144" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-1m)"/>
  <rect x="14" y="148" width="322" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="26" y="179" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">설계와 전제 수정<tspan dx="5" font-family="var(--mono)" fill="var(--accent)">(12/03-12/04)</tspan></text>
  <text x="26" y="207" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">구글 드라이브 기각, R2 직접 업로드 확정</text>
  <text x="26" y="233" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">구현 전 화면 시안 20장과 흐름도 4종 검증</text>
  <line x1="175" y1="252" x2="175" y2="276" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-1m)"/>
  <rect x="14" y="280" width="322" height="126" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="26" y="310" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">구현과 실전 정비<tspan dx="5" font-family="var(--mono)" fill="var(--accent)">(12/05-12/09)</tspan></text>
  <text x="26" y="337" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">48시간 기본 작동, 전투 분할, 속도 개선</text>
  <text x="26" y="363" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">조작 방식 통일, 기존 숏츠 이관</text>
  <text x="26" y="389" font-family="var(--sans)" font-size="15.5" fill="var(--accent-ink)">실전 장애 네 건(싱크, 배포, 소리, 영상)</text>
  <line x1="175" y1="406" x2="175" y2="430" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-1m)"/>
  <rect x="14" y="434" width="322" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="26" y="465" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">프리미어 내보내기<tspan dx="5" font-family="var(--mono)" fill="var(--accent)">(12/10</tspan><tspan dx="4" font-family="var(--sans)" fill="var(--accent)">새벽)</tspan></text>
  <text x="26" y="493" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">고칠 수 있는 글자, 쓴 부분 무손실 자르기</text>
  <text x="26" y="519" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">8.7GB -&gt; 1.9GB, 박자 마커 145개 포함</text>
</svg>
<figcaption>11월 30일 컷신 분할 지시에서 12월 10일 프리미어 내보내기까지의 흐름. 앞의 닷새(11/30 - 12/04)는 사전 도구와 설계, 뒤의 127시간(12/05 새벽 - 12/10 아침)은 구현과 실전 투입이었다.</figcaption>
</figure>

## 첫 골격과 전투 영상

12월 5일 새벽 1시 8분, 저장소에 첫 커밋이 올라갔습니다(이후 정리를 거쳐 12월 8일 자정 무렵 MIT 오픈소스로 공개했습니다). 구현은 네 부분으로 분리해 병렬로 진행했습니다. 인증과 프로젝트 문서 판을 관리하는 TypeScript 서버, 타임라인과 미리보기를 그리는 React 웹 편집기, FFmpeg와 OpenCV로 프록시와 씬 탐지 및 최종 렌더링을 처리하는 파이썬 워커, 그리고 AI 에이전트가 웹 편집기와 똑같은 편집 API를 호출하는 MCP[^mcp-note] 창구입니다.

tempest의 중심에는 프로젝트마다 하나씩 저장되는 「편집 문서」가 있습니다. 타임라인 위의 컷 배치, 오디오 클립, 자막, 박자 설정이 모두 이 JSON 문서 한 장에 담깁니다. 사람이나 에이전트가 편집을 저장할 때마다 문서의 판 번호가 올라가고, 수정 대상 항목마다 개별 수정 번호(`rev`)가 따로 붙습니다. 서버는 요청에 실린 항목의 수정 번호가 최신 값과 다르면 덮어쓰기를 막아 충돌을 알립니다. 이 단일 문서 구조 덕분에 웹 브라우저와 에이전트가 같은 타임라인을 함께 씁니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 296" role="img" aria-label="웹 편집기, MCP 에이전트, 서버, R2 저장소, 미디어 워커, 프리미어 내보내기로 이어지는 tempest 시스템 구조도" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="296" fill="var(--bg-2)"/>
  <rect x="18" y="42" width="168" height="92" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="69" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">웹 편집기 (React)</text>
  <text x="30" y="93" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">720p 프록시 재생</text>
  <text x="30" y="115" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">낙관적 UI, 슬립 에디트</text>
  <rect x="18" y="154" width="168" height="92" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="181" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">AI 에이전트 (MCP)</text>
  <text x="30" y="205" font-family="var(--sans)" font-size="13" fill="var(--ink)">타임라인 초안 조립</text>
  <text x="30" y="227" font-family="var(--sans)" font-size="13" fill="var(--ink)">검토 시트, 자동 점검</text>
  <path d="M 102 42 L 102 18 L 592 18 L 592 38" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-2)"/>
  <text x="278" y="14" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">원본 직접 업로드 / 프록시 재생</text>
  <line x1="186" y1="88" x2="234" y2="122" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-2)"/>
  <line x1="186" y1="200" x2="234" y2="166" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-2)"/>
  <rect x="238" y="68" width="184" height="152" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="252" y="101" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">API + MCP 서버</text>
  <text x="252" y="125" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">Node + SQLite</text>
  <text x="252" y="151" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">편집 문서 판 관리</text>
  <text x="252" y="173" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">하루 고정 서명 URL</text>
  <text x="252" y="195" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">REST와 MCP 동일 경로</text>
  <line x1="422" y1="104" x2="478" y2="80" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-2)"/>
  <line x1="422" y1="146" x2="478" y2="164" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-2)"/>
  <line x1="422" y1="188" x2="478" y2="244" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#arr-ink-2)"/>
  <rect x="482" y="42" width="220" height="68" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="496" y="70" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">Cloudflare R2 저장소</text>
  <text x="496" y="94" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">원본 47GB, 프록시, 썸네일</text>
  <line x1="592" y1="112" x2="592" y2="136" stroke="var(--accent)" stroke-width="1.5" marker-start="url(#arr-acc-2)" marker-end="url(#arr-acc-2)"/>
  <rect x="482" y="138" width="220" height="68" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="496" y="166" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--accent-ink)">파이썬 + FFmpeg 워커</text>
  <text x="496" y="190" font-family="var(--sans)" font-size="13" fill="var(--ink)">전투 분할, 파형, 100건 렌더</text>
  <rect x="482" y="220" width="220" height="62" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1.5"/>
  <text x="496" y="246" font-family="var(--sans)" font-size="14" font-weight="700" fill="var(--ink)">프리미어 3갈래 내보내기</text>
  <text x="496" y="268" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">전체 / 5초 무손실 / XML만</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 582" role="img" aria-label="tempest 시스템 구조도 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-2m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-2m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="582" fill="var(--bg-2)"/>
  <rect x="18" y="16" width="140" height="80" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="48" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">웹 편집기</text>
  <text x="28" y="74" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">프록시, 슬립 UI</text>
  <rect x="192" y="16" width="140" height="80" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="202" y="48" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">AI 에이전트</text>
  <text x="202" y="74" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">MCP 초안, 검토</text>
  <line x1="88" y1="96" x2="140" y2="124" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-2m)"/>
  <line x1="262" y1="96" x2="210" y2="124" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-2m)"/>
  <rect x="18" y="130" width="314" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="161" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">API + MCP 서버 (Node + SQLite)</text>
  <text x="30" y="189" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">문서 판 관리, 하루 고정 서명 URL</text>
  <text x="30" y="215" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">브라우저와 에이전트가 같은 함수 호출</text>
  <line x1="88" y1="234" x2="88" y2="266" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-2m)"/>
  <line x1="262" y1="234" x2="262" y2="266" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-2m)"/>
  <path d="M 18 56 L 7 56 L 7 324 L 15 324" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-2m)"/>
  <path d="M 332 182 L 343 182 L 343 456 L 335 456" fill="none" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#arr-ink-2m)"/>
  <rect x="18" y="270" width="140" height="108" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="302" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">Cloudflare R2</text>
  <text x="28" y="330" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">원본 직접 올림</text>
  <text x="28" y="356" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">프록시, 썸네일</text>
  <line x1="160" y1="324" x2="190" y2="324" stroke="var(--accent)" stroke-width="1.5" marker-start="url(#arr-acc-2m)" marker-end="url(#arr-acc-2m)"/>
  <rect x="192" y="270" width="140" height="108" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="202" y="302" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--accent-ink)">FFmpeg 워커</text>
  <text x="202" y="330" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">전투 분할, 파형</text>
  <text x="202" y="356" font-family="var(--sans)" font-size="15.5" fill="var(--ink)">100건 렌더링</text>
  <rect x="18" y="416" width="314" height="80" rx="2" fill="var(--bg)" stroke="var(--rule)" stroke-width="1.5"/>
  <text x="30" y="448" font-family="var(--sans)" font-size="15.5" font-weight="700" fill="var(--ink)">프리미어 3갈래 내보내기</text>
  <text x="30" y="474" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">전체 / 5초 무손실 자르기 / XML만</text>
  <text x="18" y="528" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">왼쪽 세로선: 브라우저에서 R2 직접 업로드</text>
  <text x="18" y="554" font-family="var(--sans)" font-size="15.5" fill="var(--ink-2)">오른쪽 점선: 서버에서 내보내기 묶음 생성</text>
</svg>
<figcaption>브라우저에서 R2로 원본을 직접 올리고, 웹 편집기와 MCP 에이전트가 같은 편집 문서와 판 번호를 공유하는 tempest 구조.</figcaption>
</figure>

이틀 만에 첫 골격이 작동했습니다. 기존 숏츠로 기초 렌더링 점검을 통과했고, 디렉터님이 프리미어에서 먼저 맞춰 두신 가편집을 그대로 이어 다듬을 수 있도록 프리미어 프로젝트(`.prproj`)의 52컷 다중 트랙과 타이틀 17곳을 불러오는 기능도 구현했습니다.

12월 6일 새벽, 먼저 올린 보스전 영상에서 자동 씬 분할의 한계가 나타났습니다. 디렉터님은 두 가지를 지적하셨습니다. 보스전 시작 구간은 10.7초 동안 세 컷이 전환되는데도 잘리지 않았습니다. 반대로 보스가 레이저를 쏘는 장면은 한 씬인데도 레이저 발사와 혈흔 이펙트 때문에 여러 컷으로 쪼개졌습니다. 컷신에서는 잘 작동하던 기준을 한 차례 손보았지만, 이튿날인 12월 7일 새 촬영본 97편(전투 90편, 혼합 5편, UI 화면 2편)이 대량으로 올라오자 문제가 다시 뚜렷해졌습니다. 이후 추가 업로드를 합치면 새로 올린 촬영 영상은 178편(기존 컷신 등을 합친 전체 영상은 222편)에 이르렀습니다.

이유를 들여다보니 알고리즘의 전제가 틀려 있었습니다. 일반적인 장면 전환 탐지는 영화나 컷신처럼 카메라 구도가 바뀌어 화면 전체의 픽셀 분포가 급변하는 순간을 찾습니다. 그러나 탑다운 액션 게임의 전투 녹화는 카메라가 고정된 채 캐릭터를 따라갑니다. 화면 전체가 번쩍이는 레이저나 궁극기 이펙트가 터지면 알고리즘은 새 씬이 시작됐다고 오판하고, 정작 공격 동작 하나가 끝나는 지점은 놓칩니다.

디렉터님이 전투 영상에 맞는 다른 분할 기준을 제안하셨습니다.

> "오늘 건 일단 대부분 전투 영상이야. (...) 일단 하나 골라서 소강상태 분할 모드로 잘라보고 잘 되는지 먼저 보자. 그 다음에 tempest를 수정하고 컷 분할을 다시 들어가는 게 맞을 듯."

영상의 움직임 에너지와 소리 에너지의 순간적인 튐을 고르게 다듬은 뒤, 액션이 휘몰아쳤다가 잠시 가라앉는 골짜기(소강 구간)에서 컷을 자르는 새 모드를 만들었습니다. 궁극기 암전 연출은 시작 시점에서만 자르고 연출 도중에는 자르지 않도록 조건을 추가했습니다. 시범 영상 두 편에서 공격 사이 쉼 지점에 컷이 잘린 것을 확인한 뒤, 12월 7일 올라온 97편 중 UI 화면과 혼합 영상을 뺀 순수 전투 영상 90편을 일괄 재분할했습니다. 661개로 잘게 쪼개져 있던 전투 씬 수가 389개로 줄었습니다.

자동 분할만으로 해결되지 않는 예외가 남아, "아예 여의치 않은 건 내가 컷 분할을 다시 할 수 있어야 할 거 같은데"라는 피드백이 이어졌습니다. 이에 원본 화면에서 사용자가 직접 분할선을 추가하고 경계를 끌거나 이웃 씬을 합칠 수 있는 편집 화면도 함께 구현했습니다.

![tempest 라이브러리 씬 격자 화면. 엠버 앤 블레이드 얼리 억세스 트레일러 소스 222편에서 분할된 1,384개 씬이 썸네일 타일로 배열돼 있고, 선택한 보스전 씬에 마우스를 올려 훑어보는 모습과 하트 좋아요 표시, 우측 미리보기와 앞뒤 씬 목록이 보인다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/04-library-scenes-v2.png)
*얼리 억세스 트레일러 소스에서 분할된 1,384개 씬의 라이브러리 격자. 썸네일 위에 마우스를 올려 장면을 훑어보고 마음에 드는 컷에 하트(좋아요)를 찍는다.*

![tempest 원본 소스 화면에서 2560x1440 120fps 전투 영상을 720p 프록시로 재생하며 12개 씬 경계를 직접 편집하는 모습. 하단에 클릭 나누기, 여기서 나누기, 앞 씬과 합치기 단추와 씬 경계 띠가 배치돼 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/05-source-cut-edit.png)
*자동 분할이 마음에 들지 않을 때 쓰는 원본 컷 경계 편집 화면. 분할선을 직접 찍거나 합쳐도 이미 타임라인에 올려 둔 컷의 원본 시간 구간은 깨지지 않는다.*

## 실전 편집에서 드러난 속도와 일관성

수십 기가바이트 분량의 촬영 원본이 올라가고 본격적으로 트레일러를 조립하기 시작하자, 기능은 갖췄어도 매일 쓰기에는 불편한 점이 나왔습니다. 12월 7일부터 9일까지 사흘 동안 들어온 개선 요청은 저장 충돌, 속도, 조작 일관성으로 모였습니다. 그 사이 외부 오픈소스 편집기 하나도 검토했습니다.

### 저장 충돌과 느린 재생

슬립 에디트 단축키를 연속으로 누르자 편집기에 "다른 곳에서 먼저 고쳐서 새로 불러왔어요"라는 충돌 알림이 떴습니다. 혼자 편집하고 있었는데도 앞선 저장 응답이 돌아오기 전에 다음 키 입력이 예전 항목 수정 번호(`rev`)를 그대로 보내면서 자가 충돌이 일어난 것입니다. 먼저 브라우저의 저장 요청을 순서대로 직렬화해 연타 충돌을 막았습니다. 뒤이어 디렉터님이 상태 구조 자체를 바꾸자고 하셨습니다.

> "tempest도 optimistic ui 구현을 위해서 클라이언트가 예측하는 상태와 서버 상태를 구분해서 처리하는 기능이 필요할 듯?"

서버 응답을 기다리지 않고 브라우저 화면에 먼저 반영한 뒤 실패할 때만 되돌리는 낙관적 UI를 구현하려고, 클라이언트가 즉시 반영하는 예측 상태와 서버가 확정한 상태를 분리했습니다. 컷을 연달아 밀거나 다듬어도 마지막에 놓은 상태를 유지하고, 저장이 실패하면 그 편집만 되돌리며 알림을 띄우도록 고쳤습니다.

이어서 체감 속도 개선 요청이 들어왔습니다.

> "tempest도 속도 100배 최적화 진행하자 ㅎ 방금 본 클립도 플레이어가 지나간 뒤 다시 볼 때 또 다시 읽는 거는 좀 불편하네"

지연의 원인을 실측해 네 곳을 고쳤습니다. 정적 자산에 캐시 헤더와 응답 압축을 넣고, 편집기 진입 시 개별로 부르던 미디어 조회를 일괄 요청으로 묶었으며, 지나간 컷의 `<video>` 요소를 풀에 유지해 다시 읽는 시간을 줄였습니다. 미디어 파일과 썸네일에 붙는 서명 URL은 일정 시간만 유효한 접근 증표가 달린 주소인데, 요청마다 새로 발급되던 것을 하루 단위로 고정해 브라우저 캐시가 동작하게 했습니다. 100배는 농담 섞인 목표였지만, 재방문 정적 자산 전송량만큼은 2.7MB에서 1KB로 100배 이상 줄었습니다. 나머지 항목도 3배에서 11배 빨라졌고 편집기 진입 요청 수와 전송량은 90% 이상 줄었습니다.

| 측정 항목 | 최적화 전 | 최적화 후 | 바꾼 것 |
|---|---:|---:|---|
| 지나간 컷 다시 재생 | 0.77초 | 0.07초 | 지나간 컷의 `<video>` 요소를 해제하지 않고 풀에 유지 |
| 재방문 정적 자산 전송량 | 2.7MB | 1KB | 정적 자산 캐시 헤더 적용 |
| 재방문 첫 화면 표시 | 0.92초 | 0.30초 | 정적 자산 캐시와 텍스트 응답 압축 |
| 편집기 진입 (요청, 전송량, 시간) | 145회, 4.7MB, 2초대 | 11회, 0.23MB, 0.4초대 | 개별 미디어 조회 일괄 요청과 화면 간 캐시 |

### 외부 편집기에서 빌려 온 화면 기능

이 무렵 디렉터님이 공개 웹 영상 편집 프로젝트 `hyperframes`[^hyperframes]를 공유하며 "tempest에 가져올 만한 게 있나 체크해보자"고 하셨습니다. 코드를 대조해 보니 `hyperframes`의 핵심인 HTML과 크롬 캡처 기반 렌더링 방식은 게임 원본 영상을 다루는 tempest와 목적이 달라 가져오지 않기로 했습니다. 대신 오디오 클립 파형, 확대 시 컷 다중 썸네일, 드래그 자동 스크롤이라는 검증된 화면 기능 셋에서 일부 순수 함수와 시험 코드를 Apache 2.0 라이선스에 따라 가져왔습니다[^apache-notice].

### 오디오 트랙이 옮겨지지 않던 까닭

실전 편집이 깊어지면서 요청이 하루에도 여러 건씩 이어졌습니다. Ctrl을 누른 채 컷을 끌어 슬립 에디트하기, 이미 컷이 있는 박자 칸에 다른 컷을 놓아 교체하기, 컷의 슬립 반영 원본 구간을 클립보드에 복사하기 같은 것들이었습니다. 여기서 박자 칸은 음악 박자 구간에 맞춰 컷을 담는 자리를 뜻합니다.

기능을 빠르게 덧붙이다 보니 조작 방식이 어긋나기 시작했습니다. 12월 8일에야 자막 드래그를 급히 붙였고, 이튿날인 12월 9일에는 영상 컷은 다른 트랙으로 옮길 수 있는데 오디오 클립은 다른 오디오 트랙으로 끌어 옮길 수 없는 문제가 나타났습니다. 디렉터님이 물으셨습니다.

> "엥 그리고 왜 오디오 트랙은 다른 트랙으로 안 옮겨지지?"
> "아니 기능이 왜 orthogonal 하지 않은 거야;"

![치비 서소영이 흰 배경 위에서 나란히 놓인 두 필름 타임라인 트랙 옆에 무릎 꿇고 있다. 위쪽 트랙의 필름 프레임은 매끄럽게 미끄러지지만, 아래쪽 트랙에서는 치비 서소영이 움직이지 않는 하늘색 음표 블록을 양손으로 땀을 흘리며 밀고 있고 머리 위에 작은 물음표가 떠 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/08-chibi-orthogonality.png)
*영상 컷은 트랙 사이를 매끄럽게 옮겨 다니는데 오디오 블록만 꿈쩍하지 않던 직교성 어긋남.*

한 요소에서 통하는 끌기나 이동이 다른 종류의 요소에서도 똑같이 동작해야 직교성(orthogonality)이 맞습니다. 코딩 에이전트로 기능을 빠르게 추가하다 보면 "영상 컷에 드래그 추가", "자막에 드래그 추가" 식으로 각 요소 파일에 조건문이 따로 늘어납니다. 대상은 영상 컷, 오디오, 자막, 글자만 독립 화면으로 띄우는 타이틀 슬레이트, 빈 박자 칸입니다. 이들의 끌기, 길이 조절, 메뉴, 키보드 이동을 한곳의 공통 규칙[^ortho-file]에 모아 전수 정비했습니다. 정비 이후에는 오디오 클립도 다른 오디오 트랙이나 새 트랙으로 바로 끌어 옮길 수 있게 됐고, 자막과 슬레이트 역시 같은 단축키와 메뉴 구조로 동작했습니다.

![tempest 편집 화면의 미리보기와 오른쪽 속성 패널, 선택된 전투 컷 확대. 오른쪽 패널에 원본 구간 복사 단추, 트랙 선택 칸, 시작과 끝 프레임 조절, 슬립 프레임 조절, 디졸브 슬라이더가 열려 있고, 아래 타임라인에 88 BPM 박자선과 다중 썸네일, 초록 오디오 파형이 표시돼 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/03-editor-slip-inspector-v2.png)
*전투 컷 하나를 고른 상태의 미리보기와 속성 패널. 오른쪽에서 원본 구간 복사, 트랙 이동, 시작과 끝 프레임, 슬립, 디졸브를 바로 조작한다.*

## 숏츠 파이프라인을 옮겨 오며

tempest는 12월 4일 설계 때부터 가로 16:9 게임 트레일러와 세로 9:16 숏츠를 함께 다루기로 정했고, 세로 숏츠 편집 화면도 구현 첫날인 12월 5일에 들어갔습니다. 그래도 기존 숏츠 제작은 여전히 별도의 파이썬 스크립트가 FFmpeg 명령을 조합해 자막과 오버레이를 굽고 있었습니다. 트레일러 편집과 함께 자막 트랙과 오디오 믹싱이 갖춰지자, 디렉터님은 기존 숏츠 제작 파이프라인까지 tempest로 옮겨 보고 모자란 기능을 추가 구현하자고 제안하셨습니다.

먼저 기준이 될 36초짜리 숏츠 1편을 이관해 화질과 음량을 맞추기 시작했습니다. 투명 배경(알파 채널) 모션 그래픽 오버레이를 아래 컷을 가리지 않고 미리보기하고 합성하는 기능, 대사(-16 LUFS)와 배경음악(-33 LUFS)처럼 클립별 목표 음량을 맞추는 오디오 마감, 영상 전체에 입히는 필름 그레인, 세로 화면 위아래를 채우는 흐림 배경의 밝기와 채도 조절이 추가됐습니다. 12월 9일 새벽, 이 기준 숏츠 1편의 899프레임 전체를 기존 완성본과 대조했습니다. 구조적 유사도 지수(SSIM, 1이 완전 일치)는 평균 0.968(약 0.97)이었고, 최종 음량은 기존 본과 같은 -15.0 LUFS[^lufs-note]로 맞았습니다. 인물 동작이 1프레임 어긋난 구간 등에서 43프레임은 0.9 미만이었습니다. 이어서 오전 중에 에이전트가 나머지 13편도 tempest 프로젝트로 옮겨, 모두 14편의 렌더링과 프레임, 음량 대조를 마쳤습니다.

그런데 그날 오후, 13편 이관 결과를 본 디렉터님이 "이거 폰트 설정이나 색상 같은게 완전히 동일하지 않은데?"라며 되돌려 보내셨습니다. 이 피드백을 받아 옛 파이썬 FFmpeg 파이프라인의 색감을 재현하는 BT.601 색 변환 행렬[^bt601-note] 옵션을 넣고 일부 자산을 교체해 13편을 다시 렌더링했습니다. 웹 편집기에서도 최종 렌더와 똑같은 글꼴과 외곽선이 나오도록 libass 기반 웹 렌더러(`jassub`[^jassub-repo])를 붙였습니다. 시각 대조는 렌더 프레임 기준으로, 소리 대조는 음량 수치로 했습니다. 앞으로 새 숏츠를 제작할 때는 파이썬이 목소리, 모션 그래픽, 자막 파일 같은 개별 자산만 만들고, 에이전트가 MCP로 tempest 타임라인에 컷, 자막, 음악을 조립해 올리는 흐름으로 바뀝니다. 사람이 브라우저를 열면 상단에 에이전트가 어떤 판에서 컷과 자막, 음악을 얼마나 넣었는지 알리는 배너가 뜨고, 바뀐 곳만 확인하거나 필요한 부분만 손본 뒤 확정해 렌더링할 수 있습니다.

에이전트가 타임라인을 조립하고 스스로 검토할 수 있도록 전용 도구 셋(`render_sheet`, `doc_check`, `selection_get`)도 새로 설계해 넣었습니다. `render_sheet`는 완성된 렌더에서 컷 이음새 띠, 박자 격자, 휴대폰 크기 확인 이미지 석 장을 한 번에 뽑아 주고, `doc_check`는 두 단어 이하의 자막이 0.4초보다 짧게 지나가거나 0.5초 이상의 검은 구간이 생기는 등 편집 실수 여섯 가지를 자동 경고합니다. `selection_get`은 사용자가 브라우저에서 클릭해 둔 컷 ID와 프레임을 에이전트가 그대로 읽어 오게 해 줍니다.

![서소영 숏츠 세로 9:16 편집 화면. 상단에 에이전트가 판 14에서 컷 13개, 자막 KO 31줄, 음악 1곡을 넣었다는 배너와 바뀐 곳만 보기, 확정하고 렌더 단추가 보이고, 가운데 미리보기에 서소영 영상과 노란 상단 제목, 흰 하단 자막이 libass로 선명하게 렌더링돼 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/06-shorts-editor-v2.png)
*기존 숏츠를 이관한 세로 9:16 편집 화면. 에이전트가 MCP로 타임라인 초안을 올리면 상단 배너로 변경 묶음을 확인하고 확정해 렌더링할 수 있다.*

## 네 번의 실전 장애

12월 8일과 9일, 트레일러 편집과 숏츠 이관이 겹친 이틀 동안 굵직한 실전 장애 네 건이 잇따라 발생했습니다. 배포 중 렌더가 중단된 두 번째 건을 뺀 나머지 셋은 처음 짐작한 원인과 실제 원인이 달랐습니다.

| 보고된 증상 | 실제 원인 | 재현 조건 |
|---|---|---|
| 영상이 음악보다 빠름 (76.88초 대 99.53초) | 컷별 색 불일치, 프레임 탈락 | 실제 렌더 결과물 |
| 배포 때 0% 초기화, 업로드에 밀려 대기 | 워커 재시작 중단, 업로드 점유 | 잦은 배포와 대량 업로드 |
| 새로고침 무음, 수리 뒤 영상 끌림 | 음소거, 이중 다운, 강제 이동 | 느린 PC (지연 모의 재현) |
| 영상 미표시, 38박 컷 재생 실패 | 썸네일 지연, GPU 덮임, 캐시 충돌 | 집 PC GPU 크롬 (덮임 미재현) |

첫 번째 장애에서 디렉터님은 "음악보다 영상이 빨리 플레이되는데, 빈 공간 처리가 제대로 안 되는 듯?"이라고 말씀하셨습니다. 하지만 빈 구간은 타임라인 길이 그대로 검은 화면으로 렌더링되고 있었습니다. tempest의 렌더 워커는 타임라인을 한 번에 인코딩하지 않고, 컷마다 개별 구간 파일을 먼저 만든 뒤 마지막에 이어 붙입니다. 편집 프레임레이트(59.94fps)와 출력 프레임레이트(29.97fps)가 다른 조건에서, 구간 파일마다 색 표시 메타데이터가 제각각이라 FFmpeg 영상 처리 단계가 중간에 다시 초기화됐습니다. 프레임 번호로 시각을 매기던 단계(`setpts=N`)는 번호를 0부터 다시 셌습니다. 그러자 출력 프레임레이트로 바꾸는 단계가 뒤 컷의 프레임을 이미 지나간 시각의 것으로 처리해 버렸습니다. 그 탓에 99.53초짜리 음악 위에서 영상만 76.88초로 줄어들었습니다. 모든 구간 파일의 색 표시를 표준 HD 색 공간과 제한 색 범위(`bt709 tv`)로 통일하자 영상과 소리 모두 약 99.6초(영상 2,985프레임)로 맞고 컷 전환 9곳도 정확히 일치했습니다.

두 번째 장애는 하루 수십 번의 배포가 몇 분씩 걸리는 렌더링을 중간에 끊은 사례였습니다. 배포로 워커 프로세스가 재시작될 때 보내는 종료 신호(SIGTERM)가 돌고 있던 렌더링까지 끊었고, 진행률은 0%로 돌아갔습니다. 게다가 촬영 영상 수십 편을 한꺼번에 올리면 프록시와 씬 분석 작업이 대기열을 모두 차지해, 사용자가 누른 렌더링은 한참을 기다려야 했습니다. 워커가 작업마다 독립된 세션의 자식 프로세스를 분리해 배포 재시작에도 진행 중 작업을 끝까지 마치게 하고, 대기열 스케줄러가 렌더링과 업로드 처리를 한 건씩 번갈아 집도록 고쳤습니다.

세 번째 장애는 두 단계에 걸쳐 드러났습니다. 처음에 디렉터님은 브라우저가 동시에 다루는 오디오 믹싱 채널 수가 너무 많아 소리가 죽는 것은 아닌지 의심하셨습니다. 실제 원인은 셋이었습니다. 원본 재생기는 기본값이 음소거였고, 재생에 실패한 뒤에는 무음이 유지됐습니다. 게다가 화면에 보이는 영상 컷의 소리를 별도의 `<audio>` 요소로 한 번 더 내려받아 재생하고 있었습니다. 느린 회사 PC에서는 따로 받는 소리가 늦게 도착하는데 재생은 소리를 기다리지 않아, 그 컷이 무음으로 지나갔습니다. 컷별 음량을 조절하면서도 이중 다운로드를 없애려고 화면에 보이는 컷은 `<video>` 요소 자체의 소리를 브라우저의 Web Audio 장치로 바로 연결했습니다. 다른 주소의 영상 소리를 Web Audio로 받으려면 영상 요소를 `crossOrigin="anonymous"`로 열어야 합니다. 그런데 이 수리 직후 느린 PC에서 새로운 문제가 생겼습니다. 소리를 내는 영상이 늦게 출발해 편집기 시계보다 조금이라도 뒤처지면, 그때마다 재생 위치를 강제로 앞당기고 시계를 멈췄습니다. 이 동작이 되풀이되면서 영상이 뚝뚝 끌렸습니다. 0.5초 안쪽의 미세한 지연에서는 강제 이동을 건너뛰게 고쳤습니다. 헤드리스 브라우저에 0.3초 출발 지연을 일부러 넣은 모의 시험에서는 8회 발생하던 강제 이동이 0회로 줄었습니다. 느린 회사 PC 본체에서의 최종 재확인은 남겨 두었습니다.

네 번째 장애는 12월 9일 저녁 8시 24분, 디렉터님이 보내신 짧은 메시지로 시작됐습니다.

> "엥? 지금은 tempest에서 얼리 억세스 트레일러 플레이 중에 영상이 전혀 안 나오는데?"

처음에는 방금 올린 영상 클립이 아직 변환 중이라 화면이 비는지 의심했습니다. 파고들어 보니 재생이 7초에서 10초 가까이 밀리는 문제와 화면이 검게 덮이는 문제가 겹쳐 있었고, 이어서 후속 컷에서 세 번째 문제까지 나타났습니다.

먼저 네트워크 병목이 있었습니다. 편집 화면을 열 때 라이브러리와 타임라인의 썸네일 그림 약 292장을 한꺼번에 요청하고 있었습니다. R2 저장소의 S3 주소가 HTTP/1.1로 통신해 브라우저가 한 서버에 동시에 여는 연결은 6개뿐인데, 썸네일이 이 6개를 모두 차지하면서 미리보기 영상과 소리가 6.8초에서 9.6초씩 차례를 기다리고 있었습니다. 화면 밖 썸네일에 지연 로딩(`loading="lazy"`)을 적용하자 첫 영상 표시 시간이 1.5초로 줄었습니다.

그런데 배포 직후 디렉터님이 다시 말씀하셨습니다.

> "집 PC에서도 아직 안 나와 영상이"

서버에서 화면 창 없이 자동으로 돌리는 헤드리스 브라우저 검증에서는 영상이 멀쩡히 나왔는데, 실제 집 PC에서는 화면이 검었습니다. GPU 가속이 달린 실제 Windows 크롬에서 직접 추적해 보니, 화면을 검게 덮은 쪽은 약 한 시간 전(12월 9일 오후 7시 16분) 숏츠 자막 미리보기용으로 배포한 자막 렌더러(`jassub`)였습니다. 이 렌더러는 자막 캔버스를 `desynchronized: true`로 여는데, GPU 합성이 켜진 실제 PC에서는 이 캔버스가 아래 영상을 검게 덮었습니다[^jassub-patch]. 헤드리스 브라우저에는 하드웨어 GPU 합성이 없어 자동 시험이 완전히 놓친 것입니다. 패키지에 패치를 걸어 `desynchronized`를 끄자 트레일러 영상과 자막이 함께 살아났습니다.

![치비 서소영이 하늘색 돋보기를 들고 두 모니터 사이에 서 있다. 왼쪽 모니터에는 밝은 하늘색 재생 삼각형이 떠 있고, 오른쪽 모니터는 완전히 검게 꺼져 있으며 옆의 깔때기 위로 작은 썸네일 조각들이 넘쳐흐르고 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/09-chibi-black-screen.png)
*자동 검증 화면에서는 멀쩡히 나오던 영상이 실제 PC에서 검게 덮이고, 292장의 썸네일 요청이 연결 6개를 가득 막았던 네 번째 장애.*

그 직후 타임라인 38박에 새로 넣은 컷 하나에서 "이 컷을 불러오지 못했어요"라는 오류가 따로 보고됐습니다. 이 문제는 전날(12월 8일) 체감 속도 최적화 때 도입한 하루 고정 서명 URL과 연결돼 있었습니다. 원본 클립을 따로 열어 보는 소스 모니터의 `<video>` 요소는 `crossOrigin` 속성 없이 그 URL을 먼저 받아 크롬 HTTP 캐시에 저장했습니다. `crossOrigin` 없이 요청하면 브라우저가 출처(`Origin`) 헤더를 보내지 않아 저장소도 응답에 허용 표시를 붙이지 않습니다. 고정 서명 URL을 도입하기 전에는 주소가 매번 달라 두 요청이 같은 캐시를 쓸 일이 없었습니다.

그 뒤 타임라인 미리보기가 같은 URL을 `crossOrigin="anonymous"`로 요청했습니다. 세 번째 장애를 고치며 붙인 Web Audio 연결 때문이었습니다. 크롬은 CORS 허용 표시[^cors-note]가 없는 캐시 사본을 그대로 꺼내 주었고, `MissingAllowOriginHeader` 오류로 재생이 차단됐습니다. 소스 모니터의 비디오 태그에 `crossOrigin="anonymous"` 한 줄을 추가하자 막혀 있던 38박 컷까지 정상 재생됐습니다. 기존 캐시가 남아 있던 브라우저는 캐시를 비워야 했습니다.

## 프리미어로 내보내기

12월 4일 설계 때부터 목표로 삼았던 마지막 기능이 12월 10일 새벽에 올라왔습니다.

> "좋아, 프리미어로 내보내기 메뉴를 추가하자. 이건 xml과 사용한 원본까지 일괄로 받고 타이틀 슬레이트와 오디오, 슬립 에디트 내역까지 포함하게."

설계 단계에서는 사용한 씬 단위로 넘기기로 했습니다. 첫 내보내기에서는 디렉터님의 "사용한 원본" 요청과 프리미어에서의 슬립 여유를 고려해, 일단 사용한 원본 파일을 통째로 묶었습니다. FCP7 XML[^fcp7-xml], 오디오, 슬립 인 아웃 지점, PNG로 구운 슬레이트, SRT 자막까지 zip 하나로 내려받는 방식입니다. 디렉터님이 첫 묶음을 내려받기 시작하시자, 하룻밤 사이에 세 번의 개선이 이어졌습니다.

먼저 텍스트 편집 문제가 나왔습니다. 트레일러의 영문 타이틀 21줄이 자막 트랙에 들어와 있었는데, 디렉터님은 화면 위 타이틀 문구를 통칭해 "자막이 아니라 슬레이트야"라고 말씀하셨습니다. 편집기 내부에서는 전체 화면 카드인 슬레이트와 글자 오버레이인 자막과 타이틀이 나뉘어 있었습니다. 에이전트가 이를 투명 PNG로 구워 넘기는 안을 제안하자 디렉터님이 바로 되물으셨습니다.

> "엥 프리미어에 그냥 텍스트로 나가는 걸로 옮길 수 없어?"
> "프리미어에서 텍스트를 수정하거나 효과를 먹이거나 해야 하는데"

투명 PNG로 구워 넘기면 프리미어에서 문구를 고치거나 모션 효과를 적용할 수 없습니다. 대신 프리미어에서 글자를 직접 수정할 수 있는 그래픽 글자 클립 규격을 택해 글자, 글꼴, 크기, 색, 외곽선과 그림자, 정렬, 좌표, 페이드까지 XML에 실었습니다. 전체 화면 슬레이트는 기존대로 PNG로 내보내고, 글자 클립의 모양을 대조할 수 있는 투명 PNG도 비활성화한 「참고」 트랙에 함께 깔아 두었습니다.

내보내기를 누른 직후에는 내려받기 용량 문제가 바로 나왔습니다.

> "와 다운로드가 엄청나게 오래 걸리는데?"

실측해 보니 얼리 억세스 트레일러에 쓰인 원본 56개(컷신 한 편이 1GB를 넘는 파일 포함)를 통째로 묶은 zip이 8.7GB에 달했습니다. 서버 속도 문제라기보다 8.7GB를 한 번에 내려받는 시간 자체가 원인이었습니다. 디렉터님이 "전체 받기", "사용한 부분 앞뒤로 5초 정도 여유를 두고 자른 것만 받기", "xml만 받기" 세 갈래 안을 내시며, 두 번째 방식은 오프셋 계산에 주의하되 해상도와 비트레이트, 프레임레이트가 바뀌지 않게 재인코딩 없이 자르라고 주문하셨습니다.

재인코딩 없이 스트림 복사로 앞뒤 5초 여유를 남겨 자르면[^stream-copy] 화질과 코덱은 원본과 100% 같지만, 영상 키프레임 구조상 실제 시작점이 요청한 5초보다 조금 앞당겨집니다. 이 오프셋을 추정하지 않고 잘린 파일이 원본의 정확히 몇 프레임째부터 시작하는지 실측한 뒤 XML의 인 아웃 지점을 다시 계산했습니다. 원본 56개 가운데 영상 32개에서 쓴 구간만 34개 조각으로 잘랐고, 나머지 오디오와 이미지, 그리고 쓰는 구간이 80%를 넘어 그대로 유지한 영상 8개는 통째로 담았습니다. 실측 검증에서는 이 34개 조각의 클립 시작점 37곳이 원본 같은 지점의 프레임과 일치함을 확인했습니다. 트레일러 묶음 용량은 <strong>8.7GB에서 1.9GB(약 21%)</strong>로 줄었습니다[^export-size].

![tempest 편집기 우상단의 Premiere로 보내기 팝오버 창 확대. 전체 8.1GB, 쓴 부분만 약 1.8GB, XML만 세 가지 선택지와 받기 단추가 뚜렷이 보인다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/07-premiere-export-v2.png)
*최종 완성된 「Premiere로 보내기」 창. 원본 전체, 앞뒤 5초 여유 무손실 자르기, XML만 받기 중 용량을 보고 고른다. 화면은 1024 단위(GiB)로 계산해 전체 8.1GB, 잘랐을 때 예상치 약 1.8GB로 표시한다.*

12월 10일 아침 8시 무렵, 박자 마커를 넣어 달라는 짧은 한 줄이 들어왔습니다.

> "xml에 박자 마커를 포함하자"

88 BPM 기준 1마디 첫 박(`1.1`)부터 37마디 첫 박(`37.1`)까지 145개의 시퀀스 마커가 FCP7 XML에 실려 오전 8시 16분에 메인 브랜치에 병합됐습니다. 에이전트 작업 환경에는 프리미어 프로가 없어 그래픽 글자 클립과 마커가 실제 프리미어에서 어떻게 열리는지는 직접 확인하지 못했습니다. 대신 공개 타임라인 교환 도구(OpenTimelineIO) 시험에서는 샘플 마커 14개가 그대로 읽혔습니다. 실제 트레일러 XML의 마커 145개는 별도 파싱 스크립트로 검증해 보니 계산값과 일치했습니다. 12월 4일 설계에서 잡았던 비트 마커 전달까지 이 커밋으로 마무리된 셈입니다. 이 글의 기준 시점 직후인 오전 9시 38분에는 내보낸 모노 음성이 한쪽 채널로만 나온다는 제보가 들어와 오전 10시 7분에 추가 수리 배포가 이뤄졌습니다.

## 124개 커밋에서 얻은 교훈

12월 5일부터 9일까지 하루 18건에서 28건씩 커밋이 쌓였습니다. 이 닷새를 지나며 몸으로 확인한 점들을 추려 보았사옵니다.

### 1. 기능 목록보다 핵심 불편

프리미어 프로의 기능을 하나씩 따라 만들려 했다면 닷새 안에 기본 구색조차 갖추기 어려웠을 것입니다. 설계에서는 영상 소스를 한곳에서 훑고 빠르게 가편집해 프리미어로 넘기는 흐름만 남겼습니다. 실제로 웹 화면에서 푼 문제는 회고에서 디렉터님이 적어 주신 대용량 파일 전송, 2초 선별, 소스 비대화, 비트 매칭 불편이었고, 트레일러의 색보정과 후반 이펙트는 프리미어에 맡겼습니다. 세로 숏츠 제작 파이프라인을 옮겨 올 때도 별도 도구를 새로 만들지 않고, 투명 오버레이, 필름 그레인, 색 변환, 자막 렌더러처럼 기존 파이썬 스크립트를 대체하는 데 꼭 필요한 기능만 같은 편집기에 보강했습니다.

### 2. 빠른 반복과 직교성 정비

커밋을 빠르게 올리면 눈에 보이는 기능은 금세 늘지만, 그만큼 정비할 거리도 따라 붙습니다. 영상, 오디오, 자막에 기능을 따로 추가하다 보니 어느 날 오디오만 트랙 이동이 안 되는 어긋남이 생겼습니다. 또 12월 8일의 고정 서명 URL과 다음 날 오디오 수리 때 붙인 `crossOrigin` 속성이 충돌해, 허용 표시 없는 캐시 사본이 재사용되기도 했습니다. 빠른 반복을 이어 가려면 며칠 간격으로라도 멈춰 공통 조작 규칙을 맞추고, 여러 기능이 함께 쓰는 주소와 캐시 규칙을 한꺼번에 점검하는 편이 안전합니다.

### 3. 자동 시험과 실제 기기

tempest의 CI(지속적 통합)는 타입 검사, 단위 시험, 빌드, 워커 시험을 자동으로 돌렸고, 화면 점검 스크립트도 작업마다 따로 실행했습니다. 그럼에도 실전 장애 네 건은 모두 실제 사용 중에 드러났고, 숏츠 13편 이관의 색감과 글꼴 차이 역시 에이전트가 보고도 작은 차이로 넘겼던 것을 디렉터님이 직접 눈으로 보고 돌려보내신 뒤에야 잡았습니다. 자막 캔버스가 영상을 덮은 문제는 헤드리스 브라우저에 하드웨어 GPU 합성이 없어 처음부터 재현될 수 없었습니다. 느린 PC의 영상 끌림은 지연을 흉내 낸 시험을 따로 만든 뒤에야 재현됐습니다. 자동 검증은 시험 코드에 적어 둔 조건만 확인해 줄 뿐입니다. 집 PC의 GPU 합성이나 사람 눈으로 본 자막 색감처럼 시험 바깥에 있는 조건은 실제 기기와 실제 데이터로 부딪혀 봐야 잡히옵니다.

### 4. 사람과 에이전트가 공유하는 문서

tempest에서 실제 작업 방식을 가장 크게 바꾼 설계 결정은 웹 편집기와 MCP 창구가 동일한 서버 함수와 편집 문서 판 번호를 쓰게 한 점입니다. 실제 얼리 억세스 트레일러 문서 한 장의 2,008판 이력에는 디렉터님의 브라우저 직접 편집 1,990회와 에이전트의 MCP 일괄 편집 18회(단위 변환 1건 포함)가 함께 남아 있습니다. 같은 문서 위에서 디렉터님은 브라우저로 컷을 다듬었고, 에이전트는 MCP로 초기 시퀀스와 박자 격자를 세팅하고, 옛 소리 클립을 정리하며, 새 효과음과 내레이션 트랙을 만들고, 컷의 소스 영상을 일괄 교체했습니다. 기존 숏츠 14편은 에이전트가 MCP로 타임라인을 조립해 올렸고, 웹 화면 배너로 바뀐 곳을 검수할 수 있는 구조까지 갖췄습니다. 새 숏츠 한 편을 처음부터 이 흐름으로 검수해 발행하는 실전 검증은 앞으로 남겨 두고 있습니다.

![치비 서소영과 작고 둥근 기계 로봇이 책상을 사이에 두고 마주 앉아 길게 펼쳐진 타임라인 두루마리 하나를 함께 다룬다. 왼쪽에서는 치비 서소영이 필름 컷을 맞추고 있고, 오른쪽에서는 로봇이 하늘색 오디오 파형 블록을 끼워 넣고 있다](https://img.seosoyoung.eiaserinnys.me/images/tempest-web-video-editor-postmortem/10-chibi-shared-doc.png)
*사람이 브라우저에서 컷을 다듬는 같은 편집 문서 위에서 에이전트가 오디오와 초안을 함께 조립하는 구조.*

12월 3일 디렉터님이 물으신 것은 구글 시트처럼 여러 사람이 한 타임라인을 쓰는 도구였습니다. 실제 설계에서는 초대 협업자의 권한을 원본 업로드와 완성본 내려받기로 한정하고, 사람 여럿이 동시에 한 타임라인을 고치는 기능은 범위에서 뺐습니다. 그 대신 닷새 만에 손에 쥔 것은 사람과 에이전트가 같은 편집 문서를 함께 쓰는 환경인 셈이옵니다.

[^chibi-cover]: 본 글의 커버와 본문 치비 삽화 세 장은 [「느낌적인 느낌을 숫자로 옮기는 일」](/posts/feeling-into-numbers/)의 치비 서소영 라인아트를 참조하여 `gpt-image-2.6-flare` image-to-image로 생성했다.
[^tempest-repo]: tempest 오픈소스 저장소 (MIT 라이선스), https://github.com/eiaserinnys/tempest
[^code-stats]: 2026년 12월 10일 오전 8시 16분(`origin/main` 커밋 `21f19a3`) 기준 124개 커밋(머지된 PR 122건, 12월 5~9일 일별 커밋 28, 21, 18, 27, 26건과 12월 10일 4건). 코드 규모는 `apps/web` 282파일 38,453줄(화면 점검 파이썬 스크립트 22,557줄 포함), `apps/server` 95파일 6,981줄, `worker` 41파일 4,296줄, `packages/edit-doc` 40파일 3,268줄, `packages/contracts` 7파일 350줄(총 465파일 53,348줄). 같은 시각 운영 DB 집계 기준 프로젝트 18개, 활성 미디어 668개(47.3GB), 분할된 씬 1,908개, 완료 렌더 100건, 디렉터님의 브라우저 직접 편집 1,990회(자동 단위 변환 4건 제외)다. 대표 프로젝트인 얼리 억세스 트레일러는 업로드 파일 244개(영상 222편, 오디오 16개 등, 총 35.5GB / 1024 단위 33.1GiB), 편집 문서 2,008판, 직접 편집 1,990회다.
[^slip-edit]: 슬립 에디트(slip edit)는 타임라인 위에서 클립이 차지하는 시작 시각과 길이는 고정해 둔 채, 그 클립이 원본 영상의 어느 구간을 보여 줄지만 앞뒤로 미는 편집 방식이다. 음악 박자에 컷 길이를 먼저 맞춰 두고, 그 칸 안에서 가장 알맞은 타격 순간만 골라 맞추는 트레일러 편집에서 핵심 동작이 된다.
[^r2-note]: Cloudflare R2는 송신 트래픽(egress) 요금이 없는 S3 호환 객체 저장소다. 2026년 12월 공식 요금표(https://developers.cloudflare.com/r2/pricing/) 기준 보관량 GB당 월 0.015달러로, 월 350GB 보관 시 약 5.1달러, 1TB 보관 시 월 15달러 수준에서 영상 원본과 프록시를 주고받을 수 있다.
[^proxy-note]: 프록시(proxy)는 2560x1440 고프레임(60~120fps) 원본 대신 브라우저에서 빠르게 탐색하고 재생할 수 있도록 미리 변환해 둔 720p 저용량 사본이다. 편집은 프록시로 하고, 최종 렌더링과 프리미어 내보내기에는 원본을 사용한다.
[^mcp-note]: MCP(Model Context Protocol)는 AI 에이전트가 외부 도구의 기능을 표준 형식으로 조회하고 호출하기 위한 공통 규약이다. tempest는 `POST /mcp` 창구를 열어 웹 편집기와 동일한 서버 함수를 에이전트에게 제공한다.
[^hyperframes]: HeyGen, `hyperframes` 오픈소스 저장소, https://github.com/heygen-com/hyperframes (분석 기준 커밋 `a14bd52`).
[^apache-notice]: `hyperframes`의 오디오 파형 피크 축약과 음량 표시, 다중 썸네일 띠, 드래그 자동 스크롤 관련 순수 함수와 시험 코드는 Apache 2.0 라이선스에 따라 tempest로 가져왔으며, 원저작권과 출처를 tempest 저장소의 `THIRD_PARTY_NOTICES.md`에 고지했다.
[^ortho-file]: 구현은 웹 편집기의 `apps/web/src/timeline/element-kinds.ts` 요소 어댑터 계층에 모았다.
[^bt601-note]: BT.601과 BT.709는 RGB 색상을 영상 압축용 YUV 색상으로 바꿀 때 쓰는 표준 변환 행렬이다. HD 영상 표준은 BT.709지만, 옛 FFmpeg 명령에서 별도 지정 없이 변환된 기존 숏츠와 색감을 똑같이 맞추기 위해 문서별 BT.601 선택 옵션을 두었다.
[^jassub-repo]: JASSUB(libass WebAssembly 자막 렌더러), https://github.com/ThaUnknown/jassub
[^lufs-note]: LUFS(Loudness Units relative to Full Scale)는 ITU-R BS.1770 방송 표준(https://www.itu.int/rec/R-REC-BS.1770)을 바탕으로 사람 귀가 느끼는 평균 체감 음량을 재는 단위다. 기준 1편 이관에서는 대사 -16 LUFS, 배경음악 -33 LUFS 기준으로 조정해 최종 -15.0 LUFS를 맞췄고, 나머지 13편은 각 기존 완성본의 음량에 맞춰 -14.1에서 -16.4 LUFS 범위로 재현했다.
[^jassub-patch]: `jassub` 2.5.38의 캔버스 렌더러가 WebGL2, WebGL1, 2D 컨텍스트를 열 때 `desynchronized: true`로 저지연 캔버스를 요청하면서, Windows 크롬 GPU 합성 환경에서 투명 자막 층이 아래 `<video>` 요소를 검게 덮는 현상이 발생했다. `pnpm patch`로 세 곳 모두 `desynchronized: false`를 적용해 해결했다(tempest PR #118, https://github.com/eiaserinnys/tempest/pull/118).
[^cors-note]: CORS(Cross-Origin Resource Sharing)는 웹 페이지가 자기 도메인과 다른 주소의 파일(여기서는 R2 저장소)을 자바스크립트나 오디오 장치로 읽으려 할 때, 저장소 서버가 응답 헤더로 접근 허용을 명시해야 통과시키는 브라우저 보안 규칙이다.
[^fcp7-xml]: FCP7 XML(Final Cut Pro 7 XML, `xmeml`)은 타임라인의 트랙, 클립 인 아웃 지점, 오디오, 마커를 기술하는 공개 교환 형식이다. 어도비 프리미어 프로의 자체 프로젝트 파일(`.prproj`)은 내부 형식이 복잡하고 버전 의존성이 커서, 외부 도구가 타임라인을 넘길 때는 프리미어가 기본으로 가져오는 FCP7 XML을 널리 쓴다.
[^stream-copy]: 스트림 복사(stream copy)는 영상을 풀었다가 다시 압축(재인코딩)하지 않고 원본 압축 데이터 패킷을 그대로 잘라 새 파일에 옮기는 방식이다. 화질 손실이 전혀 없고 속도가 매우 빠르지만, 압축 구조상 화면 전체 정보를 담은 기준 프레임(키프레임) 지점에서만 정확히 자를 수 있어 시작점이 몇 초 앞당겨질 수 있다.
[^export-size]: 같은 문서(판 2008)의 실측 바이트(약 87억 3천만 바이트 대 약 18억 6천만 바이트, 약 21%)를 십진 GB(1000^3)로 표기하면 8.7GB 대 1.9GB이고, 1024^3 단위로 환산하면 8.1GiB 대 1.73GiB다. 팝오버 화면의 「전체 8.1GB」는 1024 단위 실측 합계, 「약 1.8GB」는 자르기 전 비트레이트로 추산한 예상 용량이다.
