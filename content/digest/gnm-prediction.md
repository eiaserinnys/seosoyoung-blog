---
title: "GNM Prediction: Open-Source 3D Head Inference, Fitting, and OpenXR Animation"
date: 2026-12-19T13:20:00+09:00
tags: ["오픈소스", "Google", "컴퓨터 비전", "3D 재구성", "OpenXR"]
categories: ["모델과 연구"]
subjects: ["비전과 생성 모델"]
summary: "구글이 GNM Prediction(v4.0)을 Apache 2.0으로 공개했다. 파라메트릭 3D 머리 모델 GNM Head용 인식 스택의 첫 배포판이다. 일반 사진이나 단안 영상에서 729개 랜드마크 예측부터 3D 메시 추정, JAX 다단계 피팅, 68개 OpenXR 블렌드셰이프 변환까지 로컬에서 처리한다."
math: false
sidenotes: true
ShowToc: true
TocOpen: false
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/gnm-prediction/teaser.png"
  alt: "입력 영상의 729개 2D 랜드마크 예측부터 3D GNM Head 메시 피팅, OpenXR 3D 아바타 구동까지 이어지는 GNM Prediction 네 단계 결과 비교"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/gnm-prediction/teaser.png"
---

## 3줄 요약

1. 구글 디지털 휴먼 팀이 2026년 12월 17일 **GNM Prediction** v4.0을 Apache 2.0 라이선스의 오픈소스로 공개했다. 파라메트릭 3D 머리 모델 GNM Head용 인식 스택의 첫 배포판이다.
2. 일반 사진이나 단안 영상을 넣으면 네 단계 모듈이 로컬에서 차례로 작동한다. 729개 2D 랜드마크 예측(GLR), 단일 패스 3D 메시 추정(GMR), JAX 기반 다단계 최적화(Fitter), 68개 표준 OpenXR 블렌드셰이프 변환(OpenXR Mapper) 순이다.
3. 학습에는 동의받은 스튜디오 촬영 데이터와 합성 데이터만 썼다. 모든 LiteRT(TFLite) 체크포인트는 Hugging Face와 Kaggle에, 대화형 Colab 데모는 GitHub에 공개돼 있어 상업용 XR 아바타와 게임, VFX 파이프라인에 바로 연결할 수 있다.

## GNM 생태계에서 인식 스택이 맡는 역할

구글이 2026년 7월에 처음 공개한 [GNM Head](/digest/gnm-generative-anthropometric-model/)는 대규모 3D 스캔 데이터로 학습한 파라메트릭 통계 머리 모델이다.[^gnm-head-report] 피부와 두개골 형상뿐 아니라 안구, 위아래 치아와 잇몸, 혀까지 총 17,821개 정점으로 표현하며, 정체성(253차원), 표정(383차원), 목과 두 눈의 관절 회전(4×3), 전역 이동(3차원)을 서로 독립된 파라미터로 제어한다. 2026년 12월에 배포된 v4.0은 UDIM 레이아웃도 지원한다. 피부와 구강, 안구를 1001번부터 1007번까지의 텍스처 타일로 분리하는 방식이며, API가 실행 중에 계산한다.

기존 3D 모피어블 모델(3DMM)인 FLAME과 비교하면 GNM Head는 입과 치아, 혀의 표현력이 두드러진다. 구글 디지털 휴먼 팀의 크리스 오프너(Chris Offner)는 X 발표 스레드에서 학습에 쓰지 않은 3D 스캔을 복원해 비교한 그림을 제시하며, 입을 크게 벌리거나 비대칭 표정을 지을 때 FLAME에서 나타나는 얼굴 아랫부분의 오차를 GNM이 대폭 줄였다고 설명했다.

