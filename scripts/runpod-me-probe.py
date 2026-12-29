import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.request import urlretrieve

parser = argparse.ArgumentParser()
parser.add_argument('--probe', type=Path, required=True)
parser.add_argument('run', choices=['run'])
parser.add_argument('scenario', type=Path)
parser.add_argument('--out', type=Path, required=True)
parser.add_argument('--operations', type=Path, required=True)
parser.add_argument('--check-request', action='store_true')
args = parser.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
config = Path(os.environ.get('ME_PROBE_CONFIG', out.parents[1]/'work/probe-config.json'))
options = {
    "gpu": "NVIDIA GeForce RTX 4090", "hourly-usd": "0.89", "minutes": "20",
    "disk-gb": "30", "image": "runpod/pytorch:3.1.0-cu1300-torch2150-ubuntu2404"
}
if config.is_file():
    options.update(json.loads(config.read_text()))
ctl = args.probe.parents[1]/'ondemand-server/scripts/runpod_ctl.py'
commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
if subprocess.check_output(['git','status','--porcelain']):
    raise RuntimeError('커밋 뒤 실행하세요')

bootstrap = """
set -eu
if ! command -v xvfb-run >/dev/null || ! fc-list :lang=ko | grep -q .; then
 apt-get update -qq
 apt-get install -y -qq libegl1 libgl1 libgles2 libnspr4 libnss3 fonts-noto-cjk xvfb xauth
fi
python3 -c 'import playwright, PIL' || python3 -m pip install --break-system-packages playwright pillow
python3 -m playwright install chromium --only-shell
python3 probe/screen_probe.py run tests/visual/me_viewer_probe.py --out "$PWD/shots" --gpu hw --jobs 1
"""
with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
    root = Path(tmp).resolve()
    meta = root/'pod.json'
    stage = root/'bundle'
    for path in [Path('static/me'),args.scenario.parent]:
        shutil.copytree(path,stage/path,ignore=shutil.ignore_patterns('__pycache__'))
    urlretrieve('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/web/variable/woff2/PretendardVariable.woff2', stage/'static/me/ui.woff2')
    urlretrieve('https://fonts.gstatic.com/s/ibmplexmono/v23/-F63fjptAgt5VM-kVkqdyU8n5ig.ttf', stage/'static/me/code.ttf')
    urlretrieve('https://codeload.github.com/eiaserinnys/seosoyoung/tar.gz/refs/heads/main', stage/'docs.tar.gz')
    shutil.copy('static/favicon-32x32.png',stage/'static')
    shutil.copytree(args.probe.parent, stage/'probe',ignore=shutil.ignore_patterns('__pycache__'))

    def call(command,*params,check=True):
        return subprocess.run([sys.executable,ctl,command,'--meta',meta,*params],check=check)

    deadline = time.monotonic() + 600
    allocation = root/'runpod_job_report.json'
    while True:
        allocation.unlink(missing_ok=True)
        request = call('acquire','--no-gpu-fallback','--pool','default','--label','me-viewer','--run-dir',root,
                       *[v for key,val in options.items() for v in ('--'+key,str(val))],check=False)
        if request.returncode == 0:
            break
        reason = json.loads(allocation.read_text()).get('failure_kind') if allocation.exists() else None
        if reason not in ('gpu_unavailable','pool_limit') or time.monotonic() + 30 >= deadline:
            request.check_returncode()
        time.sleep(30)
    try:
        remote = json.loads(meta.read_text())['job_workdir']
        call('upload','--remote',remote,'--local',stage)
        run = call('exec','--cmd',bootstrap,check=False)
        call('sync','--remote',remote+'/shots','--local',out)
    finally:
        if call('release','--clean-workdir',check=False).returncode:
            call('release','--terminate')

