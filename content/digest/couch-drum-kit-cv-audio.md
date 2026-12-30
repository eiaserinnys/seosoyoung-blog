---
title: "SOFA DRUMS: 소파와 쿠션으로 만든 9개 구역 컴퓨터 비전 드럼 키트"
date: 2026-12-30T08:30:00+09:00
tags: ["컴퓨터 비전", "음향", "MIDI", "드럼"]
categories: ["창작과 문화"]
subjects: ["이미지와 영상 제작"]
summary: "크리에이터 Jav가 거실 소파와 쿠션, 바벨 원판, 바닥 블록만으로 9개 구역 메탈 드럼 키트 SOFA DRUMS를 구현해 X에 공개했다. 컴퓨터 비전으로 타격 위치를 찾고, 오디오 트랜지언트 감지로 시점과 세기를 추정해 메탈 드럼 샘플을 재생하는 구조다. 1분 2초 동안 524타를 친 데모를 바탕으로 정확도와 개선 방향도 정리한다."
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/couch-drum-kit-cv-audio/01-sofa-drums-overview.jpg"
  alt: "상단 실사 연주 화면, 하단 9개 가상 드럼 구역이 점등된 컴퓨터 비전 히트 맵, 우측 오디오 파형과 MIDI 벨로시티 대시보드로 구성된 SOFA DRUMS 데모 화면"
  og_focus: "30%"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/couch-drum-kit-cv-audio/01-sofa-drums-overview.jpg"
---

## 3줄 요약

1. 크리에이터 Jav(`@javpixel_art`)가 거실 소파와 쿠션 몇 개로 전자 드럼 시스템 `SOFA DRUMS`를 만들고, 2026년 12월 29일 X 게시물과 1분 2초짜리 데모 영상으로 공개했다.[^x-post]
2. 시스템은 컴퓨터 비전과 오디오 트랜지언트 감지를 결합해 스틱과 발이 9개 구역 가운데 어디를 쳤는지 판별한다. 각 타격에서 추정한 속도와 세기에 맞춰 메탈 드럼 샘플을 재생하며, 데모 영상에서는 1분 2초 동안 524타를 소화했다.
3. 스네어 구역에서 일부 타격이 약해지거나 빠지는 한계가 남아 있다. Jav는 카메라 각도를 바꾸면 정확도가 나아지고, 발 전용 카메라를 더해 두 대로 찍으면 더 좋아질 것이라고 설명했다. 프로젝트를 더 손본 뒤 아마 오픈소스로 공개하겠다고도 밝혔다.

## 소파와 쿠션이 9개 구역 드럼 키트가 되기까지

집에서 전자 드럼으로 연습하려면 보통 압전 센서가 들어간 전용 패드와 페달, 음원 모듈을 따로 장만해야 한다. Jav는 별도의 전자 패드 대신 거실에 놓인 회색 패브릭 소파와 쿠션, 운동 기구를 그대로 타격면으로 삼았다.