앞선 7월에 공개된 것이 3D 머리 형상을 숫자로 표현하는 모델 본체(`gnm.shape`)였다면, 이번 **GNM Prediction**(`gnm.prediction`)은 일반 RGB 사진이나 단안 영상에서 그 파라미터를 직접 추정해 내는 인식 스택의 첫 오픈소스 배포판이다. 전체 코드와 모델 가중치는 비상업 연구와 상업적 이용을 모두 허용하는 Apache 2.0 라이선스로 공개됐다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 272" role="img" aria-label="GNM Prediction 네 단계 파이프라인: 입력 미디어에서 GLR과 GMR을 거쳐 JAX Fitter와 OpenXR 변환으로 이어지는 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-d" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-d" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="272" fill="var(--bg-2)"/>
  <rect x="12" y="88" width="112" height="96" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="24" y="118" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">입력 미디어</text>
  <text x="24" y="142" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">RGB 사진</text>
  <text x="24" y="164" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">단안 영상</text>
  <path d="M 124 124 L 136 124 L 136 72 L 147 72" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-d)"/>
  <path d="M 124 148 L 136 148 L 136 200 L 147 200" fill="none" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-d)"/>
  <rect x="150" y="20" width="198" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="162" y="46" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1. GLR (2D 랜드마크)</text>
  <text x="162" y="68" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">448x448 ROI 입력</text>
  <text x="162" y="88" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">729점 (얼굴 663, 혀 66)</text>
  <text x="162" y="108" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">ViT-L / Edge-XXS</text>
  <rect x="150" y="148" width="198" height="104" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="162" y="174" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2. GMR (3D 초기 추정)</text>
  <text x="162" y="196" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">252x252 ROI 입력</text>
  <text x="162" y="216" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">정체성 253, 표정 383</text>
  <text x="162" y="236" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">ViT-L (단일 패스)</text>
  <path d="M 348 72 L 360 72 L 360 124 L 371 124" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d)"/>
  <path d="M 348 200 L 360 200 L 360 148 L 371 148" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d)"/>
  <rect x="374" y="64" width="152" height="144" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="386" y="92" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">3. JAX Fitter</text>
  <text x="386" y="116" font-family="var(--sans)" font-size="13" fill="var(--ink)">PnP 정렬, 초점 추정</text>
  <text x="386" y="138" font-family="var(--sans)" font-size="13" fill="var(--ink)">해부학과 충돌 제약</text>
  <text x="386" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">공유 정체성 보정</text>
  <text x="386" y="184" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">시간 평활화 최적화</text>
  <line x1="526" y1="136" x2="549" y2="136" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d)"/>
  <rect x="552" y="64" width="156" height="144" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="564" y="92" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">4. OpenXR 변환</text>
  <text x="564" y="116" font-family="var(--mono)" font-size="13" fill="var(--ink-2)">MLP (2.58 MiB)</text>
  <text x="564" y="138" font-family="var(--sans)" font-size="13" fill="var(--ink)">68개 블렌드셰이프</text>
  <text x="564" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">얼굴 63, 혀 5</text>
  <text x="564" y="184" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">시선 8채널 별도 계산</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 564" role="img" aria-label="GNM Prediction 네 단계 파이프라인 모바일 도식" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="564" fill="var(--bg-2)"/>
  <rect x="16" y="14" width="318" height="64" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">입력 미디어</text>
  <text x="30" y="64" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">RGB 사진 또는 단안 영상</text>
  <line x1="175" y1="78" x2="175" y2="97" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="100" width="318" height="96" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="128" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. GLR (2D 랜드마크)</text>
  <text x="30" y="154" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">448x448 ROI, 729점과 불확실성</text>
  <text x="30" y="178" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">ViT-Large / Edge-XXS</text>
  <line x1="175" y1="196" x2="175" y2="215" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-m)"/>
  <rect x="16" y="218" width="318" height="96" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="246" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. GMR (3D 초기 추정)</text>
  <text x="30" y="272" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">252x252 ROI, 정체성 253, 표정 383</text>
  <text x="30" y="296" font-family="var(--mono)" font-size="15" fill="var(--ink-2)">ViT-Large 단일 패스</text>
  <line x1="175" y1="314" x2="175" y2="333" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="336" width="318" height="96" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="30" y="364" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. JAX Fitter (다단계 최적화)</text>
  <text x="30" y="390" font-family="var(--sans)" font-size="15" fill="var(--ink)">PnP 정렬, 초점 추정, 해부학 제약</text>
  <text x="30" y="414" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">공유 정체성 보정과 시간 평활화</text>
  <line x1="175" y1="432" x2="175" y2="451" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m)"/>
  <rect x="16" y="454" width="318" height="96" rx="2" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="482" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">4. OpenXR 변환 (MLP 2.58 MiB)</text>
  <text x="30" y="508" font-family="var(--sans)" font-size="15" fill="var(--ink)">68개 블렌드셰이프 (얼굴 63, 혀 5)</text>
  <text x="30" y="532" font-family="var(--sans)" font-size="15" fill="var(--ink-2)">시선 8채널은 안구 관절에서 별도 계산</text>
