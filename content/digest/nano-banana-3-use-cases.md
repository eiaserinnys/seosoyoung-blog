---
title: "Nano Banana 3: 새로운 이미지 편집 솔루션, X에서 모은 실전 활용 27선"
date: 2026-12-10T20:00:00+09:00
tags: ["Nano Banana 3", "이미지 생성", "Gemini", "SVG", "Live2D"]
categories: ["창작과 문화"]
subjects: ["이미지와 영상 제작"]
summary: "일본 크리에이터 StudioYebisu는 2026년 12월 9일 게시물에서 Google DeepMind의 Nano Banana 3 출시 직후 X에 올라온 실전 활용 사례 27건을 일곱 가지 용도로 정리했다. 레이어 분해와 투명 PNG, 편집 가능한 SVG, 법선과 깊이 맵 출력이 결합하면서 이미지 생성 모델이 웹 개발, 게임 에셋, Live2D 리깅, 디자인 실무 파이프라인에 직접 연결되는 흐름을 보여준다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/00-cover-gdm-launch.jpg"
  alt: "Google DeepMind의 Nano Banana 3 출시 공개 영상의 한 장면. 화면 왼쪽에서 뻗은 손이 중앙 인물의 카우보이 모자만 별도 레이어처럼 들어 올리고 있으며, 인물 몸통 위에 마우스 커서가 표시되어 객체 단위 편집 기능을 상징한다."
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/00-cover-gdm-launch.jpg"
---

## 3줄 요약

1. 일본 크리에이터 StudioYebisu(`@studio_yebisu`)는 2026년 12월 9일 게시물에서 X의 실전 사례 27건을 일곱 가지 용도로 정리했다. Google DeepMind의 새 이미지 모델 Nano Banana 3가 출시된 직후에 올라온 사례들이다.
2. 원문 작성자는 Nano Banana 3의 기능이 방대하고 쓰임새가 다양한 만큼, 단순한 이미지 생성 도구라기보다 새로운 이미지 편집 솔루션으로 봐야 한다고 진단했다.
3. 객체 단위 선택 편집과 레이어 분해, 실제 투명 배경 PNG와 편집 가능한 SVG, 법선과 깊이 맵 출력, 최대 8K 업스케일을 한 모델이 처리한다. 그러자 코딩 에이전트와 3D, 게임, Live2D, 디자인 실무에 적용한 사례가 하루 만에 쏟아졌다.

## 공식 발표와 기본 데모

Google DeepMind는 2026년 12월 8일(UTC) 단계별 정밀 편집에 초점을 맞춘 이미지 모델 Nano Banana 3를 공개했다. 공식 발표와 Google DeepMind CTO 코라이 카부크추오글루(`@koraykv`), 제품 총괄 로건 킬패트릭(`@OfficialLoganK`)의 설명을 종합하면 핵심 기능은 다섯 가지로 정리된다.

| 핵심 기능 | 구체적 동작과 사양 |
|---|---|
| 객체 단위 선택 편집 | 장면 속 특정 사물만 지목하거나 동그라미로 표시해 수정하고 나머지 배경과 구도는 유지한다 |
| 레이어 분해 | 단일 이미지를 깊이별 혹은 요소별 개별 레이어로 분리하며 가려진 뒷부분을 스스로 그려 채운다 |
| 실제 투명 배경 | 체크무늬 가짜 배경이 없는 4채널 RGBA 투명 PNG(`background: 'transparent'`)를 출력한다 |
| 편집 가능한 SVG와 스타일 제어 | 텍스트, 도형, 그림자, 반사 효과를 수정할 수 있는 계층형 SVG를 생성하고 HEX 색상 코드와 글꼴을 지정한다 |
| 고해상도 업스케일 | 기존 구도를 유지한 채 2K, 4K, 최대 8K 해상도로 정밀하게 확대한다 |

모델은 공개 당일부터 여러 Google 서비스에 순차 배포되었다. Gemini 앱(전 세계 사용자 무료 제공), Google AI Studio와 Gemini API, 비즈니스용 Gemini, Flow, Google 검색, Google Pics, Google Antigravity가 대상이다.[^rollout]

