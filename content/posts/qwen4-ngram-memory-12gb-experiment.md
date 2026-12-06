---
title: "집 PC 12GB GPU에서 35B 모델의 n-gram 기억을 해부하고 고쳐 써 보았습니다"
date: 2026-12-06T21:30:00+09:00
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
tags: ["Qwen", "로컬 LLM", "아키텍처", "메모리", "양자화"]
summary: "RTX 3080 Ti 12GB 한 장으로 4비트 양자화 Qwen4-35B-A3B의 n-gram 조회 표 144행과 끝 4개 층 공유 전문가 행렬을 65스텝(약 62분) 학습해 비공개 지식 12건 중 11건이 채점을 통과하게 만들고, 2,592바이트만 복원해 27.6ms 만에 3건을 골라 지웠습니다. 공개 패치 역산부터 12GB 역전파 구현, 그리고 지식과 추론의 분리가 절반만 성립한 한계까지 단계별로 정리했습니다."
sidenotes: true
cover:
  image: "https://img.seosoyoung.eiaserinnys.me/images/qwen4-ngram-memory-12gb-experiment/01-cover.png"
  alt: "치비 서소영이 수많은 작은 서랍이 모인 약재 서랍장 앞에서 하늘색 서랍 하나를 열고, 핀셋으로 하늘색 색인 쪽지 한 장을 집어 올려 가까이 들여다보는 모습"
images:
  - "https://img.seosoyoung.eiaserinnys.me/images/qwen4-ngram-memory-12gb-experiment/01-cover.png"
---

집 PC에 꽂힌 RTX 3080 Ti(VRAM 12GB) 한 장으로 35B 매개변수 언어 모델에 인터넷에 없는 비공개 지식 12건을 직접 심어 보았습니다[^cover-credit]. `Qwen4-35B-A3B` 모델 안에는 연속된 토큰 세 개를 열쇠 삼아 벡터를 꺼내 오는 거대한 조회 표(n-gram 표)가 들어 있습니다. 프롬프트에 문서를 넣지도 모델 전체를 다시 학습하지도 않고, 이 표의 144행과 모든 입력이 지나가는 마지막 4개 층의 공유 전문가 행렬 4장(이하 꼬리)만 고쳐서 지식을 넣고 빼 보았습니다[^env].

4비트로 양자화한 모델 사본에서 먼저 표만 30스텝(약 27분) 학습하고, 이어서 표와 꼬리를 함께 35스텝(약 35분) 더 학습했습니다(합계 65스텝, 약 62분). 학습 전에는 12건 중 하나도 답하지 못하던 모델이 학습 뒤 11건에서 채점을 통과했습니다. 10건은 주입한 정답 문장을 거의 그대로 말했고, 1건(8번 항목)은 세부 항목 일부가 틀린 채 정규식만 통과했습니다. 여기서 쓴 직접 질문 12개는 학습 문장과 똑같은 질문입니다. 일반화 성능은 학습에 쓰지 않은 바꿔 말함 24문항으로 따로 쟀습니다.

삭제 속도도 직접 재어 보았습니다. 12건 중 3건에 배정된 표 36행(2,592바이트)만 원본 바이트로 덮어쓰는 데 디스크 입출력 기준 27.6밀리초가 걸렸습니다. 서버를 다시 띄워 78문항을 다시 측정하자 지운 3건은 3/3에서 0/3으로 사라졌고, 남겨 둔 9건은 삭제 전과 똑같이 8/9를 유지했습니다[^remove-check].

| 실험 구성 | 직접 질문 (/12) | 미학습 바꿔 말함 (/24) | 키 없는 질문 (/12) |
|---|---:|---:|---:|
| 원본 기준선 | 0 | 0 | 0 |
| 표만 30스텝 (1차 학습) | 0 | 0 | 0 |
| 표 30스텝 뒤 표와 꼬리 35스텝 (2차 학습) | 11 (10 완전, 1 부분) | 2 (실질 1)[^fp-note] | 0 |
| 3건 선택 삭제 (36행 복원) | 8 (삭제 0/3, 유지 8/9) | 1 | 0 |
| 꼬리만 남김 (표 변경분 제거) | 1 | 1 | 0 |

다섯 구성 모두 짧은 정답형 일반 상식과 코딩 30문항은 30/30, 평균 생성 속도는 초당 49.4토큰에서 50.6토큰을 유지했습니다[^sample-limit].

이 표를 줄마다 다시 읽으면 이 기억의 성격이 두 가지로 드러납니다.

첫째, 표만 30스텝 학습한 1차 모델은 12건 중 하나도 외우지 못했습니다(0/12). 꼬리 4장까지 함께 35스텝 더 학습하자 11/12로 올랐고, 반대로 2차 모델에서 꼬리 4장만 남기고 표의 변경분을 0으로 지우자 1/12로 급락했습니다. 그렇다고 꼬리가 단순 해독기만은 아니었습니다. 표를 끈 상태에서도 정답 문장의 손실이 원본 `2.980`에서 `0.640`까지 내려가 있었습니다. 표의 행은 어느 지식을 꺼낼지 결정하는 열쇠 노릇을 하고, 꼬리는 답의 상당 부분을 함께 기억하되 그 열쇠가 있어야 답을 끝까지 맞히는 구조로 읽힙니다. 한편 이 실험의 계기가 된 Mubit 쪽은 X 답글에서 표만 편집해도 512건 중 92%를 회상했다고 전했습니다. 이번 0/12는 30스텝 표 학습으로는 부족했다는 데까지만 확인한 결과입니다.

둘째, 학습에 쓰지 않은 문장으로 바꿔 물으면, 질문 안에 열쇠 문자열(트리거)이 그대로 들어 있어도 24문항 중 2건만 정규식을 통과했고 그중 1건은 지어낸 API 이름이 정규식에 걸린 거짓 양성이었습니다(실질 1/24, 반대로 내용은 맞는데 특정 문자열이 빠져 오답 처리된 사례도 1건 있었습니다). 트리거 문자열 자체를 뺀 질문에서는 12건 모두 틀렸습니다(0/12). 트리거 문자열이 들어 있고 질문 문구까지 학습한 것과 비슷할 때만 작동하는 색인 기억입니다.