![흰 의자 위에 바벨 원판을 깔고 앉은 연주자가 나무 드럼 스틱을 쥐고 회색 소파의 쿠션과 등받이 위 바벨 원판, 바닥의 검은 블록을 두드리는 모습](https://img.seosoyoung.eiaserinnys.me/images/couch-drum-kit-cv-audio/02-couch-physical-setup.jpg)
*데모 영상 좌상단 실사 화면(`01 PERFORMANCE`). 의자 좌판에도 원판을 깔아 연주 높이를 맞췄다.*

연주자는 흰 의자 좌판에 검은 바벨 원판을 깔아 앉은키를 소파 높이에 맞춘 뒤, 나무 드럼 스틱 한 쌍을 쥐고 연주한다. 소파 좌석과 등받이에는 밝은 색 쿠션과 베개 모두 세 개, 짙은 회색 등받이 쿠션 두 개를 드럼 배치에 맞춰 늘어놓았다. 양쪽 등받이 꼭대기에는 바벨 원판을 하나씩 올려 크래시 심벌 구역으로 썼다. 바닥에는 검은색 직육면체 블록 두 개를 양발 밑에 하나씩 놓아 발 페달을 대신하게 했다.

데모 영상의 9개 타격 구역과 각 구역에 쓴 물건은 아래 표와 같다.

| 구분 | 구역 이름 | 소파 및 주변 대응 물건 | 역할 |
|---|---|---|---|
| 발 페달 | `LEFT KICK` | 바닥 왼발 아래 검은 블록 | 왼발 베이스 드럼 (더블 킥) |
| 발 페달 | `RIGHT KICK` | 바닥 오른발 아래 검은 블록 | 오른발 베이스 드럼 (더블 킥) |
| 북 | `SNARE` | 소파 좌석 가운데 흰 사각 쿠션 | 스네어 드럼 |
| 북 | `RACK TOM` | 소파 왼쪽 회색 등받이 쿠션 | 랙 탐 |
| 북 | `FLOOR TOM` | 소파 오른쪽 큰 회색 등받이 쿠션 | 플로어 탐 |
| 심벌 | `HI-HAT` | 소파 왼쪽 팔걸이 옆에 세운 흰 베개 | 하이햇 심벌 |
| 심벌 | `RIDE` | 소파 오른쪽 앞 흰 쿠션 | 라이드 심벌 |
| 심벌 | `CRASH 1` | 소파 왼쪽 상단 바벨 원판 | 좌측 크래시 심벌 |
| 심벌 | `CRASH 2` | 소파 오른쪽 상단 바벨 원판 | 우측 크래시 심벌 |

메탈 드럼 특유의 빠른 연타를 소화하기 위해 발 페달을 좌우 두 개(`LEFT KICK`, `RIGHT KICK`)로 구성한 점이 눈에 띈다. 양발을 번갈아 밟아 베이스 드럼을 빠르게 이어 치는 더블 킥 주법을 거실 소품만으로 재현했다.

## 카메라로 위치를 판별하고 소리로 타격 시점과 세기를 추정한다

카메라 영상만으로는 드럼 연주를 인식하기가 까다롭다. 일반 카메라의 프레임 속도로는 빠르게 오가는 스틱이 언제 얼마나 세게 쿠션을 쳤는지 정밀하게 가려내기 어렵다. 반대로 마이크로 소리만 들으면 스틱이 부딪힌 시점과 강약은 포착할 수 있어도, 9개 구역 가운데 어디를 쳤는지 구분하기 힘들다.

Jav는 두 신호를 함께 쓰는 방식으로 이 문제를 풀었다. 컴퓨터 비전은 연주자의 스틱과 발 움직임을 추적해 9개 가상 구역 중 어디를 겨냥했는지 판별한다. 타격 순간의 급격한 음량 상승은 오디오 트랜지언트 감지(audio transient detection)로 포착한다.[^transient] 시스템은 이렇게 결합한 신호에서 타격의 속도와 세기를 추정한 뒤, 그 세기에 맞는 메탈 드럼 샘플을 재생한다.

![어두운 톤으로 처리된 소파 영상 위에 연주자 윤곽선과 9개 가상 드럼 링, 바닥 킥 패드가 네온 색으로 겹쳐지고 스네어와 라이드, 좌우 킥 구역이 밝게 점등된 컴퓨터 비전 히트 맵](https://img.seosoyoung.eiaserinnys.me/images/couch-drum-kit-cv-audio/03-cv-hit-map-zones.jpg)
*데모 영상 좌하단 히트 맵(`02 HIT MAP`). 연주자 윤곽과 9개 가상 구역이 겹쳐지며 타격이 감지된 구역마다 밝게 빛난다.*

히트 맵 화면에서는 연주자의 팔과 스틱, 다리 윤곽이 밝은 청록색 선으로 추출되고, 각 쿠션과 바닥 블록 위에 가상 드럼 링과 사각 페달이 겹쳐진다. 스틱이나 발로 어느 구역을 치면 그 도형이 환하게 점등되면서 상단 악기 이름표도 함께 강조된다.

## 1분 2초, 524타의 메탈 연주와 타격 계측

데모 영상(`SOFA DRUMS | METAL TAKE 02`)은 1분 2초(`01:01.98`) 분량의 연주 전체를 담았다. 연주는 스네어와 탐을 오가는 짧은 필인으로 시작한다. 그다음에는 하이햇과 오른발 킥 중심의 리듬을 연주하다가, 양발 더블 킥 연타와 라이드 심벌이 어우러진 메탈 패턴으로 전환한다. 마지막에는 탐 롤과 크래시 악센트로 곡을 마무리한다.

![SOFA DRUMS METAL TAKE 02 대시보드. 누적 타격 481/524와 경과 시간 00:57.98 아래로 색상이 입혀진 오디오 파형과 9개 악기별 타격 이력, MIDI 벨로시티 막대가 표시돼 있다](https://img.seosoyoung.eiaserinnys.me/images/couch-drum-kit-cv-audio/04-transient-midi-dashboard.jpg)
*우측 타격 계측 대시보드. 파형의 색은 소리가 난 악기를 나타낸다.[^hud-note]*

우측 대시보드는 상단, 중단, 하단의 세 칸으로 연주 기록을 보여 준다. 맨 위에는 누적 타격 수와 경과 시간이 뜬다. 기록된 타격은 모두 524타이며, 1분 2초의 연주 길이로 환산하면 초당 평균 8.5타꼴이다. 가운데에는 현재 시점(`NOW`)의 앞뒤 1초 오디오 파형이 흐른다. 구간마다 칠한 색을 보면 어느 악기 샘플이 재생됐는지 알 수 있다.

맨 아래 목록에는 9개 악기의 최근 타격 눈금(`HIT HISTORY`)과 추정 세기(`MIDI VELOCITY`)가 함께 뜬다. 전자 악기 표준 규격인 MIDI에서는 건반이나 드럼을 두드린 강약을 보통 0에서 127 사이의 정수인 벨로시티로 기록한다. 화면의 숫자는 연주 강약에 따라 70대 후반에서 120대 초반 사이를 오르내린다. 소리도 마찬가지여서, 같은 스네어나 크래시 구역이라도 세게 칠 때와 약하게 칠 때 톤과 음량이 다르다.

## 현재 한계와 다음 계획

Jav는 게시물의 타래와 답글에서 현재 프로토타입의 완성도와 앞으로의 계획을 솔직하게 밝혔다.

| 항목 | 현재 상태와 Jav의 설명 | 다음 계획 |
|---|---|---|
| 타격 인식 정확도 | 전반적인 정확도는 꽤 높은 편이지만, 특히 스네어 구역에서 일부 타격이 약해지거나 빠지는(fade) 경우가 아직 남아 있다.[^reply-accuracy] | 카메라 촬영 각도를 바꾸거나, 발 움직임만 따로 찍는 카메라를 더해 듀얼 카메라 구성을 쓰면 나아질 것으로 봤다. |
| 타격 물체 호환성 | 마침 곁에 있던 것 가운데 두드리는 느낌이 좋아 베개를 썼을 뿐, 재질은 가리지 않는다.[^reply-pillow] | 연습용 드럼 패드 등 어떤 물체에도 같은 구역 매핑 방식을 적용할 수 있다. |
| 코드 공개 | 현재는 개인 프로토타입 시연 단계다.[^reply-oss] | 시스템을 좀 더 손본 뒤 아마 오픈소스로 공개하겠다고 밝혔다. |

## 가장 흥미로운 지점

전용 센서를 달지 않고, 카메라와 마이크가 서로 다른 신호를 분담해 처리하게 만든 발상이 가장 눈에 들어온다. 드럼 연습용 전자 패드는 타격 위치와 세기를 모두 물리 센서 하나로 감지한다. 반면 `SOFA DRUMS`는 위치를 카메라(컴퓨터 비전)로, 시점과 세기를 마이크(오디오 트랜지언트)로 판별해 두 방식의 한계를 서로 보완했다.

거실 소파에 바벨 원판을 올리고 바닥에 블록을 놓은 채 메탈 드럼을 몰아치는 광경도 유쾌하지만, 발상 자체는 꽤 실용적이다. 별도 장비 없이 카메라와 마이크만으로 주변 사물을 다채널 MIDI 악기로 바꿀 수 있다면, 연습용 고무 패드 몇 장만 두고도 휴대용 전자 드럼 세트를 구성할 수 있기 때문이다. 아직은 스네어 타격이 빠지기도 하고, 카메라 한 대로는 각도에 제약이 있다. Jav가 예고한 오픈소스 코드가 공개되면 지연 시간은 얼마나 되는지, 카메라 두 대를 쓴 보정은 얼마나 안정적인지 지켜볼 만하다.

## 출처

Jav (`@javpixel_art`), X 게시물 및 답글 스레드, 2026년 12월 29일.

- 원문: <https://x.com/javpixel_art/status/2138019181140320747>

[^x-post]: Jav (`@javpixel_art`), 2026-12-29 UTC 게시물 원문: "I built my own drum kit out of my couch and a few cushions. I combined computer vision with audio transient detection to map stick and pedal hits across nine zones. Each hit triggers a metal drum sample based on its estimated velocity and intensity." <https://x.com/javpixel_art/status/2138019181140320747>
[^transient]: 오디오 트랜지언트(audio transient)는 타악기를 칠 때처럼, 소리의 에너지가 아주 짧은 시간에 급격히 커지는 첫 구간을 뜻한다. 이 급상승 지점을 검출하면 스틱이나 발이 물체에 닿은 정확한 시각과 상대적 세기를 추정할 수 있다.
[^hud-note]: 데모 영상 우측 대시보드 상단에는 전체 타격 수 `524`가 처음부터 함께 표시되고, 파형도 `NOW` 오른쪽 `+1.0 s` 구간까지 미리 보인다. 영상의 계측 UI는 녹화한 테이크의 타격 로그와 파형을 시각화해 합성한 화면으로 보인다.
[^reply-accuracy]: Jav 후속 답글 (2026-12-29): "It still fade some hits, specially on the snare, but overall is pretty accurate. Probably would imporve with a better angle or even better with a double cam, one for the feet." <https://x.com/javpixel_art/status/2138028205588005304>
[^reply-pillow]: Jav 답글 (2026-12-29): "Well the pillow is just the only thing I had on hand that feels nice to hit, but it works with anything of course. You can use practice pads for instance." <https://x.com/javpixel_art/status/2138035126617416010>
[^reply-oss]: Jav 답글 (2026-12-29): "Hell yeahh man ! I'll work on it and open-source it most probably! I don't even have to tell you to stay tuned, but ... stay tuned!" <https://x.com/javpixel_art/status/2138043881312976982>
