import requests, base64, os

TOKEN = os.getenv("GITHUB_TOKEN") or ""
if not TOKEN:
    raise SystemExit("请设置环境变量 GITHUB_TOKEN")
REPO = "LucasShao96/fund-daily-tracker"
BASE = r"d:\AI\fund-daily-tracker"
HEADERS = {"Authorization": f"token {TOKEN}", "Accept": "application/vnd.github.v3+json"}

FILES = [
    "main.py",
    "requirements.txt",
    "README.md",
    "LICENSE",
    ".gitignore",
    "push.bat",
    "push.sh",
    "upload.py",
    ".github/workflows/daily.yml",
]

for path in FILES:
    full = os.path.join(BASE, path)
    if not os.path.exists(full):
        print(f"{path}: SKIP (not found)")
        continue
    content = open(full, encoding="utf-8").read()

    url = f"https://api.github.com/repos/{REPO}/contents/{path}"
    r = requests.get(url, headers=HEADERS)
    print(f"GET {path}: {r.status_code}")
    sha = r.json().get("sha", "") if r.status_code == 200 else ""

    payload = {
        "message": f"update {path}",
        "content": base64.b64encode(content.encode()).decode(),
        "branch": "master",
    }
    if sha:
        payload["sha"] = sha

    # Try PUT first
    resp = requests.put(url, headers=HEADERS, json=payload)
    print(f"  PUT sha={sha[:8]}... -> {resp.status_code}")

    # If 404, try with explicit branch via query param
    if resp.status_code == 404:
        url2 = f"{url}?ref=master"
        resp2 = requests.put(url2, headers=HEADERS, json=payload)
        print(f"  PUT (ref=master) -> {resp2.status_code}")
