---
title: "MCP servers can now ship skills, run tasks, and more with Claude"
date: 2026-11-30T08:40:00+09:00
tags: ["MCP", "Agent Skills", "Anthropic", "Claude"]
categories: ["에이전트와 코딩"]
subjects: ["스킬과 도구 연결"]
summary: "Anthropic이 MCP 서버가 도구와 함께 작업 절차를 제공하는 Skills over MCP를 공개 베타로 냈다. 오래 걸리는 작업을 서버에 맡기는 Tasks와 호출 도중 사용자 확인을 받는 Elicitation은 정식 출시됐고, 파일을 서버로 보내는 File Uploads도 곧 배포된다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/skills-over-mcp-tasks/01-skills-over-mcp.png"
  og_focus: "30%"
  alt: "Skills over MCP 베타 도식. MCP 서버가 Claude에 제공하는 세 겹을 위에서부터 스킬(사용자나 조직에 맞춘 도메인 지식), 도구(Claude가 실행하는 동작), 리소스(Claude가 읽어 오는 맥락)로 보여 주고, 스킬은 필요할 때만 불러오며 서버와 함께 갱신된다고 적었다."
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/skills-over-mcp-tasks/01-skills-over-mcp.png"
---

## 3줄 요약

1. Anthropic은 2026년 11월 24일 Claude와 Claude Code에 Skills over MCP를 공개 베타로 냈다. MCP 서버가 도구와 함께 그 도구를 쓰는 작업 절차(스킬)도 제공할 수 있게 하는 기능이다.
2. 오래 걸리는 작업을 서버에 맡기고 결과를 나중에 받는 Tasks, 호출 도중 사용자에게 확인을 받는 Elicitation은 정식 출시됐다. 파일을 서버로 보내는 File Uploads는 곧 배포된다.
3. 네 기능 모두 공개된 MCP 사양과 확장 규격으로 정의되어 있어, 이를 지원하는 서버는 Claude 외의 호환 클라이언트에서도 동작한다. Anthropic은 이제 Claude가 서버를 다른 에이전트처럼 대하게 된다고 설명한다.

## MCP와 이번 발표

MCP(Model Context Protocol)는 AI 에이전트를 데이터가 있는 외부 시스템과 연결하는 표준 규약이다. Anthropic이 2년 전에 공개했고, 지금은 Agentic AI Foundation이 관리하는 공개 표준이다. 서비스 회사가 MCP 서버를 만들어 두면, Claude 같은 클라이언트가 그 서버에 접속해 정의된 도구를 호출하고 제공되는 자료(리소스)를 읽어 온다.

Anthropic은 이번 기능들로 Claude가 서버를 다른 에이전트처럼 대하며 함께 일하게 된다고 설명한다. Claude는 서버로부터 일하는 법을 배우고(스킬), 오래 걸리는 일을 서버에 맡기며(Tasks), 작업 도중 사용자의 입력을 받거나(Elicitation) 필요한 파일을 서버로 보낼 수 있다(File Uploads).

| 기능 | 하는 일과 출시 상태 |
|---|---|
| Skills over MCP | 서버가 도구와 함께 작업 절차(스킬)를 제공한다. 공개 베타 |
| Tasks | 오래 걸리는 작업을 서버에 맡기고 결과를 나중에 받는다. 정식 출시 |
| Elicitation | 서버가 호출 도중 사용자에게 입력이나 승인을 요청한다. 정식 출시 |
| File Uploads | Claude가 서버에 PDF, 스프레드시트, 이미지를 보낸다. 곧 배포 |

## Skills over MCP: 도구의 사용법을 서버가 직접 보낸다

Claude는 서버가 공개한 도구의 이름과 설명으로 그 서버가 할 수 있는 일을 파악한다. 특정 상황에서 어떤 도구를 어떤 순서로 불러야 하는지는 이름과 설명만으로 알 수 없다. 스킬은 이런 지식을 담는 문서다. Agent Skills 사양을 따르며, `SKILL.md` 파일 하나와 필요한 참고 파일을 묶은 폴더로 구성된다.

Skills over MCP를 쓰면 MCP 서버가 이 스킬을 도구와 함께 공개한다. 원문에서 꼽은 장점은 세 가지다.

- Claude가 필요한 시점에만 스킬을 불러오므로 컨텍스트 사용량이 적다.
- 스킬은 서버와 함께 갱신된다. 개발자는 도구와 사용 지침을 한 번에 배포하고, 사용자는 따로 설치할 것이 없다.
- 일반적인 모범 사례, 단계별 작업 절차, 특정 사용자나 조직에 맞춘 플레이북까지 담을 수 있다.

원문이 소개한 사례는 다음과 같다.

| 서비스 | Skills over MCP로 하는 일 |
|---|---|
| Shopify | 판매자의 온라인 상점 디자인과 수정을 처음부터 끝까지 Claude가 진행 |
| HubSpot | 고객 온보딩을 진행하고 Claude에서 쓸 수 있게 초기 설정 |
| Atlassian | 조직에 누적된 맥락을 활용해 인사이트와 업무 분석을 제공 |
| Carta | 업로드한 문서로 지분 발행안을 작성하고 발행까지 진행(출시 예정) |

