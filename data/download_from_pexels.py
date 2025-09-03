import os, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URLS_FILE = "list_of_all_urls.csv"
OUT_DIR = "images"
FAIL_LOG = "failed_urls.txt"
WORKERS = 12
CHUNK = 1024 * 1024
TIMEOUT = (10, 45)
MAX_RETRY = 4
PROGRESS_EVERY = 100

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/120.0.0.0 Safari/537.36"),
    "Accept": "*/*",
    "Connection": "keep-alive",
}

_thread_local = threading.local()

def make_session():
    s = requests.Session()
    retries = Retry(
        total=MAX_RETRY,
        connect=MAX_RETRY,
        read=MAX_RETRY,
        backoff_factor=0.8,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "HEAD"],
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries,
                          pool_connections=WORKERS,
                          pool_maxsize=WORKERS)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    s.headers.update(HEADERS)
    return s

def get_session():
    s = getattr(_thread_local, "session", None)
    if s is None:
        s = make_session()
        _thread_local.session = s
    return s

def safe_filename(url: str, fallback: str) -> str:
    name = url.split("?")[0].rstrip("/").split("/")[-1] or fallback
    bad = '<>:"/\\|?*'
    trans = str.maketrans({c: "_" for c in bad})
    return name.translate(trans)[:200]

def fetch_one(url: str, idx: int, out_dir: Path):
    s = get_session()
    fname = safe_filename(url, f"img_{idx}.jpg")
    path = out_dir / fname
    tmp = path.with_suffix(path.suffix + ".part")
    try:
        if path.exists() and path.stat().st_size > 0:
            return True, url
    except Exception:
        pass
    try:
        with s.get(url, timeout=TIMEOUT, stream=True) as r:
            r.raise_for_status()
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(CHUNK):
                    if chunk:
                        f.write(chunk)
        tmp.replace(path)
        return True, url
    except Exception as e:
        try:
            if tmp.exists():
                tmp.unlink(missing_ok=True)
        except Exception:
            pass
        return False, f"{url} -> {e}"

def load_urls(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return [u.strip() for u in f if u.strip() and not u.lstrip().startswith("#")]

def main():
    if not os.path.isfile(URLS_FILE):
        print(f"Không thấy file: {URLS_FILE}")
        sys.exit(1)
    urls = load_urls(URLS_FILE)
    out_dir = Path(OUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    if os.path.exists(FAIL_LOG):
        os.remove(FAIL_LOG)
    total = len(urls)
    ok = fail = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futures = {ex.submit(fetch_one, url, i, out_dir): i for i, url in enumerate(urls, 1)}
        for k, fut in enumerate(as_completed(futures), 1):
            success, info = fut.result()
            if success:
                ok += 1
            else:
                fail += 1
                with open(FAIL_LOG, "a", encoding="utf-8") as log:
                    log.write(info.split(" -> ")[0] + "\n")
            if k % PROGRESS_EVERY == 0 or k == total:
                pct = (k / total) * 100 if total else 100.0
                print(f"\r{pct:7.3f}% | ok={ok} fail={fail}", end="")
    print(f"\nDone. ok={ok} fail={fail}")

if __name__ == "__main__":
    main()
