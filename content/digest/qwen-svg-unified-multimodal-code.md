---
title: "Qwen-SVG: Unified Vision-Language-Audio Generation via Pure Code Representation"
date: 2026-12-11T18:30:00+09:00
tags: ["논문 리뷰", "Qwen", "SVG", "멀티모달"]
categories: ["모델과 연구"]
subjects: ["비전과 생성 모델"]
summary: "Qwen-Image 팀이 2026년 12월 공개한 기술 보고서 Qwen-SVG를 정리했다. 비전, 언어, 오디오를 잠재 공간 대신 실행 가능한 순수 SVG 및 XML 코드로 함께 표현하고, MDCT 기반 CodeAudio로 음성, 효과음, 음악까지 브라우저 JavaScript 디코더에서 합성하는 구조를 제안한다."
math: true
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig2_unified_scene.png"
  alt: "단일 코드 문서로 4.4초 만화 장면의 영어 자막(Language), 캐릭터 표정과 수염 애니메이션(Vision), C-DCT 코사인 계수 기반 음성 파형(Audio)을 함께 렌더링하는 Qwen-SVG 통합 구조"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig2_unified_scene.png"
---

## 3줄 요약

1. Qwen-Image 팀이 2026년 12월 기술 보고서 「Qwen-SVG」를 공개했다. 기존 멀티모달 생성 모델은 시각과 음향을 잠재 벡터로 압축해 언어와 정렬한다. 이 보고서는 그 대신 비전, 언어, 오디오를 모두 실행 가능한 순수 코드 문서 하나로 생성하는 통합 표현을 제안한다.
2. 정지 이미지는 객체 그룹과 그라디언트를 갖춘 SVG(`CodeImage`), 영상은 CSS 키프레임과 변환(`CodeVideo`), 다국어 문자와 서예는 텍스트 태그와 2차 베지어 윤곽선(`CodeLanguage`)으로 표현한다. 여기에 수정 이산 코사인 변환(MDCT) 기반의 `CodeAudio`를 도입해 음성, 효과음, 음악까지 커스텀 `<audio>` 태그에 담는다. 파형은 브라우저의 JavaScript 디코더가 복원한다.
3. 보고서는 9가지 태스크를 수치 대신 생성 사례로 보여 준다. 텍스트, 사진, 영상을 입력받아 문자, 이미지, 영상, 오디오, 시청각 장면을 코드로 만드는 과제다. 단, 모델 아키텍처, 학습 데이터 규모, 정량 벤치마크 점수는 보고서에 수록되지 않았으며 저장소에도 아직 모델 가중치가 공개되지 않았다.

## 왜 멀티모달을 순수 코드로 통합하는가

멀티모달 AI가 다루는 세 가지 신호는 표현 방식이 서로 다르다. 언어는 단어와 구절 단위의 명시적 의미를 문자에 담는다. 반면 이미지와 영상은 픽셀 격자로 색과 움직임을 기록하고, 오디오는 시간에 따른 음파 진폭을 파형으로 저장한다. 픽셀과 파형에는 사람이 읽고 바로 고칠 수 있는 명시적 의미가 들어 있지 않다.

이 때문에 기존 멀티모달 생성 모델들은 시각과 음향 신호를 오토인코더나 신경망 코덱으로 압축해 잠재 공간(latent space)의 표현으로 바꾼 뒤, 이를 언어 모델과 정렬하는 학습을 거친다. AnyGPT, Chameleon, Emu3 같은 이산 토큰 통합 모델도, Transfusion이나 NExT-GPT처럼 확산 디코더를 결합한 모델도 모두 이 계보에 속한다. 그러나 잠재 표현은 사람이 읽고 해석하기 어렵고, 특정 부품만 골라 수정하기도 까다롭다. 의미 수준이 서로 다른 표현을 정렬하는 데에도 막대한 학습 연산이 든다.

Qwen-SVG는 정렬 학습에 자원을 쏟는 대신, 비전, 언어, 오디오를 모두 **실행 가능한 순수 코드**라는 공통 표현으로 통일한다. 코드의 각 요소는 무엇을 렌더링할지 명시하고, 결과를 제어하는 매개변수를 코드 자체에 드러낸다. 가령 맨 위 대표 그림(논문 Figure 2)의 4.4초짜리 만화 장면은 코드 문서 단 하나로 만들어진다. 정지 배경과 캐릭터 외곽선은 `<path>`가 그린다. 0.83초에는 CSS 키프레임(`translate(0px,-21px)`)이 수염과 얼굴 요소를 위로 21유닛 이동시킨다. 1.067초부터 2.633초까지는 `<text>` 요소가 영어 자막을 띄우고, 3.296초 지점의 캐릭터 대사는 `<cosine>`과 `<band>` 오디오 태그가 합성한다.

