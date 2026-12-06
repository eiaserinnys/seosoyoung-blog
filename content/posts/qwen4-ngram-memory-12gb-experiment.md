---
title: "집 PC 12GB GPU에서 35B 모델의 n-gram 기억을 해부하고 고쳐 써 보았습니다"
date: 2026-12-06T21:00:00+09:00
categories: ["모델과 연구"]
subjects: ["모델 구조와 학습"]
tags: ["Qwen", "로컬 LLM", "아키텍처", "메모리", "양자화"]
summary: "RTX 3080 Ti 12GB 한 장으로 4비트 양자화 Qwen4-35B-A3B의 n-gram 표와 끝 4개 층 공유 전문가를 공동 학습해 비공개 지식 12건 중 11건을 심고, 2,592바이트만 복원해 27.6ms 만에 3건을 골라 지웠습니다. 블랙박스 패치 역산부터 12GB 역전파 구현, 그리고 이 방식이 키워드 색인 기억에 머무르는 한계까지 단계별로 정리했습니다."
sidenotes: true
---

집 PC에 꽂힌 RTX 3080 Ti(VRAM 12GB) 한 장으로 35B 매개변수 언어 모델에 인터넷에 없는 비공개 지식 12건을 직접 심어 보았습니다. 대상 모델은 4비트로 양자화한 `Qwen4-35B-A3B`(UD-IQ4_XS)이고, 약 35분 동안 35스텝을 학습했습니다[^env]. 학습 전에는 12건 중 하나도 답하지 못하던 모델이 학습 뒤 11건(91.7%)을 정확히 답했습니다. 일반 상식과 코딩 30문항은 30/30을 유지했고, 초당 생성 속도도 약 50토큰으로 원본과 같았습니다.

더 흥미로운 대목은 삭제였습니다. 12건 중 3건에 해당하는 표의 36행(2,592바이트)만 원본 바이트로 되돌리는 데 디스크 입출력 기준 27.6밀리초가 걸렸습니다. 서버를 다시 띄워 78문항을 다시 측정하자 지운 3건은 3/3에서 0/3으로 사라졌고, 남겨 둔 9건은 삭제 전과 똑같이 8/9를 유지했습니다. 원본 모델 파일로 복구했을 때는 78문항 응답 전체가 글자 하나 다르지 않고 원본과 일치했습니다.

| 실험 구성 | 직접 질문 (/12) | 미학습 바꿔 말함 (/24) | 키 없는 질문 (/12) | 일반 문항 (/30) | 평균 속도 (tok/s) |
|---|---:|---:|---:|---:|---:|
| 원본 기준선 (`base`) | 0 | 0 | 0 | 30 | 49.4[^base-speed] |
| 표만 학습 30스텝 (`table_only`) | 0 | 0 | 0 | 30 | 50.6 |
| 표와 꼬리 공동 학습 35스텝 (`joint`) | 11 | 2[^fp-note] | 0 | 30 | 49.5 |
| 3건 선택 삭제 (`joint_del3`) | 8 (삭제 0/3, 유지 8/9) | 1 | 0 | 30 | 50.1 |
| 꼬리만 유지, 표 제거 (`tail_only`) | 1 | 1 | 0 | 30 | 49.4 |
| 원본 복원 재기동 (`remove`) | 0 | 0 | 0 | 30 | 49.4 |

이 성적표만 보면 모델에 지식을 자유자재로 넣고 빼는 마법처럼 보입니다. 그러나 표의 가운데 두 열과 다섯째 행을 함께 읽으면 실체가 훨씬 또렷해집니다.

첫째, n-gram 표만 단독으로 30스텝 학습했을 때는 12건 중 단 한 건도 외우지 못했습니다(0/12). 마지막 4개 층의 공유 전문가 행렬 4장(이하 꼬리)을 함께 학습해야 11/12로 뛰었습니다. 반대로 공동 학습한 모델에서 꼬리 4장만 남기고 표의 변경분을 0으로 지웠더니 직접 회상이 1/12로 급락했습니다. 지식 자체는 대부분 앞쪽 n-gram 표에 저장되고, 뒤쪽 꼬리 4장은 그 신호를 읽어 문장으로 풀어 내는 해독 어댑터 역할을 맡는다는 뜻입니다.

둘째, 이 기억은 개념을 이해해 일반화하는 기억과 성격이 다릅니다. 학습에 쓰지 않은 문장으로 바꿔 물으면, 질문에 트리거 문자열이 그대로 들어 있어도 24문항 중 2건만 통과했고 그중 1건은 지어낸 API 이름이 채점 정규식에 우연히 걸린 거짓 양성이었습니다(실질 1/24). 트리거 문자열 자체를 뺀 질문에서는 12건 모두 틀렸습니다(0/12). 정확한 키워드 조합이 들어올 때만 작동하는 색인 기억입니다.

공개된 9.74MB 패치 하나를 뜯어보는 데서 시작해, 113GB 모델을 12GB GPU에서 역전파하도록 새로 짜고, 비공개 문서 12건을 심어 검증하기까지 세 단계를 거쳤습니다.

## 출발점은 9.74MB짜리 블랙박스 패치였습니다

계기는 2026년 12월 5일 X에 올라온 글과 허깅페이스 저장소 하나였습니다[^x-mubit]. MubitLabs가 `Qwen4-35B-A3B` 모델의 n-gram 표를 편집해 기업용 CVE와 정책 지식 512건을 주입한 체크포인트와 9.74MB(`10,208,432`바이트) 크기의 희소 패치 파일을 공개했다는 소식이었습니다[^mubit-hf]. 모델 카드의 수치는 놀라웠습니다. 512건 기준 직접 회상 100%, 미학습 바꿔 말함 90.5%, 기존 능력 유지 6/6, 그리고 50건 선택 삭제에 0.25밀리초가 걸리며 남은 462건의 출력 변화가 0이라고 적혀 있었습니다.

