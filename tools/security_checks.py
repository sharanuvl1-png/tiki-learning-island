"""Release security checks for Tiki's Learning Island. Writes security-report.md.
- Mozilla Observatory (website security headers)
- SSL Labs (HTTPS setup)
- MobSF (static scan of the Android APK; MobSF runs in Docker beside this script)
- VirusTotal (malware scan of the APK; needs the VT_API_KEY secret)
"""
import hashlib, json, os, sys, time, urllib.parse, urllib.request

HOST = "sharanuvl1-png.github.io"
APK = sys.argv[1] if len(sys.argv) > 1 else "tiki-test.apk"
out = ["# Security checks", "", f"Run: {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}", ""]

def req(url, data=None, headers=None, method=None, timeout=120):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(r, timeout=timeout) as f:
        return f.read()

# 1. Mozilla Observatory
try:
    j = json.loads(req(f"https://observatory-api.mdn.mozilla.net/api/v2/scan?host={HOST}", data=b"", method="POST"))
    out += ["## Mozilla Observatory (website headers)", f"Grade **{j.get('grade')}**, score {j.get('score')}/100, "
            f"tests passed {j.get('tests_passed')} of {j.get('tests_quantity')}.",
            f"Details: https://developer.mozilla.org/en-US/observatory/analyze?host={HOST}", ""]
except Exception as e:
    out += ["## Mozilla Observatory", f"Could not run: {e}", ""]

# 2. SSL Labs
try:
    url = f"https://api.ssllabs.com/api/v3/analyze?host={HOST}&fromCache=on&maxAge=24&all=done"
    for _ in range(40):
        j = json.loads(req(url))
        if j.get("status") in ("READY", "ERROR"): break
        time.sleep(20); url = url.replace("&fromCache=on&maxAge=24", "")
    grades = sorted({e.get("grade", "?") for e in j.get("endpoints", [])})
    out += ["## SSL Labs (HTTPS)", f"Status {j.get('status')}, grade **{', '.join(grades) or '?'}** "
            f"across {len(j.get('endpoints', []))} servers.",
            f"Details: https://www.ssllabs.com/ssltest/analyze.html?d={HOST}", ""]
except Exception as e:
    out += ["## SSL Labs", f"Could not run: {e}", ""]

# 3. MobSF
try:
    key = os.environ["MOBSF_API_KEY"]; base = "http://localhost:8000/api/v1"
    for _ in range(60):
        try: req("http://localhost:8000/", timeout=5); break
        except Exception: time.sleep(5)
    bnd = "----tiki"; body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"tiki.apk\"\r\n"
            "Content-Type: application/octet-stream\r\n\r\n").encode() + open(APK, "rb").read() + f"\r\n--{bnd}--\r\n".encode()
    up = json.loads(req(f"{base}/upload", data=body, headers={"Authorization": key, "Content-Type": f"multipart/form-data; boundary={bnd}"}))
    form = urllib.parse.urlencode({"hash": up["hash"]}).encode()
    h = {"Authorization": key, "Content-Type": "application/x-www-form-urlencoded"}
    req(f"{base}/scan", data=form, headers=h, timeout=900)
    sc = json.loads(req(f"{base}/scorecard", data=form, headers=h))
    open("mobsf-report.pdf", "wb").write(req(f"{base}/download_pdf", data=form, headers=h, timeout=300))
    out += ["## MobSF (Android app scan)", f"Security score **{sc.get('security_score')}/100**, grade {sc.get('app_name') and ''}{sc.get('grade', '')}.",
            f"High: {len(sc.get('high', []))}, warning: {len(sc.get('warning', []))}, info: {len(sc.get('info', []))}, secure: {len(sc.get('secure', []))}."]
    for lvl in ("high", "warning"):
        for i in sc.get(lvl, []):
            out.append(f"- {lvl.upper()}: {i.get('title')} ({i.get('section')})")
    out += ["Full report: mobsf-report.pdf", ""]
except Exception as e:
    out += ["## MobSF", f"Could not run: {e}", ""]

# 4. VirusTotal
vt = os.environ.get("VT_API_KEY")
sha = hashlib.sha256(open(APK, "rb").read()).hexdigest()
if vt:
    try:
        bnd = "----tiki"; body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"tiki.apk\"\r\n\r\n").encode() + open(APK, "rb").read() + f"\r\n--{bnd}--\r\n".encode()
        req("https://www.virustotal.com/api/v3/files", data=body, headers={"x-apikey": vt, "Content-Type": f"multipart/form-data; boundary={bnd}"})
        for _ in range(30):
            time.sleep(20)
            j = json.loads(req(f"https://www.virustotal.com/api/v3/files/{sha}", headers={"x-apikey": vt}))
            st = j["data"]["attributes"].get("last_analysis_stats", {})
            if sum(st.values()): break
        out += ["## VirusTotal (malware)", f"Malicious {st.get('malicious')}, suspicious {st.get('suspicious')}, clean/undetected {st.get('undetected', 0) + st.get('harmless', 0)}.",
                f"Details: https://www.virustotal.com/gui/file/{sha}", ""]
    except Exception as e:
        out += ["## VirusTotal", f"Could not run: {e}", ""]
else:
    out += ["## VirusTotal (malware)", "Skipped: add a free VirusTotal API key as the VT_API_KEY secret to run it.",
            f"APK SHA-256: {sha}", ""]

open("security-report.md", "w").write("\n".join(out))
print("\n".join(out))