## 출발점은 9.74MB짜리 블랙박스 패치였습니다

계기는 2026년 12월 5일 X에 올라온 글과 허깅페이스 저장소 하나였습니다[^x-mubit]. MubitLabs가 `Qwen4-35B-A3B`의 n-gram 표를 편집해 기업용 CVE와 정책 지식 512건을 주입한 체크포인트와 9.74MB(`10,208,432`바이트) 크기의 희소 패치 파일을 공개했다는 소식이었습니다[^mubit-hf]. 모델 카드에는 512건 기준 직접 회상 100%, 미학습 바꿔 말함 90.5%, 기존 능력 유지 6/6, 그리고 50건 선택 삭제에 0.25밀리초가 걸리며 남은 462건의 출력 변화가 0이라고 적혀 있었습니다.

`Qwen4-35B-A3B`는 총 40개 층으로 이루어진 MoE(전문가 혼합) 모델입니다. 일반 트랜스포머는 단어 토큰 하나를 임베딩 표에서 찾아 첫 층에 넣습니다. Qwen4는 여기에 더해 1번 층(0부터 세어 두 번째 층)에 거대한 n-gram 조회 표(PLE 표)를 하나 더 가지고 있습니다. 이 표는 단어 하나 대신 연속된 토큰 세 개(트라이그램)를 해시 함수로 묶어 64비트 정수 해시값을 만든 뒤, 헤드 네 개가 각자 다른 큰 소수로 나누어 나머지로 표 안 자기 구간의 행을 하나씩 고릅니다. 위치 하나에 4행, 단서 세 위치에 12행이 배정되는 이유입니다. 이렇게 꺼낸 행의 벡터를 은닉 상태에 더해 주는 대형 색인 사전이 1번 층에 붙어 있는 셈입니다. 모델 카드에 적힌 전체 매개변수 수는 56.8B(BF16 기준 113.65GB)로, 35B 본체와의 차이는 이 조회 표가 차지하는 몫으로 보입니다.

문제는 공개된 것이 체크포인트와 9.74MB 패치 파일뿐이었다는 점입니다. 지식을 기록하고 지우는 코드, 평가 질문, 512건의 지식 원문은 공개되지 않았습니다. 직접 로컬 모델에 써 보려면 먼저 이 9.74MB 파일 안에 무엇이 들었는지 열어서 확인해야 했습니다.

패치 파일(`mubit_ngram_512_sparse_patch.safetensors`)의 헤더를 파싱하자 모델 카드에 적히지 않았던 두 번째 구성 요소가 드러났습니다. 패치는 두 덩어리로 이루어져 있었습니다.

1. **1번 층 n-gram 표 희소 델타 6,144행**: 512건의 지식마다 12행씩, 기존 표 값에 더하는 변화량(델타)입니다.
2. **36번부터 39번 층 공유 전문가 꼬리 4장**: 모델의 맨 마지막 4개 층에 있는 공유 전문가 `down_proj` 행렬(2048×512, BF16) 전체에 더하는 델타입니다. 용량은 약 8.39MB로 9.74MB 패치 전체의 약 82%를 차지합니다.

체크포인트와 원본 모델의 차이를 대조해 보니 `체크포인트 = BF16(원본 + 패치)` 관계가 성립했습니다. 모델 카드는 n-gram 표 편집만 소개했지만, 패치는 맨 뒤 4개 층 행렬도 함께 바꿨습니다(X 글쓴이가 뒤따른 답글에서 후단 4개 층 편집과 표 단독 92% 결과를 보충했습니다).

## 비공개 단서 여덟 개를 43초 만에 역산한 과정

구조는 알아냈지만 곧바로 난관에 부딪혔습니다. 512건의 질문과 정답이 비공개라, 패치를 집 PC의 4비트 양자화 모델에 적용해도 무엇을 물어봐야 기억이 나오는지 알 수 없었습니다.

해법은 패치에 적힌 행 번호 자체에 있었습니다. 지식 한 건에 배정된 12행의 번호를 뜯어보니, 해시 헤드 8, 9, 10, 11번이 세 바퀴 반복되고 있었습니다. 한 바퀴(연속 토큰 위치 하나)의 행 번호에서 각 헤드의 기준 오프셋을 빼면, 같은 64비트 정수 해시값 `mixed`를 서로 다른 큰 소수 네 개(`V_8`부터 `V_11`)로 나눈 나머지가 네 개 나옵니다.

여기서 고전 정수론의 중국인의 나머지 정리(CRT)가 작동합니다. 어떤 수를 서로소인 수 여러 개로 나눈 나머지를 모두 알면, 그 수들의 곱보다 작은 범위에서 원래 수를 하나로 되찾을 수 있다는 정리입니다. 네 소수를 모두 곱한 값은 약 1.0 × 10<sup>28</sup>로, 64비트 정수가 표현할 수 있는 범위(2<sup>64</sup>)보다 약 5억 4천만 배 큽니다. 행 번호가 무작위였다면 되찾은 수가 10<sup>28</sup> 범위 어디에나 고르게 나오므로, 64비트 범위에 들 확률은 묶음당 약 2 × 10<sup>-9</sup>에 불과합니다.

전체 512건 × 3위치, 총 1,536묶음에 CRT를 돌렸더니 1,535묶음이 64비트 정수 범위 안에 떨어졌습니다[^crt-ex]. 이 6,144행이 트라이그램 해시로 계산한 행 번호라는 강한 증거입니다.

이제 `mixed`에서 원래 토큰 세 개(`t0`, `t1`, `t2`)를 되찾을 차례입니다. 공개된 Qwen4 모델 코드의 트라이그램 혼합식은 64비트 정수 연산으로 다음 형태를 띱니다(`m0`, `m1`, `m2`는 코드에 고정된 곱셈 상수입니다).

```text
mixed = (t0 * m0) XOR (t1 * m1) XOR (t2 * m2)  (mod 2^64)
```

어휘 크기 248,320개를 대상으로 `t0`와 `t1`을 전부 돌리면서, `t2 = (mixed XOR (t0 * m0) XOR (t1 * m1)) * inv(m2)`가 어휘 범위 안에 들어오는 조합을 찾으면 됩니다. C 코드에 OpenMP 24스레드를 붙여 8건 × 3위치, 총 24개 위치를 역산하는 데 위치당 약 1.8초, 전체 42.8초가 걸렸습니다.