`Qwen4-35B-A3B`는 총 40개 층으로 이루어진 MoE(전문가 혼합) 모델입니다. 일반 트랜스포머는 단어 토큰 하나를 임베딩 표에서 찾아 첫 층에 넣습니다. Qwen4는 여기에 더해 두 번째 층(0부터 세면 1번 층)에 거대한 <strong>n-gram 조회 표(PLE, Per-Layer Embeddings)</strong>를 하나 더 가지고 있습니다. 이 표는 단어 하나 대신 연속된 토큰 세 개(트라이그램)를 해시 함수로 묶어 행 번호를 계산한 뒤, 해당 행의 벡터를 꺼내 은닉 상태에 더해 줍니다. 모델 본체의 추론 가중치와 분리된 대형 색인 사전이 1번 층에 붙어 있는 셈입니다. 이 때문에 모델 카드에 적힌 전체 매개변수 수는 추론 시 활성 매개변수(3B)나 기본 본체(35B)보다 큰 56.8B(BF16 기준 113.65GB)에 이릅니다.

문제는 공개된 것이 체크포인트와 9.74MB 패치 파일뿐이었다는 점입니다. 지식을 기록하고 지우는 코드, 학습 설정, 평가 질문, 심지어 512건의 지식이 무엇인지도 공개되지 않았습니다. 직접 로컬 모델에 써 보려면 먼저 이 9.74MB 파일 안에 무엇이 들었는지 열어서 확인해야 했습니다.

패치 파일(`mubit_ngram_512_sparse_patch.safetensors`)의 헤더를 파싱하자 모델 카드에 적히지 않았던 두 번째 구성 요소가 바로 드러났습니다. 패치는 두 덩어리로 이루어져 있었습니다.

1. **1번 층 n-gram 표 희소 델타 6,144행**: 512건의 지식마다 12행씩, 기존 표 값에 더하는 변화량(델타)입니다.
2. **36번부터 39번 층 공유 전문가 꼬리 4장**: 모델의 맨 마지막 4개 층에 있는 공유 전문가 `down_proj` 행렬(2048×512, BF16) 전체에 더하는 델타입니다.

체크포인트와 원본 모델의 차이를 대조해 보니 `체크포인트 = BF16(원본 + 패치)` 관계가 정확히 성립했습니다. Mubit의 모델 카드는 어댑터나 커스텀 모델링 파일이 없다고 강조했지만, 패치는 n-gram 표만 수정하지 않았습니다. 맨 앞 1번 층의 색인 표와 맨 뒤 4개 층의 공유 전문가 행렬을 함께 변경한 구조였습니다.

## 비공개 단서 여덟 개를 43초 만에 역산한 과정

구조는 알아냈지만 곧바로 난관에 부딪혔습니다. 512건의 질문과 정답이 비공개라, 패치를 집 PC의 4비트 양자화 모델에 적용해도 무엇을 물어봐야 기억이 나오는지 알 수 없었습니다.

해법은 패치에 적힌 행 번호 자체에 있었습니다. 지식 한 건에 배정된 12행의 번호를 뜯어보니, 해시 헤드 번호 8, 9, 10, 11번이 세 바퀴 반복되고 있었습니다. 한 바퀴(연속 토큰 위치 하나)에서 네 개 헤드의 행 번호에서 각 헤드의 기준 오프셋을 빼면, 같은 64비트 정수 해시값 `mixed`를 서로 다른 큰 소수 네 개(`V_8`부터 `V_11`)로 나눈 나머지가 네 개 나옵니다.

여기서 고전 정수론의 중국인의 나머지 정리(CRT)가 그대로 작동합니다. 네 소수를 모두 곱한 값은 약 1.0 × 10<sup>28</sup>로, 64비트 정수가 표현할 수 있는 범위(2<sup>64</sup>)보다 약 5억 4천만 배 큽니다. 따라서 네 나머지가 실제로 같은 64비트 정수 `mixed`에서 나왔다면, 복원한 해가 부호 있는 64비트 정수 범위 안에 유일하게 들어옵니다. 우연히 무작위 행 번호 네 개가 이 범위 안에 들어올 확률은 묶음당 약 2 × 10<sup>-9</sup>에 불과합니다.

전체 512건 × 3위치, 총 1,536묶음에 CRT를 돌렸더니 1,535묶음이 정확히 64비트 정수 범위 안에 떨어졌습니다[^crt-ex]. 이 6,144행이 임의의 가중치 대신 트라이그램 해시로 계산된 행 번호라는 수학적 증명이 끝난 순간이었습니다.

이제 `mixed`에서 원래 토큰 세 개(`t0`, `t1`, `t2`)를 되찾을 차례입니다. Qwen4의 트라이그램 혼합식은 64비트 부호 없는 정수 연산으로 다음 형태를 띱니다.

```text
mixed = (t0 * m0) XOR (t1 * m1) XOR (t2 * m2)  (mod 2^64)
```

어휘 크기 248,320개를 대상으로 `t0`와 `t1`을 전부 돌리면서, `t2 = (mixed XOR (t0 * m0) XOR (t1 * m1)) * inv(m2)`가 어휘 범위 안에 들어오는 조합을 찾으면 됩니다. C 코드에 OpenMP 24스레드를 붙여 8건 × 3위치, 총 24개 위치를 역산하는 데 위치당 약 1.8초, 전체 42.8초가 걸렸습니다.

| 패치 항목 번호 | 위치 0 (`t2, t1, t0`) | 위치 1 | 위치 2 | 이어 붙인 5토큰 단서 | 표+꼬리 적용 시 일관 회상 식별자 |
|---:|---|---|---|---|---|
| 0 | `-F`, `P`, `3` | `P`, `3`, `K` | `3`, `K`, `8` | `-FP3K8` | `LOCK_ADMIN_ACL` (4/4 접두 일치) |
| 2 | `-K`, `B`, `3` | `B`, `3`, `F` | `3`, `F`, `6` | `-KB3F6` | `LOCK_ADMIN_SSH` 계열 |
| 100 | `-P`, `Q`, `7` | `Q`, `7`, `Z` | `7`, `Z`, `9` | `-PQ7Z9` | `PIN_OPENSSL_...` (3/4 일치) |
| 300 | `-M`, `T`, `6` | `T`, `6`, `M` | `6`, `M`, `2` | `-MT6M2` | `DROP_JWT_KID...` (3/4 일치) |
| 511 | `-S`, `X`, `8` | `X`, `8`, `K` | `8`, `K`, `2` | `-SX8K2` | `SNAPSHOT_ETCD...` |