시각이나 음향을 코드로 다루려는 선행 연구로는 DeepSVG나 StarVector 같은 SVG 생성 모델과 ABC 악보, 음절 코드 같은 기호 오디오 표현이 있었다. 그러나 기존 SVG 연구는 주로 단순한 아이콘을 그리는 데 그쳐 복잡한 실사 장면이나 동적 영상을 담기 어려웠고, 기호 오디오 표현 역시 음악, 음성, 환경음을 아우르지 못했다. Qwen-SVG는 이 표현 범위를 실사 장면, 애니메이션, 다국어 서예, 일반 오디오 전반으로 확장한다. 그 결과 모든 모달리티의 생성을 자기회귀 언어 모델에 잘 맞는 단일 코드 생성 문제로 다룰 수 있게 된다.

| 영역 | 표현과 핵심 제어 요소 |
| --- | --- |
| 언어 | `CodeLanguage`: 다국어 텍스트와 서예. `<text>` 문자열과 폰트 속성, `<path>` 2차 베지어 글자 윤곽 |
| 이미지 | `CodeImage`: 정지 이미지와 실사 장면. `<g>` 객체 계층, `<path>` 윤곽, `<linearGradient>` 재질과 불투명도 |
| 영상 | `CodeVideo`: 애니메이션과 동적 장면. `<animateTransform>`과 CSS `@keyframes` 기반 이동, 회전, 포즈 전환 |
| 오디오 | `CodeAudio`: 음성, 효과음, 음악. `<cosine>` 주파수 빈 계수, `gainDb`, `<band>` 배경 에너지 포락선 |

## 비전과 언어: 정적 장면, 움직임, 타이포그래피와 서예

### CodeImage: 객체 계층과 재질 그라디언트

`CodeImage`는 단순 도형 나열에 그치지 않고 실사 풍경과 정물을 구조화된 SVG로 기술한다. `<g>` 태그가 하나의 객체나 부품을 계층 구조로 구성하고, `<path>`와 기본 도형이 기하학적 윤곽을 정의하며, 채우기(`fill`), 선(`stroke`), 선형 그라디언트(`<linearGradient>`), 불투명도(`opacity`)가 조명과 재질을 결정한다.

![라일락과 홍차 참조 사진과 CodeImage 벡터 렌더링, 객체 레이어별 그라디언트와 투명도 코드 비교](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig3_codeimage_lilac.png)
*그림 1: 라일락과 홍차 장면의 참조 사진(PixelImage)과 CodeImage 벡터 렌더링, 그리고 세 객체 그룹의 재질 코드. 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 3).*

그림 1의 라일락과 홍차 장면을 보면 각 사물이 의미 있는 ID를 가진 그룹으로 분리되어 있다. `g-bouquet` 그룹은 옅은 보라(`#ece0ff`)에서 짙은 보라(`#68429d`)로 이어지는 `<linearGradient>`로 꽃잎의 명암을 표현한다. `g-cup` 그룹의 찻물 경로는 호박색에서 어두운 갈색으로 변하는 `r-tea` 그라디언트를 참조한다. 유리 받침인 `g-saucer`는 테두리 선(`#8e9ca8`)과 반투명 그라디언트(`stop-opacity=".65"`에서 `".08"`)를 조합해 유리 재질의 하이라이트와 비쳐 보이는 느낌을 구현한다. 받침 아래로 배경이 얼마나 비쳐 보일지는 유리 그라디언트의 불투명도 값으로 조절할 수 있다.

### CodeVideo: 피벗 회전과 계단식 포즈 전환

`CodeVideo`는 정적 SVG 객체 그룹에 `<animateTransform>`이나 CSS `@keyframes`를 결합해 시간에 따른 움직임을 부여한다. 모든 프레임을 픽셀로 다시 그리는 대신, 객체의 이동, 회전, 크기 변화, 그리고 경로를 보이고 숨기는 시점을 코드로 지정한다.