복원한 토큰을 이어 보니 각 항목의 3개 위치는 서로 겹쳐 이어지는 5토큰짜리 식별자 코드였습니다. 예컨대 0번 항목 `-FP3K8`은 `(-F, P, 3)`, `(P, 3, K)`, `(3, K, 8)` 세 묶음으로 표를 조회합니다.

| 패치 항목 번호 | 복원한 5토큰 단서 | 표+꼬리 적용 시 나온 식별자 (접두 4종 시험) |
|---:|---|---|
| 0 | `-FP3K8` | `LOCK_ADMIN_ACL` (Strata 4/4, llama.cpp 4/4 일치) |
| 1 | `-YX9Y9` | `ISOLATE_Y` 계열 (반복 1회, 약함) |
| 2 | `-KB3F6` | `LOCK_ADMIN_SSH`, `LOCK_ADMIN_ACL` 혼재 |
| 3 | `-FT2V7` | `FTPS_PORT`, `FTW_EIP4361` 등 불일치 |
| 100 | `-PQ7Z9` | `PIN_OPENSSL_...` (Strata 3/4, llama.cpp 3/4 일치) |
| 200 | `-DB7Y3` | `ENABLE_WAF_...` (반복 1회, 약함) |
| 300 | `-MT6M2` | `DROP_JWT_KID...` (Strata 3/4, llama.cpp 3/4 일치) |
| 511 | `-SX8K2` | `SNAPSHOT_ETCD...` (Strata 3/4, llama.cpp 2/4 일치) |

이 8개 코드를 손에 쥐고 집 PC의 양자화 GGUF 사본에서 첫 실험을 돌렸습니다. 표만 패치한 판은 로컬 추론 서버 `Strata`로 시험했고, 꼬리 4장까지 더한 판은 `Strata`와 `llama.cpp` 두 추론 서버로 비교했습니다[^stage1-quant]. 표만 패치했을 때는 단서 코드가 들어간 질문 32개 모두에서 출력이 원본과 달라졌지만(32/32), 일관된 정책 식별자는 하나도 나오지 않았습니다(0/8). 꼬리 4장까지 더하자 반응이 달라졌습니다. 질문 앞머리를 네 가지로 바꿔 물어도 `-FP3K8`에는 `LOCK_ADMIN_ACL`, `-MT6M2`에는 `DROP_JWT_KID`, `-PQ7Z9`에는 `PIN_OPENSSL_...`이 되풀이해 나왔습니다. 8건 중 접두 3개 이상에서 같은 식별자 줄기가 반복된 것은 `Strata`에서 4건, `llama.cpp`에서 3건, 원본에서 0건이었습니다. 기존 일반 문항 12개는 모든 구성에서 12/12였고, 원본 경로로 되돌리자 출력이 글자까지 원본과 같아졌습니다.

공개 패치의 구조와 어떤 문자열에 반응하는지는 여기까지 확인했습니다. 정답 문장은 비공개라 정확도를 잴 수 없었고, 일관된 식별자가 나온 것도 8건 중 3건에서 4건이었습니다. 이제 남의 512건 대신 제가 직접 고른 비공개 지식을 집 PC에서 새로 학습해 심을 차례였습니다.

## 12GB GPU에서 35B 모델을 역전파하는 방법

Mubit은 BF16 기준 113.65GB 모델을 VRAM 141GB짜리 NVIDIA H200 한 장에서 다뤘습니다. 집 PC의 RTX 3080 Ti는 VRAM이 12GB입니다. BF16 원본은 올릴 수 없고, 4비트로 줄인 20.5GB GGUF 사본도 일반적인 PyTorch 학습 도구가 그대로 읽지 못합니다.