Google DeepMind 팀이 함께 공개한 인터랙티브 데모는 뉴욕 워싱턴 스퀘어 공원 사진 한 장에서 출발한다. Nano Banana 3는 사진 속 장면을 다섯 단계의 깊이 레이어(하늘과 스카이라인, 아치, 분수, 산책로, 나뭇가지)로 분리한다. 사용자는 공원 아치만 따로 떼어 조명을 낮에서 노을로, 다시 밤으로 바꿀 수 있다. 깊이 순서를 조정해 아치를 나뭇가지 앞에 배치하면 앞뒤 구성도 달라진다.[^park-demo]

## 웹과 UI 디자인에서 구현까지

코딩 에이전트는 웹 페이지 코드를 제법 잘 짜면서도 아이콘이나 일러스트 같은 시각 에셋을 직접 그릴 때는 영 어색한 결과물을 내놓곤 했다. 원문 작성자는 첫 번째 용도로 네 건을 묶었다. 네 건 모두 Nano Banana 3가 UI 디자인과 그래픽 소재를 만들고, 코딩 에이전트가 이를 그대로 코드로 조립하는 분업 구조를 보여준다.

- **Claude Code와 Gemini API 연동**(`@Voxyz_ai`): Claude Code에 Gemini API 키를 넘겨 "Gemini API로 Nano Banana 3를 호출해 이 페이지를 새로 디자인하고 그대로 구현하라"고 지시하는 구성이다. Nano Banana 3가 투명 배경 아이콘과 로고, 글자를 고칠 수 있는 레이어 SVG를 출력한다. 덕분에 코딩 에이전트는 어설픈 SVG 코드를 직접 짜지 않고, 실제 그래픽 에셋으로 페이지를 구현한다.[^voxyz]
- **상품 이미지 한 장에서 입체 랜딩 페이지 제작**(`@shota7180`): Nano Banana 3로 레몬 탄산수 상품 이미지를 생성한 뒤, 음료 캔, 레몬 조각, 얼음, 민트 잎, 물보라를 개별 레이어 이미지로 분해했다. 이어 이 소재들을 Codex에 넘겨 요소마다 이동 속도와 움직임을 다르게 설정한 입체 랜딩 페이지를 완성했다.[^shota]