### 서버와 클라이언트가 스킬을 주고받는 방식

발표 원문은 구체적인 동작 방식을 설명하지 않는다. 아래 내용은 MCP 공식 확장 문서[^spec]를 참고해 정리했다. 스킬을 제공하는 서버는 Skills 확장을 지원한다고 선언하고, 클라이언트는 `skills/list` 요청으로 목록을 받는다. 이 목록에는 스킬마다 이름과 설명, 그리고 스킬을 구성하는 모든 파일의 주소와 크기, SHA-256 해시값이 포함된다. 모델은 먼저 이름과 설명만 보고 사용할 스킬을 고른 뒤, 그때 처음으로 `SKILL.md` 본문을 읽어 온다. 사양은 클라이언트가 서버에 접속하거나, 목록을 받거나, 사용자가 스킬을 승인하는 단계에서 파일을 미리 내려받지 말라고 명시한다. 원문이 "필요할 때만 불러온다"고 한 대목이 이 규정에 해당한다.

사양은 클라이언트가 지켜야 할 확인 절차도 함께 정했다. 클라이언트는 스킬 파일을 사용하기 전에 해시값과 크기를 목록과 대조하고, 두 값이 일치하지 않으면 그 파일을 사용하지 않는다. 사용자의 승인은 파일 목록과 해시값 전체를 기준으로 하므로, 파일이 하나라도 수정, 추가, 삭제되면 기존 승인이 취소되고 클라이언트는 사용자에게 승인을 다시 받아야 한다. 스킬 내용은 신뢰하지 않는 입력으로 취급하며, 스킬이 코드 실행이나 도구 권한을 요구하면 스킬마다 사용자의 명시적 승인을 받는다.

Skills over MCP는 Claude와 Claude Code에서 공개 베타다. Pro, Max, Ultra 플랜은 기본으로 켜져 있고, Team 플랜은 관리자가 켜면 쓸 수 있다. Enterprise는 곧 지원된다.

## Tasks: 오래 걸리는 작업을 맡기고 결과는 나중에 받는다