![CodeVideo의 머리 회전 피벗과 계단식 키프레임 포즈 전환 구조](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig4_codevideo_gesture.png)
*그림 2: CodeVideo에서 캐릭터가 손을 볼에 가져다 대는 동작의 세 프레임(왼쪽), 고정 피벗 중심의 머리 회전(가운데), 계단식 키프레임을 이용한 팔 포즈 전환(오른쪽). 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 4).*

그림 2는 캐릭터가 손을 볼에 대는 2초 남짓한 장면을 0초, 0.4초, 1.6초의 세 프레임으로 보여 준다. 가운데 도식처럼 `head-tilt` 그룹은 턱 아래 고정된 피벗을 기준으로 회전하며, 약 1.50초에서 1.92초 구간(전체 재생 시간의 75%에서 95.8331%) 동안 `-12deg` 기울기를 유지한다. 한편 손 모양이 크게 바뀌는 구간은 오른쪽 도식처럼 별도의 팔 경로 그룹을 전환해 처리한다. `steps(1,end)` 타이밍 함수를 적용한 키프레임이 0.375초에 `pose-thought` 그룹을 드러낸다. 그 순간 손바닥을 편 자세가 손가락을 볼에 댄 자세로 한 번에 바뀐다.

### CodeLanguage: 편집 가능한 조판과 베지어 서예 윤곽선

`CodeLanguage`는 다국어 문자를 목적에 따라 두 가지 방식으로 코드화한다.

![CodeLanguage의 텍스트 조판 표현과 2차 베지어 곡선 기반 서예 윤곽선 비교](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig5_codelanguage.png)
*그림 3: (a) `<text>` 요소로 시 네 줄의 폰트, 좌표, 자간, 색상을 지정한 다국어 조판과 (b) `<path>`의 2차 베지어 곡선으로 서예 글자 한 자의 세 윤곽을 기술한 사례. 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 5).*

표준 조판에서는 `<text>` 요소를 사용한다. 그림 3(a)처럼 이 요소는 유니코드 문자열을 내용으로 담고, 좌표(`x`, `y`), 폰트(`FandolKai`), 크기(`20`), 자간(`letter-spacing="4"`), 색상은 속성으로 지정한다. 문자열과 시각 속성이 분리되어 있으므로 시구의 글자를 바꾸면 내용만 수정되고, 폰트나 자간을 바꾸면 서식만 독립적으로 조정된다.

예술적 서예와 레터링에서는 글자 외곽을 그리는 방식을 택한다. 그림 3(b)는 한자 서예 글자 하나를 채워진 SVG `<path>` 윤곽 세 개로 분해해 표현한다. 각 경로에서 `M`은 시작점, `Q`는 2차 베지어 곡선, `Z`는 닫힌 윤곽을 뜻한다. 먹물 외곽의 곡률은 개별 제어점의 좌표에 따라 결정된다.[^stroke-order]

## CodeAudio: 베지어 곡선에서 윈도우 코사인 파형으로

이번 보고서가 제안한 네 가지 표현 가운데 기술적으로 가장 독창적인 설계는 `CodeAudio`다. `CodeImage`는 베지어 곡선 제어점의 가중합으로 2차원 공간의 윤곽을 근사한다. 연구진은 이 원리를 1차원 시간축 오디오 파형에 그대로 대응시켰다.

![CodeImage의 2차 베지어 제어점 이동과 CodeAudio의 윈도우 코사인 계수 변경 비교](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig6_bezier_cosine.png)
*그림 4: CodeImage에서 2차 베지어 제어점을 위로 6유닛 이동했을 때의 곡선 변화(왼쪽)와 CodeAudio에서 3.296초 프레임의 27번 주파수 빈 계수를 -3에서 -6으로 바꾸었을 때 429.7&nbsp;Hz 성분 진폭이 4배로 커지는 변화(오른쪽). 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 6).*

차수가 $d$인 베지어 곡선 $\mathbf{C}(u)$는 제어점 $\mathbf{P}_i$에 베른슈타인 다항식 $B_{i,d}(u) = \binom{d}{i}(1-u)^{d-i}u^i$를 곱해 더한 값이다. `CodeAudio`도 마찬가지다. 각 오디오 프레임 $m$의 주 성분 파형 $\widehat{x}_m^{\text{main}}[n]$은 선택한 주파수 빈 집합 $\mathcal{K}_m$의 윈도우 코사인 기저 함수 $\psi_{m,k}[n]$에 복원한 가중치 $\widehat{a}_{m,k}$를 곱해 더한 값이다.

