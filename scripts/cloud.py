#!/usr/bin/env python3
"""Talk to the marimo cloud kernel directly (stdlib only).

  python scripts/cloud.py exec  -c "print(1)"         # run code in the scratchpad
  python scripts/cloud.py exec  file.py
  python scripts/cloud.py push  <local_path> <remote_dir>   # tar.gz + chunked upload + extract
  python scripts/cloud.py pull  <remote_path> <local_path> # chunked base64 download
  python scripts/cloud.py sh    "nvidia-smi"           # run a shell command remotely
Env: MARIMO_TOKEN (required), MARIMO_URL (default: the molab sandbox).
"""
import base64, io, json, os, sys, tarfile, time, urllib.request, uuid

_envfile = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
if os.path.exists(_envfile):  # local, gitignored: MARIMO_URL / MARIMO_TOKEN / GH_TOKEN
    for _l in open(_envfile):
        if "=" in _l and not _l.startswith("#"):
            _k, _v = _l.strip().split("=", 1)
            os.environ.setdefault(_k, _v)

URL = os.environ.get("MARIMO_URL", "https://sb-c93916b2375eeef3.sb.molab.run/").rstrip("/")
TOKEN = os.environ.get("MARIMO_TOKEN", "")
H = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "curl/8.9.1", "Accept": "*/*"}


def _session():
    import subprocess
    if not TOKEN:
        raise RuntimeError('MARIMO_TOKEN is required for cloud operations')
    s = json.loads(subprocess.run(["curl", "-sf", "--max-time", "30", "-H", f"Authorization: Bearer {TOKEN}",
                                   URL + "/api/sessions"], capture_output=True, text=True, check=True).stdout)
    if len(s) != 1:
        raise SystemExit(f"expected 1 session, got {list(s)}")
    return next(iter(s))


def run(code: str, timeout=3600, echo=True) -> tuple[bool, str]:
    import subprocess, tempfile
    sid = _session()
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"code": code}, f)
        body_path = f.name
    proc = subprocess.Popen(
        ["curl", "-sN", "--max-time", str(timeout), "-X", "POST", URL + "/api/kernel/execute",
         "-H", f"Authorization: Bearer {TOKEN}", "-H", "Content-Type: application/json",
         "-H", f"Marimo-Session-Id: {sid}", "--data-binary", f"@{body_path}"],
        stdout=subprocess.PIPE)
    out, ok, ev = [], None, None
    with proc.stdout as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").rstrip("\r\n")
            if line.startswith("event:"):
                ev = line[6:].strip()
            elif line.startswith("data:"):
                p = json.loads(line[5:].strip())
                if ev in ("stdout", "stderr"):
                    out.append(p.get("data", ""))
                    if echo:
                        (sys.stdout if ev == "stdout" else sys.stderr).write(p.get("data", ""))
                elif ev == "done":
                    ok = p.get("success", True) is not False
                    d = (p.get("output") or {}).get("data")
                    if d and echo:
                        print(d)
                    break
    proc.wait(); os.remove(body_path)
    if ok is None:
        raise RuntimeError("stream ended without result")
    return ok, "".join(out)


def push(src: str, dest: str, chunk_mb=8):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        t.add(src, arcname=os.path.basename(src.rstrip("/")),
              filter=lambda ti: None if any(x in ti.name for x in (".venv", ".git/", ".uv-cache", ".wheelhouse", "__pycache__")) else ti)
    data = buf.getvalue()
    uid = uuid.uuid4().hex
    n = (len(data) + chunk_mb * 2**20 - 1) // (chunk_mb * 2**20)
    for i in range(n):
        part = data[i * chunk_mb * 2**20:(i + 1) * chunk_mb * 2**20]
        code = (f"import base64,os\nos.makedirs('/marimo/work/.up',exist_ok=True)\n"
                f"open('/marimo/work/.up/{uid}.{i:05d}','wb').write(base64.b64decode('{base64.b64encode(part).decode()}'))\n")
        for attempt in range(4):
            try:
                ok, _ = run(code, echo=False)
                if ok:
                    break
            except Exception as e:
                print("retry", i, e, file=sys.stderr)
            time.sleep(3)
        else:
            raise SystemExit(f"chunk {i} failed")
        print(f"sent {i+1}/{n}", file=sys.stderr)
    ok, _ = run(f"""import glob,os,tarfile
os.makedirs({dest!r},exist_ok=True)
parts=sorted(glob.glob('/marimo/work/.up/{uid}.*'))
p='/marimo/work/.up/{uid}.tgz'
with open(p,'wb') as o:
    for q in parts: o.write(open(q,'rb').read()); os.remove(q)
tarfile.open(p).extractall({dest!r}); os.remove(p)
print('extracted into', {dest!r}, sorted(os.listdir({dest!r})))""")
    if not ok:
        raise RuntimeError('Remote extraction failed')


def pull(remote_path: str, local_path: str, chunk_mb=4):
    """Download via gzip + base64 printed as short lines between markers (stdout-safe)."""
    import gzip, re
    from pathlib import Path
    B, E = '__DM_BEGIN__', '__DM_END__'

    def capture(code):
        ok, output = run(code, echo=False)
        if not ok:
            raise RuntimeError(f'Remote read failed: {remote_path}: {output[-500:]}')
        if B not in output or E not in output:
            raise RuntimeError('download markers missing')
        body = output.split(B, 1)[1].split(E, 1)[0]
        return re.sub(r'[^A-Za-z0-9+/=]', '', body)

    ok, out = run(f"import os\nprint('SIZE', os.path.getsize({str(remote_path)!r}))", echo=False)
    size = int(out.split('SIZE', 1)[1].split()[0])
    chunk = int(chunk_mb * 2**20)
    destination = Path(local_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = destination.with_name(destination.name + '.part')
    with tmp.open('wb') as stream:
        for offset in range(0, size, chunk):
            enc = capture(
                f"import base64,gzip,textwrap\nwith open({str(remote_path)!r},'rb') as f:\n"
                f"    f.seek({offset}); d=f.read({chunk})\n"
                f"print({B!r}); print('\\n'.join(textwrap.wrap(base64.b64encode(gzip.compress(d)).decode(), 76))); print({E!r})")
            stream.write(gzip.decompress(base64.b64decode(enc)))
            print(f'pulled {min(offset + chunk, size)}/{size}', file=sys.stderr)
    tmp.replace(destination)
    return str(destination)

def sh(cmd: str):
    ok, output = run(f"import subprocess\nr=subprocess.run({cmd!r},shell=True,capture_output=True,text=True,errors='replace')\n"
                     "print(r.stdout[-20000:]);print(r.stderr[-5000:])\nr.check_returncode()")
    if not ok:
        raise RuntimeError('Remote shell command failed')
    return output


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "exec":
        code = a[2] if a[1] == "-c" else (sys.stdin.read() if a[1] == "-" else open(a[1]).read())
        ok, _ = run(code)
        sys.exit(0 if ok else 1)
    elif a[0] == "push":
        push(a[1], a[2])
    elif a[0] == "pull":
        pull(a[1], a[2])
    elif a[0] == "sh":
        sh(a[1])