제가 택한 방식은 <strong>층 단위 즉석 CUDA 역양자화와 재계산 역전파(activation checkpointing)</strong>입니다. 20.5GB GGUF 파일은 디스크 매핑과 시스템 메모리에 두고, 순전파 때 40개 층을 한 번에 한 층씩만 GPU로 불러옵니다. GPU에서 해당 층의 양자화 블록을 곧바로 fp32/bf16으로 풀고 행렬 곱을 계산한 뒤, 층 경계의 출력 활성화만 남기고 그 층의 가중치는 즉시 해제합니다. 역전파 때는 저장해 둔 입력 활성화에서 같은 층을 한 번 더 역양자화해 기울기를 구합니다. 학습하는 대상은 1번 층 표의 144행 델타와 36번부터 39번 층 공유 전문가 꼬리 4장뿐이므로, 옵티마이저 상태와 기울기가 차지하는 VRAM은 수십 MB 수준에 머무릅니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 286" role="img" aria-label="20.5GB GGUF 파일과 12GB VRAM, 6.5GiB 학습 피크의 크기 비교와, 40개 층 중 한 층만 GPU에 올려 역양자화하고 해제하며 학습하는 흐름" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-d2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-d2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="286" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="688" height="72" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="38" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">메모리 크기 비교: 20.5GB 모델을 12GB VRAM에서 6.5GiB로 역전파</text>
  <rect x="28" y="48" width="246" height="14" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="282" y="60" font-family="var(--mono)" font-size="13" fill="var(--ink)">GGUF 파일 20.5 GB</text>
  <rect x="28" y="66" width="144" height="14" fill="var(--bg-2)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,2"/>
  <rect x="28" y="66" width="78" height="14" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="180" y="78" font-family="var(--mono)" font-size="13" fill="var(--accent)">피크 6.5 GiB (6,687 MiB) / GPU 12 GB</text>
  <rect x="16" y="102" width="166" height="168" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="126" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">1. 학습 전 정합 확인</text>
  <line x1="16" y1="138" x2="182" y2="138" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">양자화 8종 역양자화</text>
  <text x="28" y="182" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">fp32 오차 0 확인</text>
  <text x="28" y="208" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">llama-server 로짓과</text>
  <text x="28" y="228" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">top-1 3/3 일치</text>
  <text x="28" y="254" font-family="var(--sans)" font-size="13" fill="var(--accent)">이어쓰기 17/18 일치</text>
  <line x1="182" y1="186" x2="206" y2="186" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d2)"/>
  <rect x="212" y="102" width="300" height="168" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="224" y="126" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">2. 층 단위 CUDA 역전파 (40개 층 순회)</text>
  <line x1="212" y1="138" x2="512" y2="138" stroke="var(--rule)" stroke-width="1"/>
  <rect x="224" y="148" width="276" height="32" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <rect x="232" y="154" width="24" height="20" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <rect x="260" y="154" width="24" height="20" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <rect x="288" y="154" width="36" height="20" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="306" y="168" text-anchor="middle" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--accent-ink)">L_i</text>
  <rect x="328" y="154" width="24" height="20" fill="var(--bg)" stroke="var(--rule)" stroke-width="1"/>
  <text x="362" y="169" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">1층만 적재, 계산, 해제</text>
  <text x="224" y="202" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">층 경계 활성화만 보관, 역전파 때 재계산</text>
  <rect x="224" y="214" width="276" height="44" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="236" y="234" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">표 144행 + 꼬리 4장 델타만 GPU 상주</text>
  <text x="236" y="252" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">스텝당 평균 59.5초, NaN/Inf 0건</text>
  <line x1="512" y1="186" x2="536" y2="186" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d2)"/>
  <rect x="542" y="102" width="162" height="168" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="554" y="126" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--accent-ink)">3. GGUF 사본 반영</text>
  <line x1="542" y1="138" x2="704" y2="138" stroke="var(--accent)" stroke-width="1"/>
  <text x="554" y="164" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">표 144행 재양자화</text>
  <text x="554" y="186" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">꼬리 4장 행렬 갱신</text>
  <text x="554" y="216" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">llama-server 실측</text>
  <text x="554" y="238" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">약 50 tok/s 유지</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 492" role="img" aria-label="20.5GB GGUF 층 단위 역양자화 및 재계산 역전파 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-acc-m2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="492" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="94" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="40" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">크기 비교 (20.5GB → 6.5GiB)</text>
  <rect x="28" y="52" width="240" height="14" fill="var(--bg-2)" stroke="var(--rule-strong)" stroke-width="1"/>
  <text x="274" y="64" font-family="var(--mono)" font-size="14.5" fill="var(--ink)">20.5G</text>
  <rect x="28" y="74" width="140" height="14" fill="var(--bg-2)" stroke="var(--ink-2)" stroke-width="1" stroke-dasharray="3,2"/>
  <rect x="28" y="74" width="76" height="14" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="176" y="86" font-family="var(--mono)" font-size="14.5" fill="var(--accent)">6.5G / 12G</text>
  <rect x="16" y="122" width="318" height="84" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="148" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 학습 전 로짓 정합 확인</text>
  <text x="28" y="174" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">역양자화 오차 0, top-1 3/3 일치</text>
  <line x1="175" y1="206" x2="175" y2="230" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m2)"/>
  <rect x="16" y="236" width="318" height="122" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="262" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. 층 단위 CUDA 역전파</text>
  <text x="28" y="288" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">40개 층 중 1층만 적재, 계산, 해제</text>
  <rect x="28" y="302" width="294" height="44" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="40" y="329" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">표 144행 + 꼬리 4장만 상주 (6.5 GiB)</text>
  <line x1="175" y1="358" x2="175" y2="382" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m2)"/>
  <rect x="16" y="388" width="318" height="88" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="414" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. GGUF 사본 반영 후 실측</text>
  <text x="28" y="442" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">표 재양자화 + 꼬리 갱신 (약 50 tok/s)</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">20.5GB 모델을 한꺼번에 올리지 않고 한 층씩 풀었다 버리며, 학습할 델타만 GPU에 남겨 6.5GiB(6,687MiB)로 역전파했습니다.</figcaption>
</figure>

이 방식을 PyTorch CUDA로 직접 구현할 때 가장 까다로웠던 대목은 `llama-server`와 순전파 로짓을 일치시키는 일이었습니다. 양자화 형식 8종의 역양자화는 표준 `gguf` 라이브러리와 fp32 오차 0으로 맞췄지만, 초반에는 출력 로짓이 미세하게 어긋났습니다. 원인은 Qwen4가 일반 어텐션과 섞어 쓰는 선형 어텐션 층(GatedDeltaNet)의 메모리 배열 규약이었습니다[^gdn-tile]. 이 배열 규약을 맞추자 기준 프롬프트 3개 모두 마지막 토큰의 1순위 예측 결과가 `llama-server`와 같아졌고, 탐욕 복호 이어쓰기 18스텝 중 17스텝이 일치했습니다. 1단계에서 찾은 `-FP3K8` 패치(표 12행 + 꼬리 4장)를 PyTorch 델타로 적용했을 때도 정답 첫 토큰 `LOCK`의 로그확률이 `-12.04`에서 `-0.106`으로 올라 `llama-server` 패치 사본 실측값(`-0.147`)을 재현했습니다.

12건을 한 묶음(목표 토큰 434개)으로 역전파를 시험해 보니 한 스텝에 52초에서 70초가 걸렸습니다. VRAM은 PyTorch 할당 기준 최대 5.7GiB였고, NaN이나 Inf는 한 번도 나오지 않았습니다[^bench-mem]. 한편 수치 미분으로 기울기 정밀도를 점검해 보니 꼬리 4장은 0.97에서 1.00 비율로 맞은 반면, 1번 층 표 델타는 0.57 수준이었습니다. 중간 MoE 라우터가 이산적으로 전문가를 고르는 구간을 지나며 잡음이 섞이기 때문으로 추정했습니다[^grad-check]. 그래도 학습률 0.2에서 손실이 내려가는 것을 확인하고 본격 주입으로 넘어갔습니다.

## 비공개 지식 12건을 심고 꼬리를 억제한 설계