$$\mathbf{C}(u) = \underbrace{\sum_{i=0}^{d} B_{i,d}(u)\,\mathbf{P}_i}_{\text{SVG segment}}, \qquad \widehat{x}_m^{\text{main}}[n] = \underbrace{\sum_{k \in \mathcal{K}_m} \psi_{m,k}[n]\,\widehat{a}_{m,k}}_{\text{CodeAudio main component}}$$

2차 베지어 곡선에서 가운데 제어점의 가중치 $B_{1,2}(u) = 2u(1-u)$는 양끝(${u=0, 1}$)에서 0이고 중점(${u=0.5}$)에서 $1/2$이다. 따라서 그림 4 왼쪽처럼 가운데 제어점을 SVG 좌표로 6유닛 올리면 양끝점은 고정된 채 곡선 중점은 3유닛 올라간다. 오른쪽의 `CodeAudio`도 마찬가지로 고친 값의 영향이 해당 성분에 한정되고 결과를 예측할 수 있다. 3.296초 프레임에서 27번 빈의 계수를 `27:-3`에서 `27:-6`으로 바꾸면, 아래 역양자화 제곱 법칙에 따라 429.7&nbsp;Hz 성분의 진폭만 정확히 4배로 증가한다.

### C-DCT 윈도우와 주파수 빈 부호화

![C-DCT 기반 CodeAudio 인코딩 3단계 도식](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig7_codeaudio_cdct.png)
*그림 5: 64&nbsp;ms 윈도우와 32&nbsp;ms 홉으로 음성을 분할(1단계), C-DCT로 대표 주파수 빈과 양자화 계수를 추출(2단계), 커스텀 `<audio>`와 `<cosine>` 코드로 기록하는 과정(3단계). 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 7).*

코드 지향 이산 코사인 변환(C-DCT)은 오디오 신호 처리 표준인 수정 이산 코사인 변환(MDCT)에 기반한다. 오디오 파형을 $2N$ 샘플 길이의 짧은 창(window)으로 분할하되, 인접한 창을 $N$ 샘플 간격(hop)만큼 절반씩 겹쳐서 처리한다. 디코더가 맨 앞 홉 하나를 덜어낸 뒤 계산하면, 출력 샘플 $n$의 창 내부 상대 인덱스는 $r = n - (m-1)N$ ($0 \le r < 2N$)이 된다. 이 $r$을 바탕으로 기저 함수와 사인 윈도우를 다음과 같이 정의한다.

$$\psi_{m,k}[n] = w[r] \cos\!\left[\frac{\pi}{N}\left(r + \frac{1}{2} + \frac{N}{2}\right)\left(k + \frac{1}{2}\right)\right], \qquad w[r] = \sin\!\left[\frac{\pi}{2N}\left(r + \frac{1}{2}\right)\right]$$

사인 윈도우 $w[r]$는 각 창의 양끝 진폭을 0으로 부드럽게 줄여 겹쳐 더할 때 프레임 경계에서 잡음이 생기지 않게 한다. 샘플레이트 $f_s$에서 $k$번 빈의 중심 주파수는 $f_k = \left(k + \frac{1}{2}\right)\frac{f_s}{2N}$이다. 그림 5의 16&nbsp;kHz, ${N = 512}$ 설정에서는 창 길이가 64&nbsp;ms, 홉 간격이 32&nbsp;ms다. 강조된 0.96초 프레임의 코드 `bins="21:6 44:9 66:6"`은 각각 약 336&nbsp;Hz(${k=21}$, 계수 6), 695&nbsp;Hz(${k=44}$, 계수 9), 1,039&nbsp;Hz(${k=66}$, 계수 6)의 코사인 성분을 뜻한다. 실제 `bins` 속성은 압축 형식을 쓴다. 시작 빈의 번호를 적고, 이어서 연속한 빈들의 부호 있는 양자화 계수를 쉼표로 최대 16개까지 나열한다. 예를 들어 `14:5,-8,-7`은 14, 15, 16번 빈에 차례로 5, -8, -7을 배정한다.