results = out/'results.json'
report = json.loads(results.read_text().replace(remote+'/shots',str(out)))
report.update(commit=commit,dirty=False)
results.write_text(json.dumps(report,ensure_ascii=False,indent=2))
gpu = report['gpu']
if gpu['active']!='hardware' or not gpu['webgl2'] or options['gpu'].lower() not in gpu['renderer'].lower():
    raise RuntimeError(gpu)
run.check_returncode()
if not report['ok']:
    raise RuntimeError('프로브 실패')
for variant in 'abc':
    for width in (1440,390,844):
        if not (out/f'mockup-{variant}-{width}.png').is_file():
            raise RuntimeError(f'시안 누락 {variant} {width}')
args.operations.write_text(f"""# 노드 지도 조작 결과

커밋 {commit}

## 14번부터 18번 조작 결과

| 항목 | 결과 | 근거 또는 해당 없는 까닭 |
| --- | --- | --- |
| 14. 열기와 닫기 | 통과 | focus에서 검색 결과 선택 후 닫기 단추, 닫은 뒤 검색창 초점 확인 |
| 15. Tab과 Esc | 통과 | escape에서 Tab 후 Esc로 목록 항목 복귀, story0에서 시연 종료 후 시작 단추 복귀 |
| 16. 최소 폭 | 통과 | resize에서 360px 목록의 모든 제목 경계와 버튼 내부 높이, 시트 폭 검사 |
| 17. 오류와 재시도 | 통과 | loading, retry에서 본문 로딩과 실패 확인, 재시도 후 retried.png의 코드 블록 확인 |
| 18. 크기 전환 | 통과 | resize에서 834px 상세 패널을 연 채 360px 바텀 시트로 전환 |

## 대화상자와 줄 안 편집

| 대상 | 여는 법 | 첫 초점 | Enter | Esc | 닫은 뒤 초점 |
| --- | --- | --- | --- | --- | --- |
| 데스크톱 우측 상세 패널 | 1440px 검색 결과 선택 | 닫기 | 닫기 실행 | 닫힘 | 검색창 |
| 모바일 바텀 시트 | 390px 터치 검색 결과 선택 | 닫기 | 닫기 실행 | 닫힘 | 목록 전환 단추 |
| 프리젠테이션 스테이지 | 시연 보기에서 Enter | 시나리오 선택 | 다음 단추에서 2단계 이동 | 자유 탐험 복귀 | 시연 보기 |
| 검색 결과 | 3D 검색창에 입력 | 검색창 | 첫 항목 열기 | 검색어 지우기 | 검색창 |
| 줄 안 편집 | 읽기 전용으로 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 |

## 추가 조작

검색 순서와 긴 제목, 본문과 손잡이는 document, 목록 선택 복귀는 scroll, 터치 초점은 touch, 자동 재생 마지막 초점은 auto에서 확인했다. boot에서 로딩과 실패, 재시도 뒤 지도 위치를 대조했다. story에서 단계별 이름표 경계와 가로 화면 높이를 확인했다.

hubs에서 다섯 폭의 문서 열 개와 이웃 이동을 확인했다. document에서 카메라 중간 위치와 연속 프레임 이름표 이동을 검사했고 시연에는 선택 표시가 없다. boot에서 잠긴 단추의 배경과 위치를 비교했다.

844 가로 지도 흰 화소와 노드색 화소 측정값은 {(out/'white.json').read_text()}이다.

표 문서 수, 끊김이 있는 문서와 낱말 수, 페이지 넘침 수는 아래와 같다.

- 1440px {(out/'tables-1440.json').read_text()}
- 390px {(out/'tables-390.json').read_text()}

배율별 프레임 시간(ms), 노드과 광자 면적의 제곱근(CSS px)은 다음과 같다.

{(out/'frames.json').read_text()}

## 실행 명령

```sh
{shlex.join(['python3',*sys.argv])}
```

캡처 폴더

```text
{out}
```

검사 결과

```text
{results}
```
""")
if args.check_request:
    subprocess.run([sys.executable,args.probe,'check-request','--repo','.',
                    '--operations',args.operations,'--results',results],check=True)