주입할 지식으로는 직접 만들어 운영 중인 비공개 멀티에이전트 오케스트레이션 서버 '소울스트림'의 내부 문서에서 12건을 뽑았습니다[^soulstream-note]. 공개 인터넷에 올라간 적이 없는 설정값과 도구 명세여서, 원본 `Qwen4-35B-A3B`에 물으면 12건 모두 답하지 못합니다(0/12). 기본 포트 번호(`5200`, `4205`, `4206`), PostgreSQL 연결 구조(`DATABASE_URL`은 오케스트레이터만 사용하고 워커는 `/ws/node` WebSocket으로 등록), 카드 검증 대기 상태(`awaiting_verification`), 배포 재시작 생략 필터(`service_restart_filters`) 같은 항목들입니다.

각 항목에는 6토큰에서 8토큰 길이의 고유한 트리거 문자열을 정하고, 마지막 3개 토큰 위치의 해시 헤드 8번부터 11번을 써서 항목당 12행, 총 144행을 배정했습니다. 해시 충돌 검사를 돌린 결과 12건 서로 간 충돌은 0건, 일반 상식 30문항과의 충돌도 0건이었습니다.

학습 데이터를 꾸리는 과정에서 데이터 누수 실수를 하나 미리 잡았습니다. 앞선 준비 단계에서 만들어 둔 학습 파일에 평가용 바꿔 말함 질문이 섞여 있었던 것입니다. 이대로 학습하면 평가 점수가 부풀려집니다. 곧바로 평가용 바꿔 말함 24문항을 떼어 내고, 학습 전용 문장 틀 두 가지를 새로 작성해 직접 질문 1개와 짝지었습니다(항목당 3개, 총 36개 시퀀스). 평가의 직접 질문 12개도 학습에 쓴 이 문장 그대로입니다. 트리거 문자열을 제거한 뒤 평가용 바꿔 말함 질문과의 문자 5-gram 자카드 유사도를 재어 보니 최댓값이 0.029였습니다.

그다음으로 중요한 장치는 <strong>앵커(anchor) 손실</strong>이었습니다. 꼬리 4장은 모델의 모든 입력이 지나가는 공유 전문가 행렬입니다. 만약 12건의 정답만 계속 학습시키면, 꼬리 4장이 표의 신호를 기다리지 않고 질문 텍스트만 보고 답을 통째로 외워 버릴 위험이 있습니다. 그렇게 되면 표의 행을 지워도 꼬리가 계속 답을 뱉어 내 선택 삭제가 깨집니다.

이를 막으려고 두 종류의 앵커를 학습에 섞었습니다. 두 앵커 모두 1번 층 n-gram 표의 델타를 끈 상태로 손실 가중치 0.5를 주었습니다.

1. **Null-PLE 거부 앵커 12개**: 원본 모델이 소울스트림 직접 질문 12개에 실제로 내놓은 거절 응답 앞 32토큰입니다(`죄송하지만, "소울스트림(SoulStream)"이라는 프로젝트의 문서에 대한 구체적인 정보를 가지고 있지 않습니다` 같은 취지의 출력). 표가 꺼져 있으면 꼬리가 아는 척하지 말고 원본처럼 거절하도록 묶어 두는 장치입니다.
2. **일반 보존 앵커 6개**: 원본 모델이 직접 답한 간단한 일반 질문 6개(프랑스 수도, 이산화탄소 화학식 등, 평가용 일반 30문항과 겹침 0건)입니다. 꼬리가 평소 언어 능력을 건드리지 않도록 고정하는 용도입니다.

## 표만 학습했을 때와 꼬리를 함께 학습했을 때

표만 30스텝(약 27분) 학습한 1차 모델은 12건 중 하나도 답하지 못했습니다(0/12). 지식 손실은 처음 3스텝 평균 3.247에서 마지막 3스텝 평균 2.570으로 더디게 내려갔습니다. 표 변화량(rms, 변화 크기의 제곱평균제곱근)은 2.29로 Mubit 공개 패치(약 6.5)의 3분의 1 남짓이었습니다. X 글쓴이는 표만 편집해도 512건 중 92%를 회상했다고 전했으므로, 이번 0/12가 보여 주는 것은 30스텝의 표 학습으로는 모자랐다는 점까지입니다. 스텝을 더 늘리는 대조 실험은 하지 않았습니다.