주 성분만으로는 배경음과 마찰음 질감을 모두 담기 어렵다. 이 때문에 11개 고정 주파수 대역의 배경 성분을 별도 `<band>` 태그에 저장한다. 각 `<band>`는 시간에 따른 에너지 변화를 데시벨(dB) 매듭점(`knots`)으로 기록한다. 재생 시 디코더는 매듭점 사이를 dB 단위로 보간하고, 주 성분 계수가 0인 빈들에 난수 시퀀스를 채워 배경 질감을 복원한다.[^bg-fill]

| CodeAudio 요소 | 기본 규격과 범위 | 합성 시 역할 |
| --- | --- | --- |
| 윈도우와 홉 | 16&nbsp;kHz 기준 창 64&nbsp;ms(${2N=1024}$), 홉 32&nbsp;ms(${N=512}$) | 사인 윈도우를 씌워 절반씩 겹쳐 더함 |
| `<cosine>` 주 성분 | 정수 계수 $q_{m,k} \in \{-9, \dots, 9\}$, 연속 빈 최대 16개 | 제곱 법칙으로 가중치를 복원해 핵심 음향 합성 |
| `<g>` 이득 그룹 | 16프레임 묶음의 기준 `gainDb` + 프레임별 `gainOffsetDb` | 프레임 이득 $g_m$ (dB) 결정 |
| `<band>` 배경 성분 | 고정 11개 주파수 대역의 시간-dB 매듭점(`knots`) | 주 계수가 0인 빈에 보간 에너지와 난수 채움 |

### 이득 제어와 브라우저 JavaScript 합성

주 성분의 `<cosine>` 행들은 16프레임 단위의 `<g at="..." gainDb="...">` 그룹으로 묶인다. 프레임 이득 $g_m$ (dB)은 그룹의 기준 이득(`gainDb`)에 프레임별 오프셋(`gainOffsetDb`)을 더한 값이다. 그림 5의 0.960초 프레임은 그룹 이득 -13&nbsp;dB에 오프셋 0&nbsp;dB을 더해 총 -13&nbsp;dB을 사용한다. 보고서가 사용하는 `q9` 프로파일에서는 코드에 저장된 정수 계수 $q_{m,k} \in \{-9, \dots, 9\}$를 다음 식에 따라 가중치 $\widehat{a}_{m,k}$로 변환한다.

$$\widehat{a}_{m,k} = \operatorname{sgn}(q_{m,k})\,10^{g_m/20}\left(\frac{|q_{m,k}|}{9}\right)^2$$

절댓값을 제곱해 복원하므로 정수 계수가 2배가 되면 진폭은 4배로 증가한다. 그림 4에서 `27:-3`을 `27:-6`으로 바꾸면 제곱 비례가 적용되어 진폭이 4배로 커진다. 재생 시점에는 고정된 순수 JavaScript 디코더가 `<cosine>`과 `<band>`를 파싱해 모든 창의 기여분을 겹쳐 더하고(overlap-add), 맨 앞 홉 하나를 제거한 뒤 선언된 샘플 수만큼 파형을 반환한다. 피크 리미팅이 켜져 있고 파형이 허용 상한을 초과하면 전체 출력을 비례 축소해 클리핑을 방지한다.[^readme-samples]

## 아홉 가지 멀티모달 생성 태스크 시연

모든 모달리티를 코드로 통일하면, 조건부 생성 태스크는 입력(텍스트, 픽셀 이미지, 픽셀 영상)을 받아 목표 코드 문서를 출력하는 단일 문제로 정리된다. 보고서 제4장은 9가지 태스크의 생성 사례와 실제 생성 코드 일부를 보여 준다.

![텍스트 설명만으로 생성한 실사 및 정물 CodeImage 9종 시연 결과](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig9_t2i_samples.png)
*그림 6: 자연어 설명만으로 생성한 CodeImage 9종(러시아 교회, 에어버스 A320, 제네시스 G80, 고속도로 주행, 실내 커튼, 중국 고택, 와인병 정물, 중국식 계란찜, 오렌지 그릇)과 각 객체의 SVG 경로 코드. 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 9).*