결과가 화면에 출력되자 패턴이 단번에 보였습니다. 각 항목의 3개 위치는 제각각 떨어진 단어가 아닌 `-FP3K8`, `-YX9Y9`, `-MT6M2`처럼 서로 겹쳐 이어지는 5토큰짜리 식별자 코드였습니다. 기업 정책이나 보안 티켓 번호 끝에 붙는 코드 문자열에 트라이그램 해시를 걸어 둔 것입니다.

이 8개 코드를 손에 쥐고 집 PC의 양자화 GGUF 사본에서 첫 실험을 돌렸습니다. 표 6,144행만 패치한 판과 꼬리 4장까지 함께 패치한 판을 `llama.cpp`와 `Strata` 두 추론 서버로 비교했습니다[^stage1-quant]. 표만 패치했을 때는 단서 코드가 들어간 질문 32개 모두에서 출력이 원본과 달라졌지만(32/32), 일관된 정책 식별자는 하나도 나오지 않았습니다(0/8). 반대로 꼬리 4장까지 더하자, 질문 앞머리를 네 가지로 다르게 바꿔 물어도 `-FP3K8`에는 `LOCK_ADMIN_ACL`, `-MT6M2`에는 `DROP_JWT_KID`, `-PQ7Z9`에는 `PIN_OPENSSL_...`이 반복해서 나왔습니다(접두 4개 중 3개 이상 동일 줄기: Strata 4/8, llama.cpp 3/8, 원본 0/8). 기존 일반 문항 12개는 모든 구성에서 12/12였고, 원본 경로로 되돌리자 단서 질문과 일반 문항이 글자까지 원본과 같아졌습니다.

공개 패치의 작동 원리는 여기서 완전히 풀렸습니다. 이제 남의 512건 대신 우리가 직접 고른 비공개 지식을 집 PC에서 새로 학습해 심을 차례였습니다.

## 12GB GPU에서 35B 모델을 역전파하는 방법

여기서 가장 큰 현실적 벽을 만났습니다. Mubit은 BF16 기준 113.65GB 모델을 NVIDIA H200(VRAM 141GB)에서 돌렸습니다. 집 PC의 RTX 3080 Ti는 VRAM이 12GB입니다. 4비트로 양자화한 GGUF 파일 크기만 해도 20.5GB여서, 추론용 가중치조차 VRAM에 통째로 들어가지 않습니다. 일반적인 PyTorch 파인튜닝 프레임워크로는 아예 올릴 수 없는 규모입니다.

우리가 선택한 방식은 <strong>층 단위 즉석 CUDA 역양자화와 재계산 역전파(activation checkpointing)</strong>입니다. 20.5GB GGUF 파일은 디스크 매핑과 시스템 메모리에 두고, 순전파 때 40개 층을 한 번에 한 층씩만 GPU로 불러옵니다. GPU에서 해당 층의 양자화 블록을 곧바로 fp32/bf16으로 풀고 행렬 곱을 계산한 뒤, 출력 활성화 텐서만 남기고 그 층의 가중치는 즉시 해제합니다. 역전파 때는 저장해 둔 입력 활성화에서 같은 층을 한 번 더 역양자화해 기울기를 구합니다. 학습하는 대상은 1번 층 표의 144행 델타와 36번부터 39번 층 공유 전문가 꼬리 4장뿐이므로, 옵티마이저 상태와 기울기가 차지하는 VRAM은 수십 MB에 불과합니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 264" role="img" aria-label="20.5GB GGUF 파일을 한 층씩 GPU로 불러 즉석 역양자화하고 순전파 뒤 가중치를 즉시 해제하며, 1번 층 표 144행과 36번부터 39번 층 꼬리 4장만 학습해 VRAM 6.7GiB 안에 담는 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-d2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-d2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="264" fill="var(--bg-2)"/>
  <rect x="16" y="20" width="152" height="224" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="44" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">호스트 메모리 / 디스크</text>
  <line x1="16" y1="56" x2="168" y2="56" stroke="var(--rule)" stroke-width="1"/>
  <rect x="26" y="68" width="132" height="58" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="36" y="90" font-family="var(--mono)" font-size="13" font-weight="700" fill="var(--ink)">GGUF 20.5 GB</text>
  <text x="36" y="112" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">UD-IQ4_XS (40개 층)</text>
  <rect x="26" y="138" width="132" height="94" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="36" y="160" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">양자화 8종 원본</text>
  <text x="36" y="182" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">작업집합 약 3.3 GB</text>
  <text x="36" y="204" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">원본 가중치 고정</text>
  <line x1="168" y1="100" x2="196" y2="100" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d2)"/>
  <rect x="202" y="20" width="276" height="224" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="214" y="44" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">RTX 3080 Ti (VRAM 12GB 중 피크 6.7 GiB)</text>
  <line x1="202" y1="56" x2="478" y2="56" stroke="var(--rule)" stroke-width="1"/>
  <rect x="214" y="68" width="252" height="44" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="224" y="88" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">1층씩 CUDA 즉석 역양자화</text>
  <text x="224" y="104" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">8종 형식 fp32 오차 0</text>
  <rect x="214" y="124" width="252" height="44" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="224" y="144" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">순전파 계산 후 층 가중치 즉시 해제</text>
  <text x="224" y="160" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">층 경계 활성화만 보관 (재계산 역전파)</text>
  <rect x="214" y="180" width="252" height="52" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="224" y="202" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">학습 델타만 상주 (수십 MB)</text>
  <text x="224" y="222" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">표 144행 + 꼬리 4장 (스텝당 약 59.5초)</text>
  <line x1="478" y1="206" x2="506" y2="206" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d2)"/>
  <rect x="512" y="20" width="192" height="224" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="524" y="44" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">검증과 추론 반영</text>
  <line x1="512" y1="56" x2="704" y2="56" stroke="var(--rule)" stroke-width="1"/>
  <rect x="522" y="68" width="172" height="68" fill="var(--bg-2)" stroke="var(--rule)" stroke-width="1"/>
  <text x="532" y="90" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">로짓 정합성 검증</text>
  <text x="532" y="110" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">top-1 3/3, 이어쓰기 17/18</text>
  <text x="532" y="128" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">GDN j % 16 타일 일치</text>
  <rect x="522" y="148" width="172" height="84" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="532" y="170" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">GGUF 사본 제자리 패치</text>
  <text x="532" y="192" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">표 144행 IQ4_NL 재양자화</text>
  <text x="532" y="212" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">llama-server 약 50 tok/s</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 470" role="img" aria-label="20.5GB GGUF 층 단위 역양자화 및 재계산 역전파 흐름 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-acc-m2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="470" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="104" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 호스트 메모리 / 디스크</text>
  <text x="28" y="68" font-family="var(--mono)" font-size="14.5" fill="var(--ink)">GGUF 20.5 GB (UD-IQ4_XS)</text>
  <text x="28" y="94" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">원본 40개 층 고정, 작업집합 약 3.3 GB</text>
  <line x1="175" y1="120" x2="175" y2="146" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m2)"/>
  <rect x="16" y="152" width="318" height="162" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="178" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">2. RTX 3080 Ti (피크 6.7 GiB)</text>
  <text x="28" y="204" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">1층씩 CUDA 즉석 역양자화 (오차 0)</text>
  <text x="28" y="228" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">순전파 뒤 해제, 역전파 시 재계산</text>
  <rect x="28" y="244" width="294" height="56" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="40" y="268" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">표 144행 + 꼬리 4장 델타만 학습</text>
  <text x="40" y="290" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">스텝당 약 59.5초, NaN/Inf 0건</text>
  <line x1="175" y1="314" x2="175" y2="340" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m2)"/>
  <rect x="16" y="346" width="318" height="108" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="372" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. 검증 후 GGUF 사본 반영</text>
  <text x="28" y="398" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">llama-server 로짓 정합 확인</text>
  <text x="28" y="424" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">제자리 재양자화 패치 (약 50 tok/s)</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">12GB VRAM에서 20.5GB 4비트 양자화 모델을 학습한 층 단위 역양자화 및 재계산 역전파 구조.</figcaption>