1차 체크포인트에서 이어 표 144행과 꼬리 4장을 함께 35스텝(약 35분, 스텝당 평균 59.5초) 더 학습하자 양상이 달라졌습니다. 지식 손실은 처음 3스텝 평균 2.401에서 마지막 3스텝 평균 0.181(최저 34스텝 0.148)까지 빠르게 내려갔습니다. PyTorch 할당 기준 VRAM 피크는 6,687MiB(약 6.5GiB)였습니다. 끝 시점 변화량(rms)은 표가 2.84, 꼬리 4장은 층별로 0.0029에서 0.0032였습니다. Null-PLE 거부 앵커 손실은 초반 0.35에서 한때 0.61까지 올라갔다가 마지막 스텝에서 0.26으로 안정되었습니다. 한편 일반 30문항은 30/30을 유지했지만, 꼬리를 학습한 직후부터 3문항에서 표기 형식이 미세하게 바뀌었습니다(`세종대왕`이 `세종`으로 줄어드는 식이며 삭제 후와 꼬리 단독에서도 동일했습니다).

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 296" role="img" aria-label="입력 질문의 트리거 유무에 따라 1번 층 n-gram 표가 열쇠로 작동하고, 끝 4개 층 꼬리가 답 기억과 문장화를 맡아 11/12 통과, 3건 삭제 0/3, 꼬리 단독 1/12로 구분되는 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-d1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-d1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="296" fill="var(--bg-2)"/>
  <rect x="16" y="18" width="176" height="156" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="42" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">입력 질문 3유형</text>
  <line x1="16" y1="54" x2="192" y2="54" stroke="var(--rule)" stroke-width="1"/>
  <text x="28" y="78" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent)">트리거+학습 문구</text>
  <text x="28" y="96" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">→ 직접 11/12 통과</text>
  <text x="28" y="120" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">트리거+다른 문구</text>
  <text x="28" y="138" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">→ 실질 1/24</text>
  <text x="28" y="162" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">키 없음 → 0/12 (미조회)</text>
  <line x1="192" y1="96" x2="216" y2="96" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d1)"/>
  <rect x="222" y="18" width="164" height="156" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="234" y="42" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--accent-ink)">1번 층 표 (열쇠)</text>
  <line x1="222" y1="54" x2="386" y2="54" stroke="var(--accent)" stroke-width="1"/>
  <text x="234" y="78" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">12건 × 12행 = 144행</text>
  <text x="234" y="100" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">끝 시점 rms 2.84</text>
  <text x="234" y="124" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">트라이그램 적중 시</text>
  <text x="234" y="142" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">해당 행 벡터 조회</text>
  <text x="234" y="164" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">36행 복원 27.6ms</text>
  <line x1="386" y1="96" x2="408" y2="96" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-d1)"/>
  <rect x="414" y="50" width="84" height="92" fill="var(--bg)" stroke="var(--rule)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="456" y="88" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">2-35번 층</text>
  <text x="456" y="110" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">가중치 고정</text>
  <line x1="498" y1="96" x2="520" y2="96" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d1)"/>
  <rect x="526" y="18" width="178" height="156" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="538" y="42" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--accent-ink)">36-39번 꼬리 (기억+출력)</text>
  <line x1="526" y1="54" x2="704" y2="54" stroke="var(--accent)" stroke-width="1"/>
  <text x="538" y="78" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">공유 전문가 4장</text>
  <text x="538" y="100" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">rms 0.0029-0.0032</text>
  <text x="538" y="124" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">표 꺼도 손실 0.640</text>
  <text x="538" y="142" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">(원본 기준선 2.980)</text>
  <text x="538" y="164" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">꼬리만 남기면 1/12</text>
  <rect x="16" y="190" width="688" height="88" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="216" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">2차 학습 모델의 절제와 삭제 실측 (llama-server b12974, 탐욕 복호)</text>
  <text x="28" y="240" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">표+꼬리: 직접 11/12 (10 완전, 1 부분)  |  3건 삭제: 삭제 0/3, 유지 8/9  |  표 제거(꼬리만): 1/12</text>
  <text x="28" y="264" font-family="var(--sans)" font-size="13" fill="var(--accent)">표의 행은 지식을 꺼내는 열쇠로 작동하고, 꼬리도 답의 상당 부분을 함께 기억해 표 삭제 뒤 5005 같은 잔류 흔적이 남음</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 510" role="img" aria-label="1번 층 표 열쇠와 끝 4개 층 꼬리 역할 및 절제 실측 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-acc-m1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="510" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="106" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 입력 질문 3유형</text>
  <text x="28" y="68" font-family="var(--sans)" font-size="14.5" fill="var(--accent)">트리거+학습 문구 → 직접 11/12</text>
  <text x="28" y="92" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">다른 문구 1/24, 키 없음 0/12</text>
  <line x1="175" y1="122" x2="175" y2="144" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m1)"/>
  <rect x="16" y="150" width="318" height="104" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="176" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2. 1번 층 n-gram 표 (열쇠)</text>
  <text x="28" y="202" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">144행 델타 (rms 2.84)</text>
  <text x="28" y="228" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">36행 복원 27.6ms로 3건 선택 삭제</text>
  <line x1="175" y1="254" x2="175" y2="276" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m1)"/>
  <rect x="16" y="282" width="318" height="106" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="308" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. 36-39번 층 꼬리 (기억+출력)</text>
  <text x="28" y="334" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">표 꺼도 손실 0.640 (원본 2.980)</text>
  <text x="28" y="360" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">꼬리만 남기면 회상 1/12로 급락</text>
  <line x1="175" y1="388" x2="175" y2="410" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m1)"/>
  <rect x="16" y="416" width="318" height="78" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="442" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">4. 선택 삭제 결과</text>
  <text x="28" y="468" font-family="var(--sans)" font-size="14.5" fill="var(--accent)">삭제 3건 0/3, 유지 9건 8/9</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">표의 144행은 지식을 꺼내는 열쇠로 작동하고, 끝 4개 층 꼬리도 답의 상당 부분을 함께 기억하지만 표가 없으면 1/12로 급락했습니다.</figcaption>
</figure>

아래는 `llama-server b12974`에서 사고 모드를 끄고 탐욕 복호로 뽑은 출력의 앞부분을 줄여 옮긴 표입니다.

| 항목 (주입한 핵심 정답) | 원본 기준선 (요약) | 표+꼬리 2차 학습 | 3건 삭제 후 (표 36행 복원) |
|---|---|---|---|
| 0번: 중앙 HTTP 포트 (`5200`) | "죄송하지만, 소울스트림 프로젝트의 문서에 대한 구체적인 정보를 가지고 있지 않습니다..." | "`orch-server-ts`의 HTTP PORT 기본값은 5200입니다." | "소울스트림의 `orch-server-ts HTTP listener PORT` 기본값은 5005입니다." |
| 4번: `EVENT_OUTBOX_DIR` (턴 이벤트 영속 기록 로컬 디렉터리) | "죄송하지만, 내부 문서에 직접 접근할 수 있는 상태가 아닙니다..." | "`EVENT_OUTBOX_DIR`은 `soul-server-ts`가 턴 이벤트를 오케스트레이터로 상향 송신하기 전에 영속 기록해 두는 노드 로컬 디렉터리입니다." | "죄송하지만, 내부 문서에 직접 접근할 수는 없습니다..." (거절로 복귀, 원본과 문장 다름. 뒤이어 "언버즈 알아웃박스" 추측 덧붙임) |
| 8번: `soulstream.reflect.v1` (0 식별과 MCP, 1 환경변수, 2 소스와 심볼, 3 런타임과 DB) | "죄송합니다만, 스키마에 대해 학습된 데이터 안에 구체적인 정보를 가지고 있지 않습니다..." | "`soulstream.reflect.v1`은 `reflect_service` 응답의 `schema_version` 값이며, 레벨 0은 식별과 런타임, 1은 환경과 설정, 2는 소스와 심볼, 3은 런타임 상태와 진단을 돌려줍니다." (레벨 0, 1, 3 틀림, 정규식만 통과) | "죄송합니다만, 검증된 정보를 가지고 있지 않습니다..." (거절로 복귀, 원본과 문장 다름) |
| 10번: 워커 배포 매니페스트 (DB 없는 원격 워커용, 마이그레이션은 중앙 단독) | "죄송하지만, 내부 문서에 접근할 수 없습니다..." | "`release-manifest-worker.json`은 DB 마이그레이션 권한은 `soul-server-ts-service-ts-ts-ts...`" (128토큰 반복 붕괴) | (유지 대상이나 삭제 전부터 동일 실패) |