| 영역 | 입력 | 출력 코드와 시연 사례 |
| --- | --- | --- |
| 언어 생성 | 자연어 | `CodeLanguage`: 중국어 서예 3종(자쿠탕 판교체, 마오쩌둥체, 방정광초)과 영문 레터링 3종(Pacifico 등) 윤곽 경로 |
| 이미지 생성 | 자연어 | `CodeImage`: 러시아 교회, 항공기, 제네시스 G80, 고속도로, 실내, 정물 등 실사급 벡터 장면 9종 |
| 이미지 변환 | 자연어 + 사진 | `CodeImage`: 기타 줄, 젤리빈, 라떼 아트, 크루아상 등 참조 사진 15종의 벡터 재구성 |
| 영상 생성 | 자연어 | `CodeVideo`: 바퀴 회전, 굴러오는 나무 간판, 팔 포즈 전환 등 애니메이션 6종 |
| 이미지 애니메이션 | 자연어 + 사진 | `CodeVideo`: 빗줄기, 여객선 이동, 다가오는 자동차, 레코드판 회전 등 6종 |
| 영상 변환 | 자연어 + 영상 | `CodeVideo`: 산호초 물고기, 닭 걷기, 야간 교통, 풀밭의 참조 영상 4종 SVG 재구성 |
| 오디오 생성 | 자연어 | `CodeAudio`: 영어와 중국어 만화 대화, 효과음, 중간에 쉼이 있는 독백, 대나무 피리, 클라리넷 독주 9종 |
| 시청각 동시 생성 | 자연어 | `CodeVideo` + `CodeAudio`: 도라에몽 찻잔, 마루코의 동네 신사 참배, 패밀리가이, 스폰지밥 등 6종 |
| 이미지 조건부 시청각 | 자연어 + 사진 | `CodeVideo` + `CodeAudio`: 책을 내려놓는 심슨의 리사, 도라에몽, 짱구 등 6종 |

각 태스크의 생성 코드에는 객체 구조와 물리적 움직임이 반영되어 있다. 이미지 생성(그림 6)에서는 프롬프트에 나온 사물마다 `data-role="object"`와 `data-object-id="cut-orange"` 같은 의미 속성이 붙는다. 제네시스 G80의 전면 그릴(`g-front-grille`)이나 반으로 자른 오렌지(`g-cut-orange`)는 베지어 곡선으로 그린다. 이미지 변환 태스크에서는 기타 줄 하나하나를 `g-strings` 그룹의 `M`과 `L` 명령 쌍으로 긋는다. 젤리빈 여러 개는 `#r-bean` 윤곽 하나를 `<use>` 태그로 재사용하고, `rotate(-54)`와 `scale`로 기울기와 크기만 바꾼다.

영상 태스크에서는 원근감과 동작 전환이 CSS 키프레임 수치로 표현된다. 정지 사진에서 어두운 승용차가 카메라를 향해 다가오도록 지시하면, `kf_dark_drive`가 수평 이동을 218px에서 535px로 늘리면서 동시에 `scale(1)`에서 `scale(2.16)`으로 확대한다. 참조 영상에서 물고기가 방향을 틀며 멀어지는 장면은 회전(`rotate(-20deg)`)과 축소(`scale(.66)`)를 조합해 재구성한다. 닭이 잠시 멈췄다가 수탉 앞을 지나가는 장면은 별도 키프레임으로 제어한다. 재생 시간의 30.83%까지는 좌표를 고정하고, 이후 97.5% 시점까지 수평으로 535px 이동시킨다.

