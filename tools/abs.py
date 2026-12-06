#!/usr/bin/env python3
"""Helper for Homeshelf device tests: probe | deploy | deploy-app | deploy-tests | log | screenshot | key NAME..."""
import io, json, re, socket, sys, time, uuid, zipfile
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAPTURES = ROOT / "captures"
SECRET_KEYS = {"token", "accessToken", "refreshToken", "password", "tokenSecret"}
DEVICE = {"deviceId": "absrock-probe", "clientName": "Homeshelf", "clientVersion": "0.0.1"}


def env():
    path = ROOT / ".env"
    if not path.exists():
        sys.exit("No .env file. Copy .env.example to .env and fill it in.")
    out = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip().strip("\"'")
    return out


def need(cfg, *keys):
    missing = [k for k in keys if not cfg.get(k)]
    if missing:
        sys.exit("Missing in .env: " + ", ".join(missing))


def bases(cfg):
    found = {n: cfg.get(k, "").rstrip("/") for n, k in (("http", "ABS_HTTP_URL"), ("https", "ABS_HTTPS_URL"))}
    found = {n: u for n, u in found.items() if u}
    if not found:
        sys.exit("Set ABS_HTTP_URL or ABS_HTTPS_URL in .env")
    return found


def call(base, path, token=None, body=None, method=None, headers=None, limit=None):
    """Return (status, headers, bytes). HTTP error statuses are returned, not raised."""
    hdrs = dict(headers or {})
    if token:
        hdrs["Authorization"] = "Bearer " + token
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(base + path, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            return res.status, res.headers, res.read(limit)
    except urllib.error.HTTPError as err:
        return err.code, err.headers, err.read(2000)


def redact(value):
    if isinstance(value, dict):
        return {k: "<redacted>" if k in SECRET_KEYS and v else redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def capture(name, status, raw):
    CAPTURES.mkdir(exist_ok=True)
    try:
        parsed = json.loads(raw)
    except ValueError:
        print(f"  {name}: HTTP {status} (not JSON)")
        return None
    (CAPTURES / f"{name}.json").write_text(json.dumps(redact(parsed), indent=2))
    print(f"  {name}: HTTP {status}")
    return parsed if status < 300 else None


def login(cfg, base):
    need(cfg, "ABS_USERNAME", "ABS_PASSWORD")
    status, _, raw = call(base, "/login", body={"username": cfg["ABS_USERNAME"], "password": cfg["ABS_PASSWORD"]},
                          headers={"x-return-tokens": "true"})
    if status != 200:
        sys.exit(f"Login failed: HTTP {status}")
    return json.loads(raw)


def pick_items(cfg, base, token, libraries):
    picks = {k: cfg.get(k, "") for k in ("ITEM_M4B", "ITEM_MULTI_MP3", "ITEM_TRANSCODE")}
    for lib in libraries:
        if lib.get("mediaType") != "book" or all(picks.values()):
            continue
        status, _, raw = call(base, f"/api/libraries/{lib['id']}/items?limit=100&page=0", token)
        if status != 200:
            continue
        for item in json.loads(raw).get("results", []):
            if all(picks.values()):
                break
            status, _, raw = call(base, f"/api/items/{item['id']}?expanded=1", token)
            if status != 200:
                continue
            files = json.loads(raw).get("media", {}).get("audioFiles", [])
            exts = [f.get("metadata", {}).get("ext", "").lower() for f in files]
            if len(files) == 1 and exts[0] in (".m4b", ".m4a") and not picks["ITEM_M4B"]:
                picks["ITEM_M4B"] = item["id"]
            elif len(files) > 1 and set(exts) == {".mp3"} and not picks["ITEM_MULTI_MP3"]:
                picks["ITEM_MULTI_MP3"] = item["id"]
            elif set(exts) & {".opus", ".ogg", ".wma"} and not picks["ITEM_TRANSCODE"]:
                picks["ITEM_TRANSCODE"] = item["id"]
    return picks


def probe_playback(base, token, label, item_id):
    for mode in ("direct", "transcode"):
        body = {"deviceInfo": DEVICE, "mediaPlayer": "probe",
                "forceDirectPlay": mode == "direct", "forceTranscode": mode == "transcode"}
        status, _, raw = call(base, f"/api/items/{item_id}/play", token, body=body)
        session = capture(f"play-{label}-{mode}", status, raw)
        if not session:
            continue
        track = session["audioTracks"][0]
        if mode == "direct":
            path = f"/public/session/{session['id']}/track/{track.get('index', 1)}"
        else:
            path = track["contentUrl"]
            time.sleep(5)  # give ffmpeg time to write the playlist
        status, hdrs, _ = call(base, path, headers={"Range": "bytes=0-1023"}, limit=1024)
        print(f"    media without auth: HTTP {status} {hdrs.get('Content-Type')}")
        call(base, f"/api/session/{session['id']}/close", token, body={})


def probe(cfg):
    for name, base in bases(cfg).items():
        print(f"{name}: checking")
        try:
            status, _, raw = call(base, "/status")
            capture(f"status-{name}", status, raw)
        except OSError as err:
            print(f"  unreachable: {err}")
    base = next(iter(bases(cfg).values()))
    user = login(cfg, base)
    capture("login", 200, json.dumps(user))
    token = user["user"]["accessToken"]
    if user["user"].get("type") in ("admin", "root"):
        print("  WARNING: this is an admin account; use a non-admin test user.")

    status, _, raw = call(base, "/api/libraries", token)
    libraries = (capture("libraries", status, raw) or {}).get("libraries", [])
    book_libs = [l for l in libraries if l.get("mediaType") == "book"]
    if not book_libs:
        sys.exit("No book library visible to this user.")
    lib = book_libs[0]["id"]
    for name, path in (("items", "items?limit=5&page=0"), ("personalized", "personalized?limit=5"),
                       ("series", "series?limit=5&page=0"), ("authors", "authors?limit=5&page=0"),
                       ("collections", "collections?limit=5&page=0"), ("search", "search?q=the&limit=5")):
        status, _, raw = call(base, f"/api/libraries/{lib}/{path}", token)
        capture(name, status, raw)

    picks = pick_items(cfg, base, token, libraries)
    CAPTURES.mkdir(exist_ok=True)
    (CAPTURES / "picks.json").write_text(json.dumps(picks, indent=2))
    for label, item_id in picks.items():
        if not item_id:
            print(f"  {label}: no candidate found")
            continue
        probe_playback(base, token, label.lower(), item_id)

    item_id = next((v for v in picks.values() if v), None)
    if item_id:  # create, read, then delete one bookmark on the test user
        status, _, raw = call(base, f"/api/me/item/{item_id}/bookmark", token, body={"time": 1, "title": "probe"})
        capture("bookmark-create", status, raw)
        status, _, raw = call(base, f"/api/me/bookmarks/{item_id}", token)
        capture("bookmarks", status, raw)
        status, _, _ = call(base, f"/api/me/item/{item_id}/bookmark/1", token, method="DELETE")
        print(f"  bookmark-delete: HTTP {status}")


def dev_opener(cfg, url):
    auth = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    auth.add_password(None, url, "rokudev", cfg["ROKU_DEV_PASSWORD"])
    return urllib.request.build_opener(urllib.request.HTTPDigestAuthHandler(auth))


def dev_post(cfg, page, action, archive=b""):
    """Submit a form on the Roku developer web page with curl. Return (status, html).
    curl does the digest-password handshake before sending the file; urllib sends the whole
    file first and breaks once the package is bigger than the connection's buffer."""
    import subprocess
    url = f"http://{cfg['ROKU_IP']}/{page}"
    command = ["curl", "-s", "-m", "120", "--digest", "-K", "-", "-w", "\n%{http_code}", "-F", f"mysubmit={action}"]
    if archive:
        OUT = ROOT / "out"
        OUT.mkdir(exist_ok=True)
        path = OUT / "upload.zip"
        path.write_bytes(archive)
        command += ["-F", f"archive=@{path}"]
    command.append(url)
    # the password goes in through stdin so it never shows up in the process list
    config = f'user = "rokudev:{cfg["ROKU_DEV_PASSWORD"]}"\n'
    result = subprocess.run(command, input=config, capture_output=True, text=True)
    if result.returncode != 0:
        raise OSError(f"curl failed ({result.returncode}): {result.stderr.strip()[:120]}")
    body, _, code = result.stdout.rpartition("\n")
    return int(code or 0), body


def screenshot(cfg):
    need(cfg, "ROKU_IP", "ROKU_DEV_PASSWORD")
    _, page = dev_post(cfg, "plugin_inspect", "Screenshot")
    found = re.search(r"pkgs/dev\.(jpg|png)(\?time=\d+)?", page)
    if not found:
        sys.exit("No screenshot returned. Is the sideloaded app on screen?")
    url = f"http://{cfg['ROKU_IP']}/{found.group(0)}"
    out = ROOT / "out" / f"screen.{found.group(1)}"
    out.parent.mkdir(exist_ok=True)
    with dev_opener(cfg, url).open(url, timeout=60) as res:
        out.write_bytes(res.read())
    print(out)


def deploy(cfg):
    need(cfg, "ROKU_IP", "ROKU_DEV_PASSWORD")
    urls = bases(cfg)
    token = login(cfg, next(iter(urls.values())))["user"]["accessToken"]
    picks_file = CAPTURES / "picks.json"
    picks = json.loads(picks_file.read_text()) if picks_file.exists() else {}
    picks.update({k: v for k, v in cfg.items() if k.startswith("ITEM_") and v})
    if not any(picks.values()):
        sys.exit("No test books. Run probe first or set ITEM_* in .env.")
    config = {"token": token, "servers": urls, "items": {k: v for k, v in picks.items() if v}}

    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted((ROOT / "spike").rglob("*")):
            if path.is_file() and path.name != "config.json":
                zf.write(path, path.relative_to(ROOT / "spike"))
        zf.writestr("config.json", json.dumps(config))

    status, page = dev_post(cfg, "plugin_install", "Replace", archive.getvalue())
    if "Install Failure" in page or "Compilation Failed" in page:
        sys.exit("Roku reported a failed install. Run `abs.py log` and redeploy to see why.")
    print(f"Upload finished: HTTP {status}. Check the TV and the log.")


def sideload(cfg, folder, extra):
    """Zip a folder plus extra {name: text} files and install it, riding out network dropouts."""
    need(cfg, "ROKU_IP", "ROKU_DEV_PASSWORD")
    if not (folder / "manifest").exists():
        sys.exit(f"Nothing built in {folder}")
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(folder))
        for name, text in extra.items():
            zf.writestr(name, text)
    for attempt in range(1, 9):
        try:
            status, page = dev_post(cfg, "plugin_install", "Replace", archive.getvalue())
            break
        except OSError as err:
            print(f"Attempt {attempt} failed: {err}")
            time.sleep(10)
    else:
        sys.exit("Could not reach the Roku.")
    if "Install Failure" in page or "Compilation Failed" in page:
        sys.exit("Roku reported a failed install. Check the log.")
    print(f"Upload finished: HTTP {status}.")


def deploy_app(cfg):
    # addresses and user name only, to save typing on the TV; never the password
    dev = {"remoteUrl": cfg.get("ABS_HTTPS_URL", ""), "localUrl": cfg.get("ABS_HTTP_URL", ""),
           "username": cfg.get("ABS_USERNAME", "")}
    sideload(cfg, ROOT / "out" / "staging", {"dev.json": json.dumps(dev)})


def deploy_tests(cfg):
    sideload(cfg, ROOT / "out" / "test-staging", {})


def log(cfg):
    """Print the debug console, reconnecting (and saying so) whenever the link drops."""
    need(cfg, "ROKU_IP")
    last = None
    while True:
        try:
            with socket.create_connection((cfg["ROKU_IP"], 8085), timeout=5) as sock:
                print(f"--- {time.strftime('%H:%M:%S')} connected", flush=True)
                last = None
                sock.settimeout(None)
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                for option, value in (("TCP_KEEPIDLE", 5), ("TCP_KEEPINTVL", 3), ("TCP_KEEPCNT", 3)):
                    if hasattr(socket, option):  # notice a dead link in seconds, not hours
                        sock.setsockopt(socket.IPPROTO_TCP, getattr(socket, option), value)
                while chunk := sock.recv(4096):
                    sys.stdout.write(chunk.decode(errors="replace"))
                    sys.stdout.flush()
            reason = "closed by Roku"
        except OSError as err:
            reason = str(err)
        if reason != last:
            print(f"--- {time.strftime('%H:%M:%S')} disconnected: {reason}", flush=True)
            last = reason
        time.sleep(3)


def key(cfg, names):
    need(cfg, "ROKU_IP")
    for name in names:
        url = f"http://{cfg['ROKU_IP']}:8060/keypress/{urllib.parse.quote(name)}"
        urllib.request.urlopen(urllib.request.Request(url, data=b""), timeout=10).close()
        time.sleep(0.5)


if __name__ == "__main__":
    args = sys.argv[1:]
    commands = {"probe": probe, "deploy": deploy, "log": log, "screenshot": screenshot,
                "deploy-app": deploy_app, "deploy-tests": deploy_tests}
    if args[:1] == ["key"] and args[1:]:
        key(env(), args[1:])
    elif len(args) == 1 and args[0] in commands:
        try:
            commands[args[0]](env())
        except KeyboardInterrupt:
            pass
    else:
        sys.exit(__doc__)