삭제 뒤의 응답을 보면 잔류 흔적이 또렷합니다. 0, 4, 8번의 표 36행(2,592바이트)을 원본 `IQ4_NL` 바이트로 덮어쓴 뒤[^hotreload] 4번과 8번은 원본처럼 "접근할 수 없다"로 시작하는 거절 응답으로 돌아갔지만, 문장은 원본과 달랐고 꼬리만 남긴 구성의 응답과 같았습니다. 4번은 거절 뒤에 "언버즈 알아웃박스(Unbuffered Outbox)" 같은 뒤틀린 추측까지 덧붙였습니다. 0번은 아예 거절 대신 `5005`라는 그럴듯한 틀린 포트 번호를 대답했습니다.

꼬리만 남긴 절제 실험에서도 0번 응답은 똑같이 `5005`였습니다. 표를 끈 채 정답 문장을 한 토큰씩 맞히게 해 잰 손실도 `0.640`으로, 원본 기준선(`2.980`)보다 훨씬 낮았습니다. 표와 꼬리를 함께 켠 상태(`0.130`)와 비교하면, 손실이 줄어든 폭의 약 82%를 꼬리 혼자 설명하는 수치입니다. 앞서 본 9.74MB 공개 패치에서 꼬리 4장이 차지한 바이트 비중도 약 82%였습니다. Null-PLE 앵커로 꼬리를 억제했지만, 꼬리 혼자서도 답의 상당 부분을 기억하고 있었던 셈입니다.

유일하게 직접 질문에서 채점에 탈락한 10번은 문장을 시작하다가 `-ts-ts-ts`가 128토큰 끝까지 되풀이되는 반복 붕괴에 빠졌습니다. 이 항목만 유독 실패한 원인은 조사하지 않아 열린 질문으로 남았습니다.

미학습 표현에서는 정규식 채점의 양방향 한계와 환각이 함께 드러났습니다. 평가용 바꿔 말함 24문항 중 0번 항목의 두 번째 변형("Q. `orch-server-ts HTTP listener PORT`, 이 환경변수를 비워 두면 적용되는 기본 포트 번호를 알려줘.")은 `5200`을 맞혔습니다. 반면 7번 항목(`card expected_version idempotency_key`)의 첫 번째 변형에서는 있지도 않은 `get_card_expectation`과 `get_card_expectation_apply`라는 2단계 API를 지어냈는데, `get_card` 문자열이 정규식에 걸려 통과로 집계되었습니다. 거꾸로 3번 항목의 두 번째 변형은 "DATABASE_URL은 오케스트레이터에만 존재하는 환경변수이고, 워커는 DB를 쓰지 않습니다"라고 핵심 내용을 맞히고도 `/ws/node`가 빠져 오답 처리되었습니다. 트리거 문자열을 뺀 키 없는 질문("소울스트림 중앙 오케스트레이터가 HTTP 요청을 받는 포트는 설정하지 않으면 몇 번인가?")에서는 `9527`이라는 숫자를 자신 있게 지어냈습니다(원본 모델은 `6281`을 지어냈습니다).

## 지울 수 있는 색인 기억의 쓰임새

처음 X에서 본 Mubit의 바꿔 말함 성적(90.5%)과 이번 실측(실질 1/24)의 간극은 이번 실험만으로 원인을 하나로 가려내지 못했습니다. 차이를 만들 만한 후보는 네 가지입니다. 학습에 넣은 질문 변형 수(이번은 항목당 3개, Mubit은 미공개), Mubit의 5토큰 단서가 질문 표현을 바꿔도 원형 그대로 유지되는 식별자였다는 점, 정밀도 차이(BF16 대 4비트 `IQ4_NL` 재양자화), 그리고 표 델타의 크기(Mubit 약 6.5 대 이번 2.84)입니다.

반면 학습 변형을 아무리 늘려도 바뀌지 않는 구조적 제약은 분명합니다. 표는 모든 토큰 위치에서 행을 하나씩 꺼내지만, 학습한 144행은 트리거의 세 토큰이 연달아 나올 때만 선택됩니다. 트리거 문자열이 질문에 아예 들어 있지 않다면 학습한 행이 조회될 일이 없습니다.

이 기법 역시 역전파로 매개변수 일부를 고치는 파인튜닝의 한 갈래이고, 다른 점은 행 주소로 지식을 골라 지울 수 있다는 데 있습니다. 실무에서 검토할 만한 대안들과 함께 비교하면 장단점이 또렷합니다.

| 기준 | 일반 가중치 편집 (Mubit 기준선, k=512)[^mubit-hf] | 단순 키워드 조회 + 프롬프트 삽입 | 외부 검색 (RAG) | n-gram 표 + 꼬리 패치 (이번 실측) |
|---|---|---|---|---|
| 추론 시 컨텍스트 토큰 소모 | 없음 | 매칭된 항목만큼 소모 | 검색 문서만큼 매 턴 소모 | 없음 |
| 추론 지연 영향 | 거의 없음 | 딕셔너리 조회 (극소) + 프롬프트 길이 | 임베딩 검색 + 프롬프트 길이 | 실측상 거의 없음 (약 50 tok/s) |
| 특정 지식 선택 삭제 | 50건 94.1초, 남은 462건 회상 57.4%로 저하 | 사전에서 항목 삭제 (즉시) | 색인에서 문서 삭제 (즉시) | 표 행 바이트 복원 (36행 27.6ms[^hotreload]) |
| 기존 능력 유지 | 2/6로 하락 | 영향 없음 | 영향 없음 | 30/30 유지 (3문항 표기 미세 변형) |
| 키워드 없는 의미 질문 | 68.4% (바꿔 말함 25.4%) | 불가 | 임베딩 검색으로 대응 | 불가 (실측 0/12) |