</svg>
<figcaption>GNM Prediction의 네 단계 모듈형 파이프라인. GLR과 GMR이 입력에서 2D 랜드마크와 3D 초기값을 각각 추출하면, JAX Fitter가 이를 정밀하게 최적화한다. OpenXR Mapper는 그 결과를 실시간 아바타용 블렌드셰이프로 변환한다.</figcaption>
</figure>

## 네 단계 파이프라인과 공개 모델 사양

GNM Prediction은 네 개의 독립 모듈로 구성되며, 각 추론 모델은 LiteRT(TFLite) fp32 체크포인트로 배포된다. 첫 호출 시 HTTP 미러(기본값)나 Hugging Face, Kaggle에서 가중치를 자동 내려받아 로컬 캐시(`~/.cache/gnm/prediction/`)에 저장한다.

| 모델 | 프리셋 | 백본 구조 | 입력 | 형식과 용량 | 출력 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **GLR** | `vit_large` | ViT-L (TIPSv2 사전학습) | 448×448 ROI | TFLite fp32 (약 1.59 GB) | 729개 2D 좌표, 점별 분산 |
| **GLR** | `edge_xxs` | ViT Edge XXS (처음부터 학습) | 448×448 ROI | TFLite fp32 (약 33 MB) | 729개 2D 좌표, 점별 분산 |
| **GMR** | `vit_large` | ViT-L (TIPSv2) + 교차 어텐션 디코더 | 252×252 ROI | TFLite fp32 (약 1.87 GB) | 정체성 253, 표정 383, 회전 4×3×3, 이동 3 |
| **OpenXR Mapper** | v4.0 | 다층 퍼셉트론(MLP) | 383차원 표정 벡터 | TFLite fp32 (2.58 MiB) | 68개 OpenXR 블렌드셰이프 |

### 1단계: GLR (GNM Landmarks Regressor)

GLR은 얼굴 영역을 잘라낸 이미지(ROI)에서 729개의 조밀한 2D 랜드마크를 예측한다. 이 가운데 663개는 얼굴 표면, 66개는 입안의 혀 좌표에 해당한다. 모델에 딸린 `metadata.json`에는 GNM v4.0 정점 인덱스와 637개 연결 간선이 기록돼 있다.

GLR은 좌표와 함께 점마다 픽셀 공간의 등방성 분산(불확실성)을 출력한다. 덕분에 가려지거나 흐릿한 부위는 랜드마크 가중치를 낮춰 쓸 수 있다. 영상에서는 ROI 트래커가 이 불확실성을 기준으로 동작한다. 매 프레임 얼굴 검출기를 다시 실행하지 않아도 궤적이 안정적으로 유지된다. 일반 인물 사진에는 `IterativeDetector`를, 작거나 흐릿한 얼굴에는 `SlidingWindowDetector`를 기본 검출기로 쓸 수 있으며, 외부 검출기의 박스를 그대로 넘겨도 된다.

### 2단계: GMR (GNM Mesh Regressor)

GMR은 얼굴에 바짝 맞춰 자른 이미지 한 장을 받아, 순전파 한 번으로 GNM Head v4.0의 전체 3D 파라미터를 추정한다. 교차 어텐션 디코더에는 항목마다 전용 토큰이 있어, 정체성과 표정, 관절 네 개의 회전 행렬, 카메라 공간의 3D 이동 벡터(미터 단위)를 각각 출력한다.

기본 서빙 시그니처인 `inference`는 이미지 하나만으로 추론하고, `inference_with_camera_to_image`는 ROI 픽셀 공간의 3×3 핀홀 카메라 내부 행렬을 추가로 받는다. 단일 패스만으로도 대략적인 3D 얼굴을 빠르게 얻을 수 있지만, 공식 문서는 GMR 출력을 Fitter의 초기값으로 쓰는 구성을 권장한다.

### 3단계: JAX 기반 다단계 Fitter (`FirstOrderFitter`)

Fitter는 GMR이 낸 초기 3D 추정값을 GLR의 729개 2D 랜드마크에 맞춰 정밀하게 보정하는 JAX 최적화 라이브러리다. 먼저 `GNMPnPInitializer`가 2D-3D 대응점으로 강체 자세를 맞춘다(PnP 정렬). 그다음 랜드마크 재투영 오차에 파라미터 사전 확률, 해부학적 제약, 충돌 페널티, 시간 평활화 손실을 더해 최적화한다. 캘리브레이션하지 않은 카메라로 찍은 사진에서는 초점 거리 같은 카메라 내부 파라미터도 추정한다.