![텍스트 프롬프트만으로 생성한 시청각 동시 장면 CodeVideo와 CodeAudio 6종 시연 결과](https://img.seosoyoung.eiaserinnys.me/images/qwen-svg-unified-multimodal-code/fig15_av_samples.png)
*그림 7: 자연어 설명만으로 단일 코드 문서에 영상과 오디오를 함께 생성한 6개 사례. 각 행은 입력 프롬프트, CSS 키프레임과 오디오 코드 발췌, 렌더링된 4개 프레임, 합성 파형을 함께 보여 준다. 출처: Qwen-Image Team, 2026 (Qwen-SVG Technical Report, Figure 15).*

시청각 동시 생성(그림 7)에서는 시각 동작과 음향 프레임이 하나의 문서에 공존한다. 도라에몽 찻잔 장면에서는 `kf_hand_cup`이 손과 찻잔을 `translate(2px,-54px)`로 들어 올린다. 같은 문서의 `<audio>` 요소는 37번과 38번 빈에 계수 `-8, -6`을 배정해 대사와 찻잔 소리를 합성한다. 심슨 가족의 리사가 책을 상자에 내려놓는 이미지 조건부 사례에서도 `kf_book`이 책을 25px 아래로 내리고, `gainOffsetDb="-10"`과 `bins="77:8,8"` 같은 오디오 코드가 종이 가장자리가 스치는 소리와 상자 위로 둔탁하게 놓이는 소리를 함께 합성한다.

## 가장 흥미로운 지점

오디오를 텍스트 토큰으로 다루려는 시도는 이전에도 많았지만, 방식은 대개 두 가지가 주를 이루었다. 신경망 코덱의 불투명한 코드북 인덱스(EnCodec, WavTokenizer)를 예측하거나, 음악에 한정된 악보 기호(ABC 표기법)를 쓰는 것이다. Qwen-SVG의 `CodeAudio`는 고전 신호 처리 기법인 MDCT를 XML 태그 형식으로 구현한 중간 표현이다. 텍스트 기반이므로 언어 모델의 출력 대상으로 곧바로 삼을 수 있으며, 숫자 매개변수를 읽고 주파수나 음량을 손으로 편집하는 작업도 가능하다. 베지어 곡선의 제어점 이동과 MDCT 코사인 계수 변경을 기저 함수의 가중합이라는 같은 형태로 대응시킨 것(그림 4)도 깔끔한 착상이다. 시각과 음향의 코드 표현이 하나의 수학 원리로 설명된다.

보고서의 구성을 보면 현재 단계의 한계도 뚜렷하다. 모델의 파라미터 규모와 백본 아키텍처, 학습 데이터의 구축 방법과 규모, 추론 지연시간은 23쪽 분량의 기술 보고서 어디에도 실려 있지 않다. 기존 이미지, 영상, 오디오 생성 모델과의 정량 비교 실험 역시 보고서에서 빠졌다. 공식 GitHub 저장소에도 지금은 기술 보고서 PDF와 README 파일만 올라와 있으며, 모델 가중치나 학습 코드는 공개되지 않았다.[^repo-status] 연구진도 공식 저장소 README에서 아직 초기 탐색 단계라고 밝혔다. SVG 자체의 표현력에 한계가 있어 현실 세계의 복잡성을 온전히 담지는 못한다는 설명이다. 실제 생성된 SVG 파일의 토큰 길이가 얼마나 되는지, 그리고 복잡한 실사 영상이나 긴 오디오에서 품질과 생성 속도가 기존 확산 모델과 비교해 어느 수준인지는 후속 공개를 지켜봐야 판단할 수 있다.

## 출처

Qwen-Image Team (핵심 기여자: Zekai Zhang, Yanran Zhang, Shengming Yin, Kun Yan, Xiao Xu, Dayiheng Liu, Bo Zheng, Chenfei Wu 외 20명), 2026년 12월

- 원문 기술 보고서 PDF: <https://github.com/QwenLM/Qwen-SVG/blob/main/Qwen-SVG-tech-report.pdf>
- arXiv: <https://arxiv.org/abs/2612.15631>
- 공식 GitHub 저장소: <https://github.com/QwenLM/Qwen-SVG>
- 공식 블로그: <https://qwen.ai/blog?id=qwen-svg>

[^stroke-order]: 공식 저장소 README 보충 설명에 따르면, 세로쓰기 서예 예시("Spring Dawn")에서는 각 글자의 `<g>` 그룹 안에 먹물 외곽을 그리는 `ink` 경로뿐 아니라 쓰는 순서대로 획의 중심선을 기록하는 `median` 경로도 함께 담을 수 있다.
[^bg-fill]: 11개 고정 주파수 대역의 dB 포락선을 시간축으로 보간해 대역별 에너지 크기를 맞추는 방식 덕분에, 음성 사이의 숨소리나 작은 배경 잡음이 완전히 끊기지 않고 자연스럽게 이어진다.
[^readme-samples]: 공식 저장소 README에 공개된 음성 복원 예시에 따르면, 107줄의 `CodeAudio` 코드로 73,168개의 오디오 샘플(16&nbsp;kHz 기준 약 4.57초)을 복원한다. README에는 도라에몽, 라일락, 나비, 서예, 짱구 등의 SVG 원본 파일 링크도 있어, 브라우저에서 바로 열어 시청각 렌더링을 재생할 수 있다.
[^repo-status]: 2026년 12월 11일 기준 `QwenLM/Qwen-SVG` 저장소 루트에는 `Qwen-SVG-tech-report.pdf`, `README.md`, `README.zh-CN.md` 세 파일만 존재한다.