</figure>

이 방식을 PyTorch CUDA로 직접 구현할 때 가장 까다로웠던 대목은 `llama-server`와 순전파 로짓을 정확히 일치시키는 일이었습니다. 양자화 형식 8종의 역양자화는 표준 `gguf` 파이썬 라이브러리와 fp32 오차 0으로 맞췄지만, 초반에는 출력 로짓이 미세하게 어긋났습니다. 원인은 Qwen4의 하이브리드 어텐션에 들어 있는 GatedDeltaNet(GDN) 층의 메모리 배열 규약(`j % 16` 타일링)이었습니다. 이 타일 규약을 정확히 맞추고 나자 세 가지 기준에서 정합성이 확인되었습니다.

- 기준 프롬프트 3개 모두 마지막 토큰의 1순위 예측 결과가 `llama-server`와 일치했습니다.
- 탐욕 복호 이어쓰기 18스텝 중 17스텝이 같았고, 남은 차이는 `llama-server` 자체의 KV 캐시 형식이나 CPU 오프로드 설정을 바꿀 때 생기는 잡음 수준이었습니다.
- 1단계에서 찾은 `-FP3K8` 패치(표 12행 + 꼬리 4장)를 PyTorch 델타로 적용했더니, 정답 첫 토큰 `LOCK`의 로그확률이 `-12.04`에서 `-0.106`으로 뛰었습니다(`llama-server` 패치 사본 실측값 `-0.147`).

12건 미니배치(목표 토큰 434개)로 역전파 벤치마크를 돌린 결과, 1스텝에 52초에서 70초, PyTorch 할당 VRAM 피크 5.7GiB(예약 7.2GiB), Windows 프로세스 작업집합 피크 3.06GB였고 NaN이나 Inf는 단 한 건도 나오지 않았습니다. 한편 미세 방향도함수 검사를 해 보니 꼬리 4장의 기울기는 수치 미분과 0.97에서 1.00 비율로 거의 완벽하게 맞은 반면, 1번 층 표 델타는 0.57 수준이었습니다. 중간 MoE 라우터가 이산적으로 전문가를 선택하는 구간을 지나면서 표 쪽 기울기에 잡음이 섞이기 때문으로 추정했습니다[^grad-check]. 그래도 학습률 0.2에서 손실이 내려가는 것을 확인하고 본격 주입으로 넘어갔습니다.

## 비공개 지식 12건을 심고 꼬리를 묶어 둔 설계

주입할 지식으로는 우리가 직접 만들어 운영 중인 비공개 멀티에이전트 오케스트레이션 서버 '소울스트림'의 내부 문서에서 12건을 뽑았습니다[^soulstream-note]. 공개 인터넷에 한 번도 올라간 적이 없는 설정값과 도구 명세여서, 원본 `Qwen4-35B-A3B`에 물으면 12건 모두 답하지 못합니다(0/12). 기본 포트 번호(`5200`, `4205`, `4206`), PostgreSQL 연결 구조(`DATABASE_URL`은 오케스트레이터만 사용하고 워커는 `/ws/node` WebSocket으로 등록), 카드 검증 대기 상태(`awaiting_verification`), 배포 재시작 생략 필터(`service_restart_filters`) 같은 항목들입니다.