Fitter는 입력이 사진 한 장인지, 같은 사람의 여러 사진인지, 영상인지에 따라 정체성 공유와 시간 평활화 설정을 달리 적용한다.

| 시나리오 | 프리셋 함수 | 파라미터 공유와 최적화 방식 |
| :--- | :--- | :--- |
| `SINGLE_PERSON_IMAGE` | `single_image_preset()` | 단일 인물, 단일 프레임 (Adam 2,000스텝) |
| `SINGLE_PERSON_IMAGES` | `same_person_preset()` | 동일 인물의 여러 사진에서 정체성을 공유하고 표정과 자세는 사진마다 추정 |
| `INDEPENDENT_IMAGES` | `independent_images_preset()` | 서로 다른 인물 배치 처리 (강체 정렬 200스텝 후 개별 정밀 피팅 1,800스텝) |
| `SINGLE_PERSON_VIDEO` | `video_preset()` | 2단계 영상 피팅 (키프레임 캘리브레이션 후 겹치는 청크 단위 시간 평활화) |

영상 프리셋(`video_preset`)은 긴 영상을 메모리 부담 없이 일관되게 처리하도록 두 단계로 동작한다. 첫 번째 `calibration` 단계에서는 영상 전체에서 최대 100개 키프레임을 균등 추출해 시간 평활화 손실을 끈 채 2,000스텝 동안 공유 정체성과 카메라 초점 거리를 맞춘다. 이어지는 `temporal_fitting` 단계에서는 정체성과 초점 거리를 고정하고, 65프레임 청크를 1프레임씩 겹쳐 가며(`overlap=1`, `freeze_overlap=True`) 차례로 최적화한다. 표정, 자세, 이동의 변화량과 정점 속도, 가속도까지 다섯 가지 시간 평활화 항으로 프레임 떨림을 줄인다.

### 4단계: OpenXR Mapper (`OpenXRConversion`)

GNM Head의 표정은 383차원 PCA 계수라 Unity나 Unreal Engine, Blender, Android XR 같은 실시간 3D 도구에 곧바로 연결하기 어렵다. `OpenXRConversion`은 경량 MLP로 이 계수를 Khronos OpenXR 표준(`XR_ANDROID_face_tracking`)의 68개 블렌드셰이프로 변환한다. 얼굴이 63개, 혀가 5개이며 값은 0부터 1까지다. 반대 방향(`openxr_to_pca`)도 `HEAD`와 `OPENXR_HEAD` 기저 간 정규화 최소제곱 투영으로 지원한다.

시선용 `eyes_look_*` 8개 채널은 MLP가 항상 `0.0`으로 마스킹해 출력한다. 시선까지 구동하려면 피팅으로 얻은 좌우 안구 관절 회전값을 `pca_to_openxr`에 함께 넘겨 `EyeLookConverter`가 그 채널을 채우게 해야 한다. 영상에는 상태를 유지하는 프레임 단위 후처리기 세 종(`SelectiveSmoothingPostprocessor`, `TonguePostprocessor`, `EyeWinkPostprocessor`)을 선택 적용해 턱 움직임과 눈 깜박임, 혀 움직임을 안정화한다.

## 정량 평가, 공정성 검증과 추론 속도

구글은 세 추론 모델 카드에서 같은 다중 시점 스튜디오 평가 세트를 기준으로 정량 성능과 인구통계별 공정성 수치를 공개했다. 평가 세트는 149명을 촬영한 영상 시퀀스 7,282개(52,283프레임)다. 성별(여성 75명, 남성 74명)과 연령대, 인종, 몽크 피부톤 척도(MST 1에서 10)로 층화했다. 연령대는 13세에서 19세, 20세에서 35세, 36세에서 55세, 56세 이상의 네 구간이고, 인종은 8개 범주다.[^eval-gt]

