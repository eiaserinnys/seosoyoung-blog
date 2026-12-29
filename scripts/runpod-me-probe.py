import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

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
options = json.loads(config.read_text())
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
python3 probe/screen_probe.py run tests/visual/me_viewer_probe.py --out "$PWD/shots" --gpu hw
"""
with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
    root = Path(tmp).resolve()
    meta = root/'pod.json'
    stage = root/'bundle'
    for path in [Path('static/me'),args.scenario.parent]:
        shutil.copytree(path,stage/path,ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy('static/favicon-32x32.png',stage/'static')
    shutil.copytree(args.probe.parent, stage/'probe',ignore=shutil.ignore_patterns('__pycache__'))

    def call(command,*params,check=True):
        return subprocess.run([sys.executable,ctl,command,'--meta',meta,*params],check=check)

    call('acquire','--pool','default','--label','me-viewer','--run-dir',root,
         *[v for key,val in options.items() for v in ('--'+key,str(val))])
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
if gpu['active']!='hardware' or not gpu['webgl2'] or 'nvidia' not in str(gpu).lower():
    raise RuntimeError(gpu)
run.check_returncode()
if not report['ok']:
    raise RuntimeError('프로브 실패')
args.operations.write_text(f"""# 보석 지도 조작 결과

커밋 {commit}

14. 상세 열기 후 닫기 단추 초점 확인
15. 대화상자 대신 상세 패널과 시트에서 Tab, Esc 후 목록 초점 복귀 확인
16. 360px에서 검색, 자막, 본문 가로 넘침 검사
17. 본문 로딩, 실패 안내와 재시도 후 코드 블록 확인
18. 상세를 연 채 태블릿에서 모바일로 전환 확인

{results}
""")
if args.check_request:
    subprocess.run([sys.executable,args.probe,'check-request','--repo','.',
                    '--operations',args.operations,'--results',results],check=True)