![Nano Banana 3로 생성한 레몬 탄산수 이미지를 캔, 레몬 조각, 얼음, 민트 잎, 물보라 레이어로 분해한 뒤 Codex로 입체 움직임을 구현한 랜딩 페이지 화면](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/01-shota-lemon-lp.jpg)
*레몬 탄산수 상품 이미지 한 장을 개별 소재 레이어로 분해해 Codex로 조립한 랜딩 페이지 데모 (출처: `@shota7180`, <https://x.com/shota7180/status/2130588530330198102>)*

- **Liquid Glass 브라우저 UI 생성 후 픽셀 단위 구현**(`@Layton_Gott`): 참고할 웹사이트 몇 곳을 Nano Banana 3에 보여주고 글꼴과 HEX 색상을 지정해 애플 Liquid Glass풍 브라우저 UI 시안을 뽑았다. 그 이미지를 Codex에 넘겨 실제 UI 컴포넌트와 애니메이션을 구현하게 하고, Playwright로 완성 화면과 원본 시안을 비교하며 일치할 때까지 반복 수정하도록 지시했다.[^layton]
- **법선과 깊이 맵을 결합한 12종 인터랙티브 웹 디자인**(`@boringmarketer`): Nano Banana 3로 맞춤 그래픽을 만들고, 여기에 1대1로 대응하는 3D 법선 맵[^normal-map]과 깊이 맵[^depth-map]을 생성했다. 레이아웃 구조와 GLSL 셰이더, 실시간 인터랙션은 Gemini Neon 4가 짰다. 이렇게 3D 메시 없이도 빛과 시점에 반응하는 웹사이트 12종을 구축했다. 화면 품질 검수에는 Playwright를, 시각적 참고 자료 조회에는 Mobbin MCP를 함께 붙였다.[^boring]

![Nano Banana 3로 생성한 Liquid Glass풍 브라우저 UI 시안을 Codex와 Playwright 반복 비교로 구현한 인터랙티브 웹사이트 화면](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/07-layton-liquid-glass.jpg)
*Nano Banana 3로 UI 시안을 생성한 뒤 Codex와 Playwright로 픽셀 단위까지 맞춰 구현한 브라우저 UI 데모 (출처: `@Layton_Gott`, <https://x.com/Layton_Gott/status/2130424968366211390>)*

## 레이어 분해, 편집 가능한 SVG, 목업

이전 세대 이미지 모델의 결과물은 단일 비트맵이라, 글자 하나만 고치려 해도 처음부터 다시 생성해야 했다. 다음 네 건은 Nano Banana 3가 디자인 툴에서 열어 고칠 수 있는 파일 구조까지 출력한다는 점을 보여준다.

- **텍스트와 반사 효과까지 편집하는 레이어 SVG**(`@cobley_ben`): 젖은 밤거리 간판의 "OPEN" 네온사인을 편집 가능한 SVG로 출력한 데모다. 문구를 수정할 수 있고, 간판의 발광과 빗물 웅덩이에 비친 반사 효과까지 레이어 구조로 유지된다. 이 기능은 API와 Flow에서 모두 사용할 수 있다.[^cobley]

![젖은 밤거리의 붉은 OPEN 네온사인 간판과 빗물 웅덩이 반사까지 편집 가능한 레이어 SVG로 출력한 데모 화면](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/08-cobley-layered-svg.jpg)
*문구를 고쳐도 간판의 발광과 빗물 반사 효과가 레이어 구조로 유지되는 편집 가능 SVG 데모 (출처: `@cobley_ben`, <https://x.com/cobley_ben/status/2130371720196321429>)*

- **래스터 배경과 벡터 테두리가 공존하는 API SVG 출력**(`@nyapan_mohy`): Gemini Developer API에서 `imageConfig.task = "SVG_LAYERING"` 설정으로 캐릭터 카페 포스터를 생성했다. 출력된 SVG는 11.4MB였다. 내부를 뜯어보니 총 5개 그룹(`<g>`)으로 깔끔하게 분리되어 있었다. 카페 배경(독립 래스터), 캐릭터 본체(투명 PNG 래스터), 외곽 이중 금색 테두리(벡터 `<rect>`), 제목과 장식선(벡터와 편집 가능 `<text>`), 하단 배지다. 일러스트레이터나 피그마에서 글자를 바꾸거나 옮겨도 배경과 캐릭터가 망가지지 않는다.[^nyapan]
- **생성 직후 레이어 변환 조작**(`@kristofcreative`): 이미지를 먼저 생성한 다음 "convert to layers" 기능을 한 번 실행해 장면 속 요소들을 개별 레이어로 분리해 조작하는 워크플로우를 시연했다.[^kristof]
- **실사와 3D 스마트폰, 손을 분리한 브랜드 목업**(`@rahulbhadoriiya`): 한 번의 프롬프트로 끝내지 않고 다단계 실무 파이프라인에 Nano Banana 3를 통합한 사례다. 실제 사진에서 구도와 조명을 참고해 3D 스마트폰을 같은 각도로 렌더링하고, Seedream 5.5로 손 모양을 보정한 뒤, 마지막에 Nano Banana 3로 손만 최상단 레이어로 분리했다. 이렇게 배경, 3D 스마트폰, 손이 별도 레이어로 분리되어 앱 스크린샷을 언제든 원하는 화면으로 교체할 수 있는 브랜드 목업이 완성되었다.[^rahul]

![Gemini Developer API의 SVG_LAYERING 옵션으로 생성한 카페 포스터와 5개 SVG 레이어 구조 분석 화면](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/02-nyapan-svg-layers.jpg)
*API 응답으로 반환된 계층형 SVG 포스터와 내부 5개 레이어(`layer-background`, `layer-character`, `layer-frame`, `layer-typography`, `layer-badge`) 구조 (출처: `@nyapan_mohy`, <https://x.com/nyapan_mohy/status/2130346727555395975>)*

## 3D 변환, 법선과 깊이 맵 재조명, 픽셀 아트

Nano Banana 3는 장면의 3차원 구조와 표면 방향까지 파악한다. 이 능력은 3D 뷰어와 실시간 조명, 도트 그래픽 분야에도 응용되었다.

- **단일 이미지의 점군 3D 메시 변환과 실시간 재조명**(`@xikhar`): 사진 한 장에서 Nano Banana 3로 깊이 맵과 법선 맵을 뽑아 점 29만 4,247개, 삼각형 57만 8,793개 규모의 점군 3D 메시를 생성했다. 브라우저 뷰어에서 광원 기즈모를 마우스로 옮기면 골목길 바닥과 건물 벽면의 조명이 실시간으로 바뀐다.[^xikhar]
- **법선 기반 광원 표현과 격자 정렬 픽셀 아트**(`@0x0funky`): 이미지에서 법선 정보를 계산해 자연스러운 광원을 구현했다. 픽셀 크기가 들쭉날쭉한 모조 도트 대신 격자에 정확히 정렬된 정통 픽셀 아트를 직접 출력하는 사례도 함께 선보였다. `@0x0funky`는 최근 공들여 만든 도구가 대기업 모델 업데이트 한 번에 대체되었다며 탄식했다.[^funky]
- **조명을 먼저 정하고 이어서 생성**(`@egebese`): 빛의 방향을 실시간으로 조절하며 피사체의 질감과 명암을 바꿔 보고, 마음에 드는 조명을 확정한 다음 이미지를 이어서 생성하는 데모와 코드를 공유했다.[^egebese]

![단일 야경 골목 이미지에서 추출한 깊이 맵과 법선 맵으로 구성한 3D 점군 메시 뷰어와 실시간 광원 이동 인터페이스](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/03-xikhar-3d-relight.jpg)
*단일 이미지에서 생성한 점군 3D 메시(약 29만 점, 약 58만 삼각형)에 실시간 광원을 배치해 조명을 바꾸는 데모 (출처: `@xikhar`, <https://x.com/xikhar/status/2130402094209499223>)*

## 게임 에셋, 스프라이트, 애니메이션, 패럴랙스

게임에 곧바로 넣을 2D 에셋을 만들 때는 배경이 남지 않는 깨끗한 스프라이트와 프레임마다 외형이 달라지지 않는 일관성이 꼭 필요하다. 이 분류에는 게임 실무 검증 사례가 다섯 건 있다. 2D 게임 엔진 Phaser를 만든 리처드 데이비(`@photonstorm`)의 테스트도 그중 하나다.

- **참조 사진으로 스프라이트 시트를 만드는 전용 웹앱**(`@fofrAI`): Gemini Neon과 Nano Banana 3를 묶은 웹앱 Sprite Hop의 제작 프롬프트를 공개했다. 참조 사진 한 장만 올리면 투명 4채널 RGBA 스프라이트 시트와 JSON 아틀라스[^atlas]를 만들어 주는 앱이다. 플랫포머, 아이소메트릭, 탑다운 가운데 시점을 고르고 점프 같은 행동을 지정하면 대기, 걷기, 점프 프레임이 병렬로 생성되며, 결과는 캔버스에서 바로 테스트할 수 있다.[^fofr]

![찻잔 속 소라게 사진 한 장을 입력해 4프레임 투명 RGBA 스프라이트 시트와 JSON 아틀라스를 생성하는 Sprite Hop 웹앱 화면](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/04-fofr-sprite-hop.jpg)
*참조 사진 한 장에서 플랫포머 시점의 투명 RGBA 스프라이트 시트(Idle, Walk 1, Walk 2, Jump)를 생성하고 미리 보는 Sprite Hop 데모 (출처: `@fofrAI`, <https://x.com/fofrAI/status/2130387363301879969>)*

- **게임 아트 475건 집중 테스트와 3D UV 텍스처 교체**(`@photonstorm`): 몇 주간 비공개 테스트를 진행한 리처드 데이비는 Nano Banana 3가 지금껏 본 게임 아트 제작 도구 가운데 단연 최고라고 평가했다. 연기나 유령의 반투명 가장자리까지 부드럽게 살린 투명 PNG가 나왔고, 복잡한 장면에서 동그라미 친 물체 20개를 한꺼번에 레이어로 분리하면서 가려진 배경까지 복원했다. 물건을 하나씩 덜어내 숨은 그림 찾기 배경을 만드는 작업도 해냈으며, 10880x6120 해상도의 8K 복원은 30초 안에 끝났다. 가장 놀라운 결과로 꼽은 것은 UV 텍스처[^uv-texture] 교체였다. 3D 택시 모델의 UV 텍스처 파일을 주고 경찰차로 바꿔 달라고 요청하자 지붕 부위에는 경광등을, 문 부위에는 흰색 도어를 정확히 그려 넣었다. 10개 모델 모두 텍스처가 곧바로 입혀졌고 점수는 10점 만점이었다.[^photon]
- **캐릭터 스프라이트 애니메이션과 GIF 출력**(`@vidythatte`, `@nayuengin`): 별도 후처리 없이 게임용 캐릭터 스프라이트 동작을 만든 데모에 이어, 애니메이션 GIF를 곧바로 뽑아낸 사례도 나왔다.[^sprite-gif]
- **전 레이어 투명 PNG 패럴랙스 배경**(`@davidpham_vh`): 장면의 모든 요소를 투명 PNG 레이어로 출력해 시점 이동에 따라 원근감이 살아나는 패럴랙스[^parallax] 연출을 제작했다.[^parallax-post]

## 캐릭터 제작, 표정 차분, Live2D 파츠 분리

버추얼 아바타나 일러스트를 움직이게 만들려면, 겉으로 보이지 않는 머리카락 뒤편과 옷 안쪽까지 일일이 그려 채우면서 파츠를 떼어내야 한다. 이 공정이 제작 시간의 상당 부분을 차지한다. 레이어 분해와 가려진 영역 복원 기능이 이 수작업을 크게 덜었다.

- **캐릭터 시트 한 장에서 47파츠 Live2D 리깅과 WebGL2 구동**(`@misakagogogo`): 단일 캐릭터 시트를 Nano Banana 3에 넣어 총 47개 Live2D 파츠로 분해했다. 픽셀이 딱 맞는 앞머리, 7레이어 눈동자, '아, 이, 우, 에, 오' 모음별 입 모양 5레이어, 의상과 머리카락까지 포함한 구성이다. 이어 별도 SDK 없이 직접 만든 WebGL2 스튜디오에 올려 라이브 데모를 선보였다. 물리 연산(Physics3)과 ARKit 52 실시간 얼굴 트래킹을 갖췄고, 데스크톱과 모바일에서 실시간으로 작동한다.[^misaka]

![Nano Banana 3로 47개 Live2D 파츠로 분해하기 위해 입력한 LangCore 캐릭터 정면, 측면, 후면과 4종 표정 시트](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/05-misaka-live2d-sheet.jpg)
*47개 Live2D 파츠 분해와 WebGL2 실시간 얼굴 트래킹 데모의 출발점이 된 캐릭터 시트 (출처: `@misakagogogo`, <https://x.com/misakagogogo/status/2130546112713179347>)*

- **레이어 분해 기반 캐릭터 표정 차분**(`@vexsrol`): 원본 일러스트 한 장을 레이어로 분해해 캐릭터의 얼굴형과 의상 일관성을 유지한 채 여러 표정 차분을 생성했다.[^vexsrol]
- **그림을 한 장도 새로 그리지 않은 4파츠 Live2D풍 애니메이션**(`@iibu_jp`): Gemini에 캐릭터 그림 한 장만 건네 머리카락, 얼굴, 몸통, 다리의 네 파츠로 분리했다. 머리카락에 가려진 두상과 겉옷에 가려진 허리까지 모델이 한 번에 그려 채워주었다. 그런 다음 추가 작화 없이 Claude Code로 코드를 짜서 눈 깜빡임, 머리카락 흔들림, 호흡 움직임을 입혔다.[^iibu]

## 리터칭, 8K 업스케일, 도해, 만화, 굿즈 연출

마지막 분류는 일상적인 콘텐츠 제작과 리터칭, 인쇄용 고해상도 작업에 쓰이는 일곱 건의 실무 활용이다.

- **8K 업스케일과 요소 이동 편집**(`@LexnLin`, `@ivy432hz`): 하나는 해상도를 최대 8K로 올리면서 화면 속 요소의 위치까지 정밀하게 옮기는 데모다. 다른 하나는 niji journey로 만든 1344x896 일러스트에서 액세서리만 고치며 2496x1664 해상도로 업스케일한 사례다.[^upscale]
- **Google AI Studio 5개 실무 작업 일괄 검증**(`@arsh_goyal`): 예전에는 서로 다른 도구 다섯 개를 거쳐야 했던 작업을 프롬프트 하나로 모두 처리하는 시연이다. 배경 제거(실제 투명 PNG), 객체 오려내기(원래 위치 유지), 세 개에서 여섯 개 편집 레이어 분리(배경 자동 채움), 편집 가능한 텍스트가 든 SVG 벡터화, 8K 업스케일까지 다섯 가지다.[^arsh]
- **마케팅과 콘텐츠용 실무 5대 프롬프트**(`@Dashke`): 실무 프롬프트 다섯 가지를 공유했다. 첫째는 투명 배경과 HEX 색상(`#F7931A`)을 지정한 로고 재생성이다. 둘째는 차트 스크린샷에서 주변 UI를 지우고 상단에 굵은 제목을 넣는 썸네일 변환, 셋째는 포스터의 글자만 바꾸고 나머지는 건드리지 않는 단일 수정이다. 넷째로 마스코트 캐릭터의 얼굴과 의상을 고정한 3장면 배치, 다섯째로 굵은 산세리프 흰색 글꼴과 그림자 제어를 소개했다.[^dashke]
- **공식 프롬프트 가이드의 도해화와 스타일 저장 재사용**(`@sho_ai_magic`): Google 공식 프롬프트 가이드 내용을 일본어 인포그래픽으로 정리한 뒤, 마음에 드는 그래픽 스타일을 저장해 다른 이미지에 그대로 재사용하는 기능을 시연했다. 일본어 글자 깨짐이 거의 없고 8K 출력까지 지원된다는 점을 강조했다.[^sho]

![Google 공식 프롬프트 가이드의 기본 5원칙과 7가지 신기능, 문제 해결 팁을 Nano Banana 3로 도해화한 일본어 인포그래픽](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/09-sho-infographic.jpg)
*공식 프롬프트 가이드 내용을 일본어 인포그래픽으로 생성하고 스타일을 저장해 재사용한 사례 (출처: `@sho_ai_magic`, <https://x.com/sho_ai_magic/status/2130444950265606610>)*

- **자작 일러스트와 사진 합성을 활용한 만화 제작**(`@bakutow2`): 만화가 본인이 그린 캐릭터 일러스트와 손수 찍은 풍경 사진을 합성한 뒤 다른 각도의 장면을 추가로 생성했다. 요소를 레이어별 PNG로 출력해 만화 원고에 쓸 수 있는지도 검증했다. 무료 플랜 한도 내에서도 레이어를 분리한 PNG가 나와, 만화 제작에 실용적이라고 평했다.[^bakutow]
- **1/7 시판 피규어풍 상품 사진 변환**(`@wad0427`): 업로드한 인물이나 캐릭터 이미지를 1/7 스케일 피규어로 바꾸는 프롬프트로 스튜디오 상품 사진을 생성했다. 피규어는 나무 책상 위 원형 투명 아크릴 받침대에 올렸고, 옆에는 일러스트가 인쇄된 패키지 상자를, 뒤쪽 모니터에는 Blender 3D 모델링 화면을 배치했다.[^wad]

![나무 책상 위 투명 아크릴 받침대에 올라간 1/7 스케일 캐릭터 피규어와 옆의 패키지 상자, 뒤쪽 모니터의 3D 모델링 화면을 함께 연출한 Nano Banana 3 생성 이미지](https://img.seosoyoung.eiaserinnys.me/images/nano-banana-3-use-cases/06-wad-figure.jpg)
*캐릭터 이미지를 원형 아크릴 받침대, 일러스트 패키지 상자, Blender 3D 모델링 모니터가 포함된 1/7 시판 피규어 상품 사진으로 변환한 사례 (출처: `@wad0427`, <https://x.com/wad0427/status/2130359882494992826>)*

## 가장 흥미로운 지점

이미지를 한 장 완성해 내놓는 데서 멈추지 않고, 다음 단계 소프트웨어가 읽을 입력 규격까지 직접 맞춘다. 27건을 쭉 살펴보며 가장 뜻밖에 느껴진 변화다. 투명 알파 채널을 포함한 PNG, `<g>` 그룹과 `<text>` 태그를 유지한 SVG, 픽셀 좌표가 고정된 3D UV 텍스처가 그렇다. 가려진 뒷면까지 복원한 47개 Live2D 파츠, 실시간 광원 계산에 쓰는 법선과 깊이 맵도 마찬가지다. 모두 사람이 포토샵이나 블렌더에서 몇 시간씩 분리하고 손질하던 중간 산출물이다.

그 결과 Claude Code, Codex, Gemini Neon 4 같은 코딩 에이전트와 이미지 모델이 하나의 제작 파이프라인으로 결합했다. 지금까지 생성 이미지는 완성본으로 그대로 쓰기에는 수정 여지가 적었고, 웹이나 게임 에셋으로 가져다 쓰려고 해도 단일 비트맵 한 장뿐이라 별도 분리 작업을 거쳐야 했다. Nano Banana 3가 중간 레이어와 구조화된 포맷을 직접 출력하면서 디자인, 웹 프론트엔드, 2D와 3D 게임 에셋, 버추얼 아바타 제작이 하나의 제작 흐름으로 연결되고 있다.

## 출처

StudioYebisu(`@studio_yebisu`), 2026년 12월 9일 X 게시물 (Google DeepMind Nano Banana 3 출시 직후 실전 활용 사례 27건 정리)

- 원문: <https://x.com/studio_yebisu/status/2130695015513174342>
- 인용된 공식 발표: Google DeepMind (`@GoogleDeepMind`), <https://x.com/GoogleDeepMind/status/2130347348953845824>
- 공식 블로그 상세 안내: <https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/>

[^rollout]: 제품, 국가, 요금제에 따라 제공 기능과 사용 한도는 다르다.
[^park-demo]: 코라이 카부크추오글루의 워싱턴 스퀘어 공원 데모: <https://x.com/koraykv/status/2130359160021934543>
[^voxyz]: `@Voxyz_ai`는 Google AI Pro 구독에 포함된 월 10달러 API 크레딧을 쓰면 비용 부담 없이 실험할 수 있고, Antigravity에서도 똑같이 동작한다고 덧붙였다(<https://x.com/Voxyz_ai/status/2130377748552003651>).
[^shota]: `@shota7180`의 레몬 탄산수 랜딩 페이지 제작 사례: <https://x.com/shota7180/status/2130588530330198102>
[^layton]: `@Layton_Gott`의 Liquid Glass 브라우저 UI 구현 사례: <https://x.com/Layton_Gott/status/2130424968366211390>
[^normal-map]: 3D 그래픽스에서 표면의 각 픽셀이 어느 방향을 바라보는지 색상 값으로 기록한 텍스처다. 실제 3D 모델 없이도 조명 방향에 따른 입체적인 명암을 계산할 수 있다.
[^depth-map]: 카메라에서 각 픽셀까지의 거리를 밝기 값으로 기록한 이미지다. 초점 흐림이나 시점에 따른 원근 이동을 구현하는 데 쓰인다.
[^boring]: `@boringmarketer`의 12종 인터랙티브 웹 디자인 사례: <https://x.com/boringmarketer/status/2130480842837250258>
[^cobley]: `@cobley_ben`의 레이어 SVG 데모: <https://x.com/cobley_ben/status/2130371720196321429>
[^nyapan]: `@nyapan_mohy`의 `SVG_LAYERING` API 출력 분석: <https://x.com/nyapan_mohy/status/2130346727555395975>
[^kristof]: `@kristofcreative`의 레이어 변환 데모: <https://x.com/kristofcreative/status/2130387448912081189>
[^rahul]: `@rahulbhadoriiya`의 브랜드 목업 제작 과정: <https://x.com/rahulbhadoriiya/status/2130613896532693250>
[^xikhar]: `@xikhar`의 점군 3D 메시 실시간 재조명 데모: <https://x.com/xikhar/status/2130402094209499223>
[^funky]: `@0x0funky`의 법선 광원과 격자 정렬 픽셀 아트 사례: <https://x.com/0x0funky/status/2130521876564967614>
[^egebese]: `@egebese`의 실시간 재조명 데모: <https://x.com/egebese/status/2130617190277886129>
[^atlas]: 여러 동작 프레임을 담은 스프라이트 이미지에, 각 프레임의 좌표와 크기를 적은 JSON 파일을 함께 묶은 데이터다. 게임 엔진이 바로 불러올 수 있다.
[^fofr]: `@fofrAI`의 Sprite Hop 제작 프롬프트와 데모: <https://x.com/fofrAI/status/2130387363301879969>
[^uv-texture]: 3D 모델의 겉면을 종이 전개도처럼 2D 평면으로 펼쳐 색상과 무늬를 그려 넣은 이미지 파일이다. 각 부위의 좌표가 정해져 있는데, 기존 이미지 모델은 그 위치를 어긋나게 그리기 쉬웠다.
[^photon]: `@photonstorm`(리처드 데이비)의 475건 게임 아트 테스트 보고: <https://x.com/photonstorm/status/2130348942789390559>
[^sprite-gif]: `@vidythatte`의 스프라이트 애니메이션 데모(<https://x.com/vidythatte/status/2130437227796910465>)와 `@nayuengin`의 애니메이션 GIF 출력 사례(<https://x.com/nayuengin/status/2130354254741381363>).
[^parallax]: 앞쪽 레이어는 빠르게, 먼 배경 레이어는 느리게 움직여 2D 화면에 3차원 깊이감을 만드는 연출 기법이다.
[^parallax-post]: `@davidpham_vh`의 패럴랙스 제작 사례: <https://x.com/davidpham_vh/status/2130427067355558372>
[^misaka]: `@misakagogogo`의 47파츠 Live2D 분해와 WebGL2 데모: <https://x.com/misakagogogo/status/2130546112713179347>
[^vexsrol]: `@vexsrol`의 레이어 분해 표정 차분 사례: <https://x.com/vexsrol/status/2130357166066614325>
[^iibu]: `@iibu_jp`의 4파츠 분리와 Claude Code 애니메이션 구현 사례: <https://x.com/iibu_jp/status/2130636968405148048>
[^upscale]: `@LexnLin`의 8K 업스케일과 요소 이동 데모(<https://x.com/LexnLin/status/2130350268910850398>) 및 `@ivy432hz`의 액세서리 편집과 업스케일 사례(<https://x.com/ivy432hz/status/2130356275787739198>).
[^arsh]: `@arsh_goyal`의 5개 작업 시연: <https://x.com/arsh_goyal/status/2130351310927241448>
[^dashke]: `@Dashke`의 실무 5대 프롬프트: <https://x.com/Dashke/status/2130626476395389127>
[^sho]: `@sho_ai_magic`의 인포그래픽 생성과 스타일 재사용 사례: <https://x.com/sho_ai_magic/status/2130444950265606610>
[^bakutow]: `@bakutow2`의 일러스트와 풍경 사진 합성 및 만화 응용 사례: <https://x.com/bakutow2/status/2130525357740896746>
[^wad]: `@wad0427`의 1/7 피규어 상품 사진 변환 사례: <https://x.com/wad0427/status/2130359882494992826>