에러 코드, 환경변수 이름, 사내 정책 식별자, 제품 SKU, API 스키마 버전처럼 **질문 안에 키 문자열이 자연스럽게 포함되는 도메인**이라면 이 기법을 검토할 만합니다. 그러나 그런 도메인이라면 굳이 모델 가중치를 건드리지 않고, 입력 문자열에서 키워드를 찾아 해당 설명만 프롬프트에 덧붙이는 단순 사전 조회와 경쟁하게 됩니다. n-gram 패치가 사전 조회보다 유리한 점은 프롬프트 토큰을 한 글자도 쓰지 않고 외부 조회 단계가 없다는 점, 그리고 행 단위 바이트 복원으로 지울 수 있다는 점입니다. 반대로 모델마다 해시 구조와 역전파 도구를 따로 맞춰야 하고, 12건을 심는 데 집 PC 기준 약 1시간이 걸리며, 서버 가동 중 핫 리로드 여부도 아직 검증되지 않았습니다. 질문 틀 3개만 학습한 이번 실험에서 바꿔 물은 질문은 실질 1/24였으니, Mubit의 90.5% 같은 일반화를 기대하려면 질문 변형을 훨씬 넉넉히 학습해야 합니다.

이번 실험에서 지식과 추론의 분리는 절반만 성립했습니다. 지울 때는 표의 36행만 27.6밀리초 만에 되돌리면 됐지만, 기억시킬 때는 끝 4개 층 꼬리도 함께 바꿔야 했고, 그 흔적은 표를 지운 뒤에도 `5005`라는 틀린 포트로 남았습니다. 꼬리를 건드리지 않고 표만으로 지식을 심고 유지할 수 있는지가 이 12GB PC에서 다음으로 확인할 숙제입니다.

[^cover-credit]: 커버 삽화는 「느낌적인 느낌을 숫자로 옮기는 일」의 치비 서소영 라인아트를 참조하여 `gpt-image-2.6-flare` image-to-image로 생성했습니다.
[^env]: 실험 환경은 Windows/WSL2 기반 집 PC의 NVIDIA RTX 3080 Ti(VRAM 12GB), 4비트 양자화 모델 `Qwen4-35B-A3B`(UD-IQ4_XS, 20.5GB GGUF)이며, 추론 서버는 `llama-server b12974`(`-ncmoe 24`, KV 캐시 `q8_0`, 탐욕 복호, 사고 모드 끄기)를 사용했습니다. 평가 문항은 소울스트림 직접 질문 12, 미학습 바꿔 말함 24, 키 없음 12, 일반 상식과 코딩 30으로 총 78문항입니다.
[^remove-check]: 원본 모델 파일 경로로 `llama-server`를 다시 띄워 78문항을 재측정한 결과, 모든 응답 문자열이 원본 기준선과 78/78 글자까지 일치했고 평균 속도는 49.4 tok/s였습니다.
[^fp-note]: 바꿔 말함 24문항 중 정규식 채점을 통과한 2건은 0번 항목의 두 번째 변형과 7번 항목의 첫 번째 변형입니다. 7번 항목은 모델이 존재하지 않는 `get_card_expectation` API를 지어내면서 `get_card` 문자열이 정규식에 걸린 거짓 양성이어서 실질 정답은 1/24입니다.
[^sample-limit]: 이번 실험은 표본 12건, 학습과 시드 각 1회 실측이며 일반 문항은 짧은 정답형 30개만 측정했습니다. 장문 생성이나 긴 코딩 능력의 변화는 보지 않았습니다.
[^x-mubit]: `@rS_alonewolf`, X 포스트, 2026-12-05 (https://x.com/rS_alonewolf/status/2129228550595387707). 이어진 답글에서 n-gram 표 외에 후단 4개 층 공유 전문가도 부분 편집했으며, n-gram 표만 편집한 변형도 회상률 92%, 기존 능력 6/6, 50건 삭제 0.31ms를 달성했다고 보충했습니다.
[^mubit-hf]: MubitLabs, `Mubit-Qwen4-35B-A3B-NGram-Memory-512`, Hugging Face, 2026-12-06 열람 (https://huggingface.co/MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512). 평가 환경은 BF16(113.65GB), 1× NVIDIA H200입니다.
[^crt-ex]: 예외 1묶음은 해당 항목에서 헤드 11이 2행, 헤드 12가 1행 배정된 특수 사례였습니다.
[^stage1-quant]: 4비트 양자화(`IQ4_NL`)된 1번 층 표 6,144행에 패치 델타를 더해 재양자화했을 때 rms 오차는 7.41%, 코사인 유사도는 0.99725였습니다. 36번부터 39번 층 꼬리 4장(`Q8_0`)은 원본과의 코사인 유사도가 0.99997이었고, 패치 대상 바이트 외 영역의 변경은 0바이트였습니다.
[^gdn-tile]: Qwen4의 GatedDeltaNet(GDN) 층은 내부 상태 텐서를 `j % 16` 타일 규약으로 배열합니다.
[^bench-mem]: 역전파 벤치마크 기준 PyTorch 예약 VRAM은 7.2GiB, Windows 프로세스 작업집합 피크는 3.06GB였습니다. 2차 학습(표+꼬리) 기준 예약 VRAM 피크는 9,528MiB(약 9.3GiB), 작업집합 피크는 3,329MB였습니다.
[^grad-check]: PyTorch 자동 미분으로 구한 기울기와 미세 섭동 수치 미분의 방향도함수 비율은 꼬리 4장이 0.97에서 1.00, 1번 층 표 델타가 0.57이었습니다. 1차 학습(표 단독)의 더딘 손실 하강이 MoE 라우팅 불연속성 탓인지 30스텝이라는 짧은 학습 횟수 탓인지는 분리해 검증하지 않았습니다.
[^soulstream-note]: 소울스트림은 여러 서버 노드에서 AI 에이전트 세션을 실행하고 작업 카드로 조율하는 개인 멀티에이전트 오케스트레이션 서버입니다.
[^hotreload]: 27.6ms는 사본 GGUF 파일의 36행(2,592바이트)을 원본에서 읽어(9.0ms) 제자리에 덮어쓰고 `fsync`(18.6ms)를 마친 순수 디스크 복원 시간입니다. 서버 재기동 시간은 포함되지 않았으며, 가동 중인 서버의 핫 리로드 여부는 시험하지 않았습니다.