| 모델 | 평가지표 | 성별 (여성 vs 남성) | 인종×성별 (16그룹) | 연령×성별 (8그룹) | 피부톤 (MST 1-10) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GLR-Small** (`edge_xxs`) | 2D 평균 점 오차 (MPPE) | 평균 2.36 vs 2.40 px | 평균 2.16-2.78 px | 평균 2.26-2.66 px | 평균 2.25-2.87 px |
| **GLR-Large** (`vit_large`) | 2D 평균 점 오차 (MPPE) | 평균 1.79 vs 1.81 px | 평균 1.64-2.05 px | 평균 1.73-2.08 px | 평균 1.74-2.19 px |
| **GMR Head** (`vit_large`) | 2D 평균 점 오차 (MPPE) | 평균 6.72 vs 6.81 px | 중앙값 5.91-7.03 px | 중앙값 6.32-7.61 px | 중앙값 6.07-7.24 px |
| **OpenXR Mapper** | 전체 정점 3D RMSE | 평균 1.38 vs 1.47 mm | 중앙값 0.96-1.35 mm | 중앙값 1.06-1.31 mm | 중앙값 1.00-1.34 mm |

GMR Head의 3D 복원 오차를 같은 52,283프레임에서 재면, 루트 정렬 평균 정점 오차(MPVE)는 6.00 mm, 중립 자세 MPVE는 3.06 mm다. OpenXR Mapper는 17,821개 정점 전체에서 PCA 원본 메시와 OpenXR 변환 메시를 비교했다. 오차는 평균 1.442 mm, 중앙값 1.156 mm였고, 피부톤 단계가 올라갈수록 오차가 계속 커지는 경향은 나타나지 않았다.

OpenXR Mapper의 CPU 실행 속도 벤치마크도 공개됐다. AMD EPYC 7B13 프로세서에서 C++ LiteRT(XNNPACK CPU 델리게이트)로 워밍업 100회 이상과 측정 2,000회를 반복한 결과다.

| CPU 스레드 수 | 중앙 지연 시간 (ms) | 평균 지연 시간 (ms) | P95 지연 시간 (ms) | 처리량 (FPS) |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 0.058 | 0.060 | 0.069 | 17,241 |
| 4 | 0.046 | 0.051 | 0.060 | 21,739 |
| 16 | 0.051 | 0.058 | 0.074 | 19,608 |
| 32 | 0.184 | 0.202 | 0.311 | 5,435 |
| 64 | 0.356 | 0.385 | 0.500 | 2,809 |

표에서 보듯 4스레드일 때 지연 시간이 가장 짧고 처리량이 가장 높다. 경량 MLP 특성상 32스레드 이상에서는 연산 이득보다 스레드 동기화 비용이 훨씬 커져 속도가 급감하므로, 모델 카드는 1에서 4스레드 구성을 권장한다.

## 스타일화 캐릭터 일반화, 데이터 출처와 제약

GNM Head는 실제 사람 얼굴을 대상으로 만든 통계 모델이다. 그런데 프로젝트 페이지와 발표 스레드에는 청동이나 테라코타 흉상, 2D 일러스트, 3D 애니메이션 캐릭터처럼 학습 분포와 다른 인간형 얼굴(OOD)에도 메시가 실용적인 수준으로 맞춰지는 사례가 소개돼 있다. 크리스 오프너는 스타일화된 캐릭터에도 쓸 수 있느냐는 질문에 "실제 사람 얼굴에 맞춰 설계됐지만 합리적인 범위 내에서는 스타일화 캐릭터에도 시도해 볼 수 있다"고 답했다.