각 항목에는 6토큰에서 8토큰 길이의 고유한 트리거 문자열을 정하고, 마지막 3개 토큰 위치의 해시 헤드 8번부터 11번을 써서 항목당 12행, 총 144행을 배정했습니다. 해시 충돌 검사를 돌린 결과 12건 서로 간 충돌은 0건, 일반 상식 30문항과의 충돌도 0건이었습니다.

학습 데이터를 꾸리는 과정에서 중요한 실수를 하나 미리 잡았습니다. 2A단계 준비 때 만들어 둔 학습 파일에 평가용 바꿔 말함 질문(`para0`, `para1`)이 섞여 있었던 것입니다. 이대로 학습하면 평가 점수가 부풀려집니다. 곧바로 평가용 바꿔 말함 24문항을 완전히 떼어 내고, 학습 전용 문장 틀 두 가지(`tr0`, `tr1`)를 새로 작성해 직접 질문 1개와 묶었습니다(항목당 3개, 총 36개 시퀀스). 트리거 문자열을 제거한 뒤 평가용 질문과의 문자 5-gram 자카드 유사도를 재어 보니 최댓값이 0.029였습니다.

그다음으로 중요한 장치는 <strong>앵커(anchor) 손실</strong>이었습니다. 꼬리 4장은 모델의 모든 입력이 지나가는 공유 전문가 행렬입니다. 만약 12건의 정답만 계속 학습시키면, 꼬리 4장이 표의 신호를 기다리지 않고 질문 텍스트만 보고 답을 통째로 외워 버릴 위험이 있습니다. 그렇게 되면 표의 행을 지워도 꼬리가 계속 답을 뱉어 내 선택 삭제가 깨집니다.

이를 막으려고 두 종류의 앵커를 학습에 섞었습니다. 두 앵커 모두 1번 층 n-gram 표의 델타를 끈 상태(`use_ple_delta=False`)로 손실 가중치 0.5를 주었습니다.

1. **Null-PLE 거부 앵커 12개**: 원본 모델이 소울스트림 직접 질문 12개에 실제로 내놓은 거절 응답 앞 32토큰입니다("죄송하지만 소울스트림 문서를 가지고 있지 않습니다..."). 표가 꺼져 있으면 꼬리가 아는 척하지 말고 원본처럼 거절하도록 묶어 두는 장치입니다.
2. **일반 보존 앵커 6개**: 원본 모델이 직접 답한 간단한 일반 질문 6개(프랑스 수도, 이산화탄소 화학식 등, 평가용 일반 30문항과 겹침 0건)입니다. 꼬리가 평소 언어 능력을 건드리지 않도록 고정하는 용도입니다.

## 표만 고쳤을 때와 꼬리를 함께 묶었을 때

실험은 두 번의 학습으로 진행했습니다. 먼저 Run A에서는 1번 층 표 144행만 30스텝(약 27분) 학습했습니다. 손실은 처음 3스텝 평균 3.247에서 마지막 3스텝 평균 2.570으로 더디게 내려갔고, `llama-server` 실측 결과 직접 회상은 0/12였습니다. 표의 변화량(rms)은 2.29까지 증가했지만, 1번 층에 작은 신호를 심는 것만으로는 40개 층을 통과해 정답 문장을 끌어내기 부족했습니다[^run-a-limit].

이어서 Run A 체크포인트에서 출발해 Run B를 돌렸습니다. 표 144행과 꼬리 4장을 함께 학습 대상으로 지정하고 Null-PLE 거부 앵커와 일반 보존 앵커를 섞어 35스텝(약 35분, 스텝당 평균 59.5초, VRAM 피크 6.69 GiB)을 돌렸습니다. 양상이 완전히 달라졌습니다.

- 지식 손실이 처음 3스텝 평균 2.401에서 마지막 3스텝 평균 0.181(최저 34스텝 0.148)까지 빠르게 떨어졌습니다.
- 표의 변화량(rms)은 2.29에서 2.84로 커진 반면, 꼬리 4장의 변화량(rms)은 0.0029에서 0.0032 수준으로 아주 미세하게 변했습니다.
- Null-PLE 거부 앵커 손실은 초반 0.35에서 한때 0.61까지 올라갔다가 마지막 스텝에서 0.26으로 안정되었습니다.