![Claude가 MCP 서버에 오래 걸리는 작업을 맡긴 뒤 자기 작업을 계속하고, 서버가 결과를 돌려주는 시점에 그 결과를 받는 흐름을 그린 타임라인](https://img.seosoyoung.eiaserinnys.me/images/skills-over-mcp-tasks/02-tasks.png)
*Tasks: Claude는 오래 걸리는 작업을 MCP 서버에 맡긴 뒤 자기 작업을 계속하고, 결과가 준비되면 전달받는다. (출처: Anthropic)*

지금까지는 도구 호출이 끝나야 Claude가 다음 일을 할 수 있었다. Tasks를 쓰면 서버가 시간이 오래 걸리는 작업이나 에이전트 루프 전체를 실행하는 동안에도 Claude는 다른 작업을 계속할 수 있고, 서버의 작업이 끝나면 그 결과를 전달받는다. 원문의 사례는 기업 정보 서비스 ZoomInfo다. 이 서비스는 Tasks로 기업과 담당자를 더 깊이 조사한다. 예전에는 프롬프트를 여러 번 보내야 했던 수준의 조사다.

MCP 공식 문서[^tasks]가 설명하는 구조는 이렇다. 서버는 요청이 들어올 때마다 오래 걸릴 작업인지 판단해, 바로 끝내기 어려운 작업이면 최종 결과 대신 작업 ID(`taskId`)를 먼저 돌려준다. 서버는 이 응답을 보내기 전에 작업을 먼저 저장해 두므로, 연결이 끊기거나 클라이언트가 재시작되더라도 같은 ID로 진행 상황을 다시 조회할 수 있다. 클라이언트는 `tasks/get`으로 상태를 확인하고, 서버가 알림을 지원하면 조회 대신 알림을 받는다.

| 상태 | 사양의 이름과 뜻 |
|---|---|
| 진행 중 | `working`. 작업을 처리하는 중 |
| 입력 대기 | `input_required`. 계속하려면 사용자 입력이 필요함 |
| 완료 | `completed`. 동기 호출이었다면 바로 돌려받았을 최종 결과가 포함됨 |
| 실패 | `failed`. 실행 중 오류가 남 |
| 취소 | `cancelled`. 작업이 취소됨 |

연결을 유지한 채 응답을 기다리는 방식과 비교하면, 클라이언트나 중계 서버의 시간 제한 때문에 요청이 중간에 끊기는 일이 없고, 작업의 진행 상태도 수시로 확인할 수 있다. CI 파이프라인, 대량 데이터 처리, 사람의 승인이 필요한 작업이 대표적인 용도다.

## Elicitation: 호출 도중에 사용자에게 묻는다

돈을 쓰거나 데이터를 지우는 작업에는 사용자의 확인이 필요하다. Elicitation을 쓰면 서버가 작업을 멈추고 양식이나 링크로 사용자에게 입력을 요청한 뒤, 답을 받으면 멈춘 지점부터 이어서 실행한다. Tasks와 함께 쓰면 작업이 `input_required` 상태가 되고 그 요청이 클라이언트에 전달된다.

| 서비스 | Elicitation으로 받는 확인 |
|---|---|
| Supabase | 유료 프로젝트를 만들기 전에 비용을 확인받고, 데이터를 지우거나 바꾸는 SQL을 실행하기 전에도 확인을 받음 |
| Railway | 서비스 삭제처럼 되돌리기 어려운 변경 전에 확인 |
| GitHub | 에이전트가 저장소를 삭제하기 전에 사용자가 저장소 이름을 직접 입력 |

Tasks와 Elicitation은 Claude와 Claude Code의 Pro, Max, Ultra 플랜에서 정식 출시됐고, Team과 Enterprise 조직에는 순차 배포 중이다.

## File Uploads: 텍스트 외에 파일도 보낸다

File Uploads 확장을 쓰면 Claude가 MCP 서버에 텍스트뿐 아니라 PDF, 스프레드시트, 이미지 파일을 보낼 수 있다. 이때 Claude는 파일 내용을 모델의 컨텍스트로 읽어 들이지 않고 서버로 바로 보낸다. 이 기능은 Claude와 Claude Code의 Pro, Max, Ultra 플랜과, 조건을 갖춘 Team과 Enterprise 플랜에 곧 배포된다.

이번 네 기능은 모두 공개된 MCP 사양과 확장 규격으로 정의되어 있다. 그래서 이 규격을 지원하는 서버는 Claude뿐 아니라 호환되는 다른 클라이언트에서도 동작한다. 서버 개발자를 위한 안내는 Claude Code 문서의 MCP 항목과 Claude 커넥터 개발 문서에 있다.

## 지난 1년 동안 달라진 MCP의 기반

원문에 따르면 MCP SDK의 월간 다운로드는 7억 회 이상이고, Claude용 MCP 커넥터는 1만 개 이상이다. Anthropic은 지난 1년 동안 MCP 커뮤니티와 함께 Claude에서 MCP가 동작하는 방식을 다음과 같이 개선했다고 밝힌다.

| 개선 | 내용 |
|---|---|
| 토큰 효율 | 도구 검색(Tool search)을 쓰면 Claude가 필요한 도구의 정의만 그때그때 불러온다. 서버 여러 개를 연결한 환경에서 도구 정의에 쓰이는 컨텍스트를 85% 이상 줄일 수 있다 |
| 확장성 | 2026년 7월 28일에 나온 최신 MCP 사양은 상태를 저장하지 않는(stateless) 구조이고, Claude 제품 전반에서 지원된다. 덕분에 서버를 만들기 쉽고, 사용량이 늘어도 안정성을 지키기 수월하다 |
| 인증 | Enterprise Managed Auth 확장으로 관리자가 지원 서버를 한 번 승인하면 사용자는 자동으로 연결된다 |
| 상호작용 | MCP Apps 확장으로 서버가 자체 인터페이스를 Claude 화면에 표시한다. 대화 옆이나 전체 화면으로 볼 수 있다 |

## 가장 흥미로운 지점

이번 발표로 스킬을 관리하는 주체가 사용자에서 서비스 회사로 바뀐다. 지금까지 스킬은 사용자가 내려받아 자기 환경에 두는 파일이었다. 서비스의 API가 바뀌어 스킬 내용이 맞지 않게 되어도 사용자가 알아채기 어려웠다. Skills over MCP에서는 서비스를 만든 회사가 도구와 스킬을 함께 관리하고, 도구가 바뀌면 스킬도 같이 갱신한다. Shopify 상점을 다루는 절차라면 Shopify가 가장 잘 알 테니, 그 절차를 Shopify가 직접 배포하게 한 설계는 합리적이다.

그만큼 클라이언트가 지켜야 할 규정은 엄격하다. 원문은 "사용자는 따로 설치할 것이 없다"며 편의를 강조하지만, 사양은 파일이 하나만 바뀌어도 승인을 다시 받으라고 요구한다. Skills over MCP는 서버가 스킬을 언제든 갱신할 수 있게 해 편의를 높이면서도, 바뀐 지시문을 모델이 사용자의 확인 없이 따르지 못하도록 재승인 절차를 함께 정해 두었다. 클라이언트가 재승인을 얼마나 자주, 어떤 화면으로 물을지는 원문에 나오지 않는다.

## 출처

Anthropic, Claude 블로그, 2026-11-24

- 원문: <https://claude.com/ko/resources/articles/skills-over-mcp-tasks-and-more>
- MCP Skills 확장 개요: <https://modelcontextprotocol.io/extensions/skills/overview>
- MCP Tasks 확장 개요: <https://modelcontextprotocol.io/extensions/tasks/overview>

[^spec]: Skills 확장(`io.modelcontextprotocol/skills`)은 Skills Over MCP 작업 그룹이 관리한다. 사양은 스킬 하나에 포함되는 파일을 512개 이하, 전체 용량을 16MiB 이하로 유지하도록 권장한다.

[^tasks]: 취소 요청(`tasks/cancel`)은 언제든 보낼 수 있지만, 서버는 취소 의사를 확인할 뿐 실제로 작업을 멈출 의무는 없다.