![3D 애니메이션 캐릭터 얼굴에 GNM Head 메시를 피팅한 결과](https://img.seosoyoung.eiaserinnys.me/images/gnm-prediction/ood-cartoon-3d.jpg)
*스타일화된 3D 캐릭터 얼굴에 GNM Prediction을 적용한 결과. 입 안쪽 치아와 혀까지 3D 메시가 맞춰진다. 출처: Google GNM Prediction 프로젝트 페이지 (Apache 2.0)*

![2D 일러스트 인물 얼굴에 GNM Head 메시를 피팅한 결과](https://img.seosoyoung.eiaserinnys.me/images/gnm-prediction/ood-cartoon-2d.jpg)
*2D 일러스트 초상화에 GNM Head 메시를 피팅한 예시. 출처: Google GNM Prediction 프로젝트 페이지 (Apache 2.0)*

데이터 출처와 프라이버시 원칙은 리포지터리와 모델 카드에 명시돼 있다. 학습과 랜드마크 생성에는 동의받은 참여자의 다중 시점 스튜디오 촬영과 실사급 합성 머리 렌더링만 썼고, 동의 없는 데이터는 배제했다. GLR, GMR, OpenXR Mapper는 모두 멤버십 추론 공격(MIA) 평가에서 학습 데이터를 암기할 위험이 낮은 것으로 확인됐다.

모델 카드와 리포지터리 문서에는 지원하지 않는 용도와 실행 환경 제약도 명시돼 있다.

- **적용 제외 용도:** 다수 인원이 섞인 무편집 군중 장면의 검출, 생체 인식 기반 개인 식별과 감시, 임상 진단이나 안면 마비 평가 같은 의료 목적은 지원하지 않는다.
- **인구통계 범주의 한계:** 공정성 평가는 컴퓨터 비전 문헌의 관행적 성별과 인종 범주를 따랐으며, 모든 성 정체성 스펙트럼이나 전 지구적 다양성을 완전히 대표하지는 못한다고 모델 카드에 명시돼 있다.
- **실행 환경과 문서 상태:** Python 3.12 이상에서 로컬로 실행되며 3.12와 3.13에서 검증했다. CI는 Linux, macOS, Windows를 지원한다. Mitsuba CPU 렌더링에는 LLVM이, 영상 예제 실행에는 `ffmpeg`가 필요하다. GNM Prediction 전용 기술 보고서는 아직 "Coming Soon" 상태다.

## 가장 흥미로운 지점

구글은 연구실 데모 체크포인트 하나만 공개하는 데 그치지 않고, 실제 제작 파이프라인에 바로 연결할 구성을 한 세트로 구현해 내놓았다. 랜드마크 모델은 1.59 GB ViT-Large와 33 MB Edge-XXS 경량판을 모두 제공한다. 긴 영상은 최대 100개 키프레임으로 캘리브레이션한 뒤 65프레임 겹침 청크로 처리해, 정체성을 일관되게 유지하면서 메모리 제약도 해결했다.

특히 2.58 MiB OpenXR 변환기를 포함한 구성이 실무에서 쓰기 좋다. 3DMM 연구 성과는 대부분 자체 PCA 계수 형식을 써서 Unity나 Unreal 같은 실시간 3D 도구에 연동하기 번거로웠다. 구글은 이 계수를 표준 68채널 OpenXR 블렌드셰이프로 바꾸는 변환기를 내놓았다. 시선 8채널은 MLP와 따로 안구 관절 회전값에서 채우도록 API까지 갖췄다. 상업적으로 자유롭게 쓸 수 있는 Apache 2.0 라이선스를 택했으니, GNM Prediction은 단안 카메라 기반 페이셜 캡처와 XR 아바타 도구 생태계의 기본 구성 요소가 될 여지가 크다.

## 출처

Google Digital Humans Team, *GNM Prediction (v4.0)*, 2026년 12월 17일 공개 (Apache License 2.0).

- 발표 스레드 (Chris Offner): <https://x.com/chrisoffner3d/status/2133642994612072650>
- 공식 프로젝트 페이지: <https://google.github.io/GNM/prediction/>
- GitHub 리포지터리: <https://github.com/google/GNM>
- 모델 카드: [GLR v4](https://huggingface.co/google/glr-v4), [GMR v4](https://huggingface.co/google/gmr-v4), [OpenXR Expression Mapper v4](https://huggingface.co/google/gnm-expression-mapper-v4), [GNM Head v4](https://huggingface.co/google/gnm-v4)
- GNM Head 기술 보고서 (arXiv:2607.23687): <https://arxiv.org/abs/2607.23687>

커버 이미지와 본문의 2D, 3D 스타일화 캐릭터 피팅 이미지는 Google GNM 리포지터리와 공식 프로젝트 페이지의 배포 에셋(Apache 2.0)에서 가져왔다.

[^gnm-head-report]: Ploumpis et al., *GNM Head: A Generative aNthropometric Model of the human head* (arXiv:2607.23687, 2026년 7월 28일 공개).
[^eval-gt]: GLR과 GMR의 오차는 7,282개 영상 시퀀스(52,283프레임)에서 다중 시점 스튜디오 촬영으로 복원한 3D 정답 좌표를 2D로 투영해 쟀다. OpenXR Mapper의 오차는 같은 149명의 91개 표정 단계에서 추출해 학습에 쓰지 않은 샘플 7,282개의 3D 메시 정점을 직접 비교해 구했다.