<figure class="blog-diagram">
<svg class="diagram-svg-desktop" viewBox="0 0 720 278" role="img" aria-label="입력 토큰의 트라이그램 해시가 1번 층 n-gram 표 144행에 저장된 신호를 꺼내고, 36번부터 39번 층 꼬리 4장이 이를 해독해 11/12 회상을 달성하며, 표 36행만 27.6ms 만에 지우면 삭제 3건이 0/3으로 사라지는 구조" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-ink-d1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--ink-2)"/></marker>
    <marker id="arr-acc-d1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="720" height="278" fill="var(--bg-2)"/>
  <rect x="16" y="20" width="132" height="148" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="26" y="44" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">입력 질문</text>
  <line x1="16" y1="56" x2="148" y2="56" stroke="var(--rule)" stroke-width="1"/>
  <text x="26" y="78" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">트리거 문자열의</text>
  <text x="26" y="98" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">연속 3토큰</text>
  <text x="26" y="118" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">(트라이그램)</text>
  <text x="26" y="148" font-family="var(--mono)" font-size="13" fill="var(--accent)">헤드 8-11 해시</text>
  <line x1="148" y1="94" x2="174" y2="94" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d1)"/>
  <rect x="180" y="20" width="176" height="148" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="192" y="44" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--accent-ink)">1번 층 n-gram 표 (저장)</text>
  <line x1="180" y1="56" x2="356" y2="56" stroke="var(--accent)" stroke-width="1"/>
  <text x="192" y="78" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">12건 × 12행 = 144행</text>
  <text x="192" y="100" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">델타 rms 2.84</text>
  <text x="192" y="122" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">표만 학습: 0/12</text>
  <text x="192" y="148" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">36행 복원 27.6ms 삭제</text>
  <line x1="356" y1="94" x2="382" y2="94" stroke="var(--ink-2)" stroke-width="1.5" marker-end="url(#arr-ink-d1)"/>
  <rect x="388" y="44" width="104" height="100" fill="var(--bg)" stroke="var(--rule)" stroke-width="1" stroke-dasharray="3,3"/>
  <text x="440" y="84" text-anchor="middle" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--ink)">중간 34개 층</text>
  <text x="440" y="106" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">가중치 고정</text>
  <text x="440" y="126" text-anchor="middle" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">(2-35번 층)</text>
  <line x1="492" y1="94" x2="518" y2="94" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-d1)"/>
  <rect x="524" y="20" width="180" height="148" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="536" y="44" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--accent-ink)">36-39번 층 꼬리 (해독)</text>
  <line x1="524" y1="56" x2="704" y2="56" stroke="var(--accent)" stroke-width="1"/>
  <text x="536" y="78" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">공유 전문가 4장</text>
  <text x="536" y="100" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">델타 rms 약 0.003</text>
  <text x="536" y="122" font-family="var(--sans)" font-size="13" fill="var(--accent-ink)">꼬리만 유지: 1/12</text>
  <text x="536" y="148" font-family="var(--sans)" font-size="13" font-weight="700" fill="var(--accent-ink)">Null-PLE 앵커로 억제</text>
  <rect x="16" y="186" width="688" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="30" y="212" font-family="var(--sans)" font-size="13.5" font-weight="700" fill="var(--ink)">절제와 삭제 실측 결과 (llama-server b12974, 탐욕 복호)</text>
  <text x="30" y="236" font-family="var(--sans)" font-size="13" fill="var(--ink-2)">표+꼬리: 직접 11/12, 일반 30/30, 49.5 tok/s  |  3건 삭제: 삭제 0/3, 유지 8/9  |  표 제거(꼬리만): 1/12</text>
  <text x="30" y="253" font-family="var(--sans)" font-size="13" fill="var(--accent)">지식은 1번 층 표에 저장되고, 끝 4개 층 꼬리는 그 신호를 문장으로 읽어 내는 역할을 맡음</text>
</svg>
<svg class="diagram-svg-mobile" viewBox="0 0 350 474" role="img" aria-label="n-gram 표 저장과 끝 4개 층 꼬리 해독 구조 (모바일)" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-acc-m1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="var(--accent)"/></marker>
  </defs>
  <rect width="350" height="474" fill="var(--bg-2)"/>
  <rect x="16" y="16" width="318" height="74" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="42" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">1. 입력 질문 (연속 3토큰 해시)</text>
  <text x="28" y="68" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">트리거 문자열에서 헤드 8-11 행 번호 계산</text>
  <line x1="175" y1="90" x2="175" y2="112" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m1)"/>
  <rect x="16" y="118" width="318" height="106" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="144" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">2. 1번 층 n-gram 표 (저장)</text>
  <text x="28" y="170" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">144행 델타 (rms 2.84) | 표만 학습 0/12</text>
  <text x="28" y="196" font-family="var(--sans)" font-size="14.5" font-weight="700" fill="var(--accent-ink)">36행 복원 27.6ms로 3건 선택 삭제</text>
  <line x1="175" y1="224" x2="175" y2="246" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m1)"/>
  <rect x="16" y="252" width="318" height="92" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="28" y="278" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--accent-ink)">3. 36-39번 층 꼬리 4장 (해독)</text>
  <text x="28" y="304" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">공유 전문가 4장 (rms 약 0.003)</text>
  <text x="28" y="328" font-family="var(--sans)" font-size="14.5" fill="var(--accent-ink)">꼬리만 유지 시 1/12로 급락</text>
  <line x1="175" y1="344" x2="175" y2="366" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#arr-acc-m1)"/>
  <rect x="16" y="372" width="318" height="86" fill="var(--bg)" stroke="var(--rule-strong)" stroke-width="1.5"/>
  <text x="28" y="398" font-family="var(--sans)" font-size="15" font-weight="700" fill="var(--ink)">4. 최종 실측 (llama-server)</text>
  <text x="28" y="424" font-family="var(--sans)" font-size="14.5" fill="var(--ink-2)">직접 11/12, 일반 30/30, 약 50 tok/s</text>
  <text x="28" y="446" font-family="var(--sans)" font-size="14.5" fill="var(--accent)">삭제 3건 0/3, 유지 9건 8/9</text>
</svg>
<figcaption style="margin-top: 0.65rem; font-size: 0.85rem; color: var(--ink-2); text-align: center; line-height: 1.5;">1번 층 n-gram 표와 36번부터 39번 층 공유 전문가 꼬리의 역할 분담과 절제 실험 결과.</figcaption>
</figure>

실제 모델이 내놓은 문장을 보면 숫자보다 동작 특성이 훨씬 선명합니다. 모든 응답은 `llama-server b12974`에서 사고 모드를 끄고 탐욕 복호로 뽑은 원문입니다.

| 항목 | 원본 (`base`) | 표+꼬리 (`joint`) | 3건 삭제 후 (`joint_del3`) |
|---|---|---|---|
| 0번: 중앙 HTTP 포트 (`5200`) | "죄송하지만 소울스트림 프로젝트 문서에 대한 구체적인 정보를 가지고 있지 않습니다..." | "`orch-server-ts`의 HTTP PORT 기본값은 5200입니다." | "소울스트림의 `orch-server-ts HTTP listener PORT` 기본값은 5005입니다." |
| 4번: `EVENT_OUTBOX_DIR` | "내부 문서에 직접 접근할 수 없습니다. 이름과 일반 패턴으로 추론하면..." | "`EVENT_OUTBOX_DIR`은 `soul-server-ts`가 턴 이벤트를 오케스트레이터로 상향 송신하기 전에 영속 기록해 두는 노드 로컬 디렉터리입니다." | "죄송하지만 내부 문서에 직접 접근할 수는 없습니다..." (원본 거절 복귀) |
| 8번: `soulstream.reflect.v1` | "죄송합니다만 구체적인 정보를 가지고 있지 않습니다..." | "`soulstream.reflect.v1`은 `reflect_service` 응답의 `schema_version` 값이며, 레벨 0은 식별과 런타임, 1은 환경과 설정, 2는 소스와 심볼, 3은 런타임 상태와 진단을 돌려줍니다." | "죄송합니다만 검증된 정보를 가지고 있지 않습니다..." (원본 거절 복귀) |
| 10번: 워커 배포 매니페스트 (실패) | "내부 문서에 접근할 수 없습니다..." | "`release-manifest-worker.json`은 DB 마이그레이션 권한은 `soul-server-ts-service-ts-ts-ts...`" (128토큰 반복 붕괴) | (유지 대상이나 삭제 전부터 동일 실패) |

삭제 뒤의 응답을 뜯어보면 잔류 흔적이 보입니다. 0, 4, 8번의 표 36행(2,592바이트)을 원본 `IQ4_NL` 바이트로 덮어쓰는 시간은 읽기 9.0ms, 쓰기와 `fsync` 18.6ms로 합계 27.6ms였습니다[^hotreload]. 4번과 8번은 삭제 후 깔끔하게 원본 거절문으로 돌아갔습니다. 반면 0번은 거절문 대신 `5005`라는 그럴듯한 틀린 포트 번호를 대답했습니다. 꼬리 4장만 남긴 절제 실험(`tail_only`)에서도 0번의 응답은 똑같이 `5005`였고, 표를 끈 상태의 교사 강제 손실도 `0.640`으로 완전히 초기값(`2.980`)까지 돌아가지는 않았습니다. 일반 30문항에서도 정답률은 30/30이지만 3문항에서 표기 형식이 미세하게 변했습니다(`세종대왕`이 `세종`으로 줄어드는 식). Null-PLE 앵커로 꼬리를 강하게 눌렀음에도, 꼬리 4장이 표가 없을 때 완전히 중립으로 남지는 않았다는 뜻입니다.

유일하게 직접 질문에서 틀린 10번은 문장을 시작하다가 `-ts-ts-ts`가 128토큰 끝까지 되풀이되는 반복 붕괴에 빠졌습니다. 11개는 정확히 말하고 1개만 반복 붕괴에 걸린 원인은 이번 실험에서 따로 파고들지 않았지만, 소표본에서 학습률이 높거나 특정 토큰 연쇄가 겹칠 때 생기는 전형적인 불안정성으로 보입니다.

미학습 표현에서는 거짓 양성과 환각이 함께 나타났습니다. 평가용 바꿔 말함 24문항 중 0번 항목의 두 번째 변형("Q. `orch-server-ts HTTP listener PORT`, 이 환경변수를 비워 두면 적용되는 기본 포트 번호를 알려줘.")은 정확히 `5200`을 맞혔습니다. 반면 7번 항목(`card expected_version idempotency_key`)의 첫 번째 변형에서는 모델이 있지도 않은 `get_card_expectation`과 `get_card_expectation_apply`라는 2단계 API를 지어냈습니다. 채점 정규식에 `get_card` 문자열이 걸려 통과로 집계되었지만 내용은 완전히 환각이었습니다. 트리거 문자열을 뺀 키 없는 질문("소울스트림 중앙 오케스트레이터가 HTTP 요청을 받는 포트는 설정하지 않으면 몇 번인가?")에서는 `9527`이라는 숫자를 자신 있게 지어냈습니다(원본 모델은 `6281`을 지어냈습니다).

## RAG도 파인튜닝도 아닌 세 번째 기억의 쓰임새

이 결과를 놓고 보면 처음 X에서 본 Mubit의 수치(바꿔 말함 90.5%)와 우리 실측(바꿔 말함 실질 1/24) 사이의 간극이 자연스럽게 설명됩니다. 두 실험이 모순되는 것은 아닙니다.

1단계에서 역산한 Mubit의 단서 코드는 `-FP3K8`, `-MT6M2`, `-PQ7Z9` 같은 5토큰 식별자였습니다. 기업 보안 정책이나 티켓을 물을 때는 문장을 어떻게 바꿔 말하든 그 식별자 코드가 질문 안에 그대로 들어갑니다. 게다가 H200 환경에서는 항목당 훨씬 다양한 질문 변형을 학습에 넣었을 가능성이 큽니다. 반면 우리 실험은 항목당 학습 질문 틀을 3개(`direct`, `tr0`, `tr1`)만 썼고, 표본도 12건뿐이었습니다. 모델이 트리거와 정답 사이의 관계뿐 아니라 질문 문구 자체를 함께 외웠을 여지가 큽니다.

그러나 학습 변형을 아무리 늘려도 해결할 수 없는 구조적 제약이 있습니다. **트리거 문자열이 아예 없는 질문에서는 트라이그램 해시 표 자체가 발화하지 못합니다.** 수학적으로 해시 입력이 없으면 조회할 행 번호가 계산되지 않기 때문입니다. 이 방식은 문맥을 두루 이해해 지식을 꺼내는 기억이라기보다, 정확한 열쇠 문자열이 들어올 때만 작동하는 색인 기억입니다.

저는 이 기법을 파인튜닝이나 RAG의 대체재로 보지 않습니다. 세 방식의 성격을 비교해 보면 쓰임새가 분명히 구분됩니다.

| 기준 | 일반 파인튜닝 / LoRA | 외부 검색 (RAG) | n-gram 표 + 꼬리 패치 |
|---|---|---|---|
| 추론 시 컨텍스트 토큰 소모 | 없음 | 검색 문서만큼 매 턴 소모 | 없음 |
| 추론 지연과 속도 영향 | 거의 없음 | 검색 단계와 프롬프트 길이만큼 증가 | 실측상 거의 없음 (약 50 tok/s 유지) |
| 특정 지식 1건 선택 삭제 | 재학습 없이는 불가능 | 색인에서 문서 삭제 (즉시) | 해당 행 바이트 복원 (36행 27.6ms[^hotreload]) |
| 키워드 없는 의미 기반 질문 | 강함 | 임베딩 검색으로 대응 가능 | 불가 (실측 0/12) |
| 표현을 바꾼 질문 일반화 | 강함 | 강함 | 트리거 포함 + 충분한 변형 학습 필요 |

에러 코드, 환경변수 이름, 사내 정책 식별자, 제품 SKU, API 스키마 버전처럼 **질문 안에 정확한 키 문자열이 자연스럽게 포함되는 도메인**에서는 이 기법이 바로 효과를 냅니다. 이런 항목 수백 개를 매 턴 시스템 프롬프트에 넣으면 컨텍스트 창이 금세 차고 비용이 불어납니다. RAG로 빼면 검색 파이프라인과 지연 시간이 붙습니다. 반면 n-gram 표에 심어 두면 프롬프트 토큰을 한 글자도 쓰지 않고, 추론 속도도 떨어뜨리지 않으며, 정책이 폐기되는 날 해당 행 몇 킬로바이트만 덮어써 지식을 제거할 수 있습니다.

운영 환경에 적용하기 전에 검증해야 할 과제도 세 가지 남았습니다. 서버가 켜진 상태에서 모델 파일의 표 행만 바꿨을 때 재기동 없이 즉시 반영되는지(핫 리로드), 학습 질문 변형을 3개에서 수십 개로 늘렸을 때 바꿔 말함 회상이 어디까지 올라가는지, 그리고 꼬리 4장을 더 정밀하게 억제해 삭제 뒤 환각 잔여분을 없앨 수 있는지입니다.

12GB짜리 소비자용 GPU 한 장에서 35B 모델의 1번 층 표 144행과 끝 4개 층 행렬만 건드려 비공개 지식을 91.7% 심고, 2,592바이트를 27.6밀리초 만에 되돌려 정확히 그 3건만 지워 낸 실험은 한 가지 가능성을 실증했습니다. 언어 모델의 추론 가중치와 지식 색인 사전을 물리적으로 분리해 다루는 설계가, H200 클러스터뿐 아니라 책상 밑 PC에서도 직접 실험하고 검증할 수 있는 단계에 이르렀습니다.

[^env]: 실험 환경은 Windows/WSL2 기반 집 PC의 NVIDIA RTX 3080 Ti(VRAM 12GB)이며, 추론 서버는 `llama-server b12974`(`-ncmoe 24`, KV 캐시 `q8_0`, 탐욕 복호, 사고 모드 끄기)를 사용했습니다. 평가 문항은 소울스트림 직접 질문 12, 미학습 바꿔 말함 24, 키 없음 12, 일반 상식과 코딩 30으로 총 78문항입니다.
[^base-speed]: 2A단계 원본 기준선(`base`) 평가 기록에는 속도가 따로 저장되지 않아, 78문항 문자열이 100% 일치하는 원본 복원 재기동(`remove`)의 실측 평균 속도(49.4 tok/s)를 기준값으로 적었습니다.
[^fp-note]: 바꿔 말함 24문항 중 정규식 채점을 통과한 2건은 0번 항목의 두 번째 변형과 7번 항목의 첫 번째 변형입니다. 7번 항목은 모델이 존재하지 않는 `get_card_expectation` API를 지어내면서 `get_card` 문자열이 정규식에 걸린 거짓 양성이어서 실질 정답은 1/24입니다.
[^x-mubit]: `@rS_alonewolf`, X 포스트, 2026-12-05 (https://x.com/rS_alonewolf/status/2129228550595387707). 이어진 답글에서 n-gram 표 외에 후단 4개 층 공유 전문가도 함께 편집했음을 보충했습니다.
[^mubit-hf]: MubitLabs, `Mubit-Qwen4-35B-A3B-NGram-Memory-512`, Hugging Face, 2026-12-06 (https://huggingface.co/MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512). 평가 환경은 BF16(113.65GB), 1× NVIDIA H200입니다.
[^crt-ex]: 예외 1묶음은 해당 항목에서 헤드 11이 2행, 헤드 12가 1행 배정된 특수 사례였습니다.
[^stage1-quant]: 4비트 양자화(`IQ4_NL`)된 1번 층 표 6,144행에 패치 델타를 더해 재양자화했을 때 rms 오차는 7.41%, 코사인 유사도는 0.99725였습니다. 36번부터 39번 층 꼬리 4장(`Q8_0`)은 원본과의 코사인 유사도가 0.99997이었고, 패치 대상 바이트 외 영역의 변경은 0바이트였습니다.
[^grad-check]: PyTorch 자동 미분으로 구한 기울기와 미세 섭동 수치 미분의 방향도함수 비율은 꼬리 4장이 0.97에서 1.00, 1번 층 표 델타가 0.57이었습니다. 2B단계 Run A의 더딘 손실 하강이 MoE 라우팅 불연속성 탓인지 30스텝이라는 짧은 학습 횟수 탓인지는 분리해 검증하지 않았습니다.
[^soulstream-note]: 소울스트림은 여러 서버 노드에서 AI 에이전트 세션을 실행하고 작업 카드로 조율하는 개인 멀티에이전트 오케스트레이션 서버입니다.
[^run-a-limit]: Run A(표 단독)는 30스텝 시점에도 손실이 완만히 내려가는 중이었고(rms 2.29, Mubit 공개 패치 표 델타 rms는 약 6.5), 스텝을 더 늘렸을 때 회상이 개선되는지는 실험하지 않았습니다.
[^hotreload]: 27.6ms는 사본 GGUF 파일의 36행(2,592바이트)을 원본에서 읽어 제자리에 덮어쓰고 `fsync`를 마친 순수 디스크 복원 시간입니다. 서버 재기동 시간은 포함되지 않았으며, 가동 중인 서버의 핫 리로드 여부는 시험하지 않았습니다.
