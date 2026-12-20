# -*- coding: utf-8 -*-
import os
import re
import sys
import time
import random
import shutil
import unicodedata
import urllib.request
import subprocess
import math
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
from typing import Optional, Tuple, Dict, List
from collections import deque

from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFileSystemModel

# =========================
# ===== yt-dlp backend =====
# =========================
def app_runtime_dir() -> Path:
    """
    Where the exe/script resides.
    - script: folder of this file
    - pyinstaller exe: folder of sys.executable
    """
    try:
        if getattr(sys, "frozen", False):
            return Path(sys.executable).resolve().parent
    except Exception:
        pass
    return Path(__file__).resolve().parent


def running_inside_venv() -> bool:
    try:
        if os.environ.get("VIRTUAL_ENV"):
            return True
        return hasattr(sys, "base_prefix") and (sys.prefix != sys.base_prefix)
    except Exception:
        return False


def auto_relaunch_into_local_venv():
    """
    ✅ Fix for your exact screenshot:
    pip install yt-dlp is done in .venv, but script/exe sometimes runs from system python.
    This auto-relaunches the script using .venv python if available.
    """
    try:
        if getattr(sys, "frozen", False):
            return
        if running_inside_venv():
            return
        if os.environ.get("LINKDOWN_VENV_RELAUNCH") == "1":
            return

        root = app_runtime_dir()
        candidates = [
            root / ".venv" / "Scripts" / "python.exe",
            root / "venv" / "Scripts" / "python.exe",
            root / ".venv" / "bin" / "python",
            root / "venv" / "bin" / "python",
        ]
        vpy = next((p for p in candidates if p.exists()), None)
        if not vpy:
            return

        if Path(sys.executable).resolve() == vpy.resolve():
            return

        env = dict(os.environ)
        env["LINKDOWN_VENV_RELAUNCH"] = "1"
        args = [str(vpy), str(Path(__file__).resolve())] + sys.argv[1:]
        subprocess.Popen(args, cwd=str(root), env=env)
        sys.exit(0)
    except Exception:
        return


def ensure_local_bins_on_path():
    """
    If you keep ffmpeg.exe / yt-dlp.exe next to exe, add that folder to PATH.
    """
    d = str(app_runtime_dir())
    cur = os.environ.get("PATH", "")
    if d not in cur.split(os.pathsep):
        os.environ["PATH"] = d + os.pathsep + cur


def ffmpeg_ready() -> bool:
    ensure_local_bins_on_path()
    if shutil.which("ffmpeg"):
        return True
    p = app_runtime_dir() / "ffmpeg.exe"
    return p.exists()


def cookie_txt_path() -> Path:
    return app_runtime_dir() / "cookies.txt"


def try_import_yt_dlp():
    try:
        import yt_dlp  # type: ignore
        return yt_dlp
    except Exception:
        return None


def find_yt_dlp_exe() -> Optional[str]:
    ensure_local_bins_on_path()
    p = shutil.which("yt-dlp")
    if p:
        return p

    root = app_runtime_dir()
    for name in ["yt-dlp.exe", "yt-dlp"]:
        fp = root / name
        if fp.exists():
            return str(fp)

    for vdir in [root / ".venv" / "Scripts", root / "venv" / "Scripts"]:
        fp = vdir / "yt-dlp.exe"
        if fp.exists():
            return str(fp)

    return None


def get_ydl_backend() -> Tuple[str, Optional[object], Optional[str]]:
    """
    returns (backend_type, yt_dlp_module, yt_dlp_exe_path)
    backend_type: "py" or "cli" or "none"
    """
    y = try_import_yt_dlp()
    if y is not None:
        return "py", y, None
    exe = find_yt_dlp_exe()
    if exe:
        return "cli", None, exe
    return "none", None, None


# =========================
# ===== App Config =========
# =========================
APP_NAME = "𝓛𝓘𝓝𝓚𝓓𝓞𝓦𝓝"
MIX_LIMIT = 25
CHANNEL_LIMIT = 1

# ===== Defaults (since checkboxes removed) =====
ENABLE_SCANLINES = True
AUTO_COOKIES_FOR_INSTAGRAM = True   # IG post/reel default: try cookies
AUTO_START_ON_PASTE = False         # ✅ OFF (sirf START button se)

# ✅ Cookie browser fallback order (if Chrome cookie DB copy fails)
COOKIE_BROWSER_TRY_ORDER = ["chrome", "edge", "chromium", "brave", "opera"]

# ===== Speed boosts (yt-dlp) =====
FAST_CONCURRENT_FRAGMENTS = 16
FAST_HTTP_CHUNK_SIZE = 16 * 1024 * 1024
FAST_BUFFER_SIZE = 16 * 1024 * 1024


# =========================
# ===== Helpers ===========
# =========================
def safe_name(s: str) -> str:
    s = (s or "").strip()
    s = re.sub(r'[<>:"/\\|?*\x00-\x1F]', "_", s)
    s = re.sub(r"\s+", " ", s)
    return (s[:180].strip() or "downloads")


def ensure_url_scheme(url: str) -> str:
    u = (url or "").strip()
    if not u:
        return u
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", u):
        return u
    if u.startswith("//"):
        return "https:" + u
    if u.startswith(("www.", "instagram.com", "m.instagram.com", "l.instagram.com", "lm.instagram.com",
                     "instagr.am", "pin.it", "pinterest.com", "youtu.be", "youtube.com", "m.youtube.com")):
        return "https://" + u
    return u


def unwrap_instagram_linkshim(url: str) -> str:
    """
    ✅ Handles links like:
      https://l.instagram.com/?u=<encoded real url>&...
    so reels links pasted from other apps still work.
    """
    try:
        u = urlparse(url)
        host = (u.netloc or "").lower()
        if host in ("l.instagram.com", "lm.instagram.com"):
            qs = parse_qs(u.query)
            tgt = (qs.get("u", [""])[0] or "").strip()
            if tgt:
                tgt = unquote(tgt)
                return ensure_url_scheme(tgt)
    except Exception:
        pass
    return url


def qparams(url: str) -> dict:
    try:
        return parse_qs(urlparse(url).query)
    except Exception:
        return {}


def get_list_id(url: str) -> str:
    return (qparams(url).get("list", [""])[0] or "").strip()


def get_video_id(url: str) -> str:
    return (qparams(url).get("v", [""])[0] or "").strip()


def playlist_url(list_id: str) -> str:
    return "https://www.youtube.com/playlist?list=" + list_id


def is_mix(list_id: str) -> bool:
    return (list_id or "").upper().startswith("RD")


def is_real_playlist_id(list_id: str) -> bool:
    lid = (list_id or "").upper()
    return lid.startswith("PL") or lid.startswith("OLAK") or lid.startswith("UU") or lid.startswith("FL")


def strip_tracking(url: str) -> str:
    try:
        u = urlparse(url)
        host = (u.netloc or "").lower()
        qs = parse_qs(u.query)
        keep = {}
        if "youtube" in host or "youtu.be" in host:
            for k in ["v", "list", "t", "start", "start_radio"]:
                if k in qs:
                    keep[k] = qs[k]
        query = "&".join([f"{k}={keep[k][0]}" for k in keep if keep[k]])
        return u._replace(query=query).geturl()
    except Exception:
        return url


def normalize_kind_choice(choice: str) -> str:
    return unicodedata.normalize("NFKD", (choice or "").strip()).casefold()


def _has_image_ext(url: str) -> bool:
    return bool(re.search(r"\.(jpg|jpeg|png|webp|gif|bmp)(\?|$)", url, re.I))


def _has_video_ext(url: str) -> bool:
    return bool(re.search(r"\.(mp4|webm|mkv|mov)(\?|$)", url, re.I))


def _is_instagram_cdn(u) -> bool:
    host = (u.netloc or "").lower()
    return ("cdninstagram" in host) or host.startswith("scontent") or (".fbcdn.net" in host)


def _is_pinterest_cdn(u) -> bool:
    host = (u.netloc or "").lower()
    return ("pinimg.com" in host) or ("i.pinimg.com" in host) or ("v.pinimg.com" in host)


def detect_kind(url: str) -> str:
    u = urlparse(url)
    host = (u.netloc or "").lower()
    path = (u.path or "").lower()
    lid = get_list_id(url)
    vid = get_video_id(url)

    if _has_image_ext(url):
        return "direct_image"
    if _has_video_ext(url):
        return "direct_file"

    if _is_instagram_cdn(u):
        return "direct_image" if ("jpg" in path or "png" in path or "webp" in path) else "direct_file"

    if _is_pinterest_cdn(u):
        return "direct_image" if ("jpg" in path or "png" in path or "webp" in path) else "direct_file"

    if "youtube.com" in host or "youtu.be" in host or "m.youtube.com" in host or "music.youtube.com" in host:
        if "/shorts/" in path:
            return "yt_shorts"
        if lid and (("playlist" in path) or (not vid)):
            return "yt_playlist"
        return "yt_video"

    if "instagram.com" in host or host in ("instagr.am",):
        # ✅ support both /reel/ and /reels/
        if ("/reel/" in path) or ("/reels/" in path):
            return "ig_reel"
        if "/p/" in path or "/tv/" in path:
            return "ig_post"
        return "ig_post"

    if "pinterest.com" in host or "pin.it" in host:
        return "pinterest"

    return "generic"


def normalize_youtube_watch(url: str) -> str:
    u = urlparse(url)
    host = (u.netloc or "").lower()
    path = (u.path or "").strip("/")
    vid = get_video_id(url)

    if "youtu.be" in host and path:
        vid = path.split("/")[0].strip()

    if "/shorts/" in (u.path or "").lower():
        parts = (u.path or "").split("/shorts/")
        if len(parts) > 1:
            vid = parts[1].split("/")[0].strip()

    if "/embed/" in (u.path or "").lower():
        parts = (u.path or "").split("/embed/")
        if len(parts) > 1:
            vid = parts[1].split("/")[0].strip()

    if not vid:
        return url
    return f"https://www.youtube.com/watch?v={vid}"


def normalize_instagram(url: str) -> str:
    try:
        u = urlparse(url)
        # ✅ normalize /reels/ -> /reel/
        path = (u.path or "")
        path = re.sub(r"/reels/", "/reel/", path, flags=re.I)
        return u._replace(path=path, query="", fragment="").geturl()
    except Exception:
        return url


def normalize_pinterest(url: str) -> str:
    try:
        u = urlparse(url)
        return u._replace(fragment="").geturl()
    except Exception:
        return url


def normalize_out_dir(p: str) -> Path:
    p = (p or "").strip()
    if not p:
        p = "downloads"
    base = Path(p).expanduser()
    try:
        base.mkdir(parents=True, exist_ok=True)
        return base
    except Exception:
        base = Path("downloads")
        base.mkdir(parents=True, exist_ok=True)
        return base


def _smart_headers_for_direct(url: str) -> dict:
    u = urlparse(url)
    host = (u.netloc or "").lower()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
    }
    if "instagram" in host or _is_instagram_cdn(u):
        headers["Referer"] = "https://www.instagram.com/"
        headers["Origin"] = "https://www.instagram.com"
    if "pinterest" in host or "pinimg" in host:
        headers["Referer"] = "https://www.pinterest.com/"
        headers["Origin"] = "https://www.pinterest.com"
    return headers


def _guess_ext_from_url(url: str, default_ext: str) -> str:
    m = re.search(r"\.(mp4|webm|mkv|mov|jpg|jpeg|png|webp|gif|bmp)(\?|$)", url, re.I)
    if m:
        ext = m.group(1).lower()
        if ext == "jpeg":
            ext = "jpg"
        return ext
    return default_ext


def download_direct_image(url: str, out_root: str) -> int:
    base_root = normalize_out_dir(out_root)
    base = base_root / "photos"
    base.mkdir(parents=True, exist_ok=True)

    u = urlparse(url)
    name = os.path.basename(u.path) or f"image_{int(time.time())}.jpg"
    name = safe_name(name)
    filepath = base / name

    try:
        req = urllib.request.Request(url, headers=_smart_headers_for_direct(url))
        with urllib.request.urlopen(req, timeout=40) as resp, open(filepath, "wb") as f:
            f.write(resp.read())
        return 0
    except Exception:
        return 1


def download_direct_file_resume(url: str, out_file: Path, stop_flag_getter, emit_cb) -> int:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    part = out_file.with_suffix(out_file.suffix + ".part")
    existing = part.stat().st_size if part.exists() else 0
    headers = _smart_headers_for_direct(url)
    if existing > 0:
        headers["Range"] = f"bytes={existing}-"

    t0 = time.time()
    downloaded = existing
    total = 0

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp:
            cl = resp.headers.get("Content-Length")
            try:
                total = int(cl) + existing if cl and str(cl).isdigit() else 0
            except Exception:
                total = 0

            mode = "ab" if existing > 0 else "wb"
            with open(part, mode) as f:
                while True:
                    if stop_flag_getter():
                        emit_cb({"status": "paused", "pct": (downloaded / total * 100.0) if total else 0.0,
                                 "speed_bps": 0.0, "eta": 0, "filename": str(part)})
                        return 2
                    chunk = resp.read(1024 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)

                    dt = max(0.001, time.time() - t0)
                    spd = (downloaded - existing) / dt
                    pct = (downloaded / total * 100.0) if total else 0.0
                    eta = int(((total - downloaded) / spd)) if (total and spd > 0) else 0
                    emit_cb({"status": "downloading", "pct": pct, "speed_bps": float(spd), "eta": eta,
                             "filename": str(part)})

        if out_file.exists():
            ts = int(time.time())
            out_file = out_file.with_name(out_file.stem + f"_{ts}" + out_file.suffix)

        part.replace(out_file)
        emit_cb({"status": "finished", "pct": 100.0, "speed_bps": 0.0, "eta": 0, "filename": str(out_file)})
        return 0
    except Exception:
        return 1


def _is_cookie_copy_error(msg: str) -> bool:
    m = (msg or "").lower()
    return (
        ("could not copy" in m and "cookie" in m and ("chrome" in m or "edge" in m or "chromium" in m or "brave" in m))
        or ("failed to load cookies" in m)
        or ("cookiesfrombrowser" in m)
    )


# =========================
# ===== yt-dlp opts =======
# =========================
def _video_format(max_res: Optional[int], merge: bool) -> str:
    if merge:
        if max_res:
            return (
                f"bv*[ext=mp4][height<={max_res}]+ba[ext=m4a]/"
                f"bv*[height<={max_res}]+ba/"
                f"b[height<={max_res}]/b"
            ).replace(" ", "")
        return "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b"

    if max_res:
        return (
            f"b[ext=mp4][height<={max_res}]/"
            f"b[height<={max_res}]/"
            f"bestvideo*[height<={max_res}]+bestaudio/"
            f"best[height<={max_res}]/best"
        ).replace(" ", "")
    return "b[ext=mp4]/b/bestvideo*+bestaudio/best"


def build_ydl_options(
    out_folder: str,
    subfolder: str,
    audio_only: bool,
    max_res: Optional[int],
    allow_playlist: bool,
    playlist_end: Optional[int],
    playlist_items: Optional[str],
    use_cookies: bool,
    prefer_instagram: bool = False,
    prefer_pinterest: bool = False,
) -> Dict:
    base_root = normalize_out_dir(out_folder)
    subfolder = safe_name(subfolder)

    base = base_root / subfolder
    base.mkdir(parents=True, exist_ok=True)

    merge = (not audio_only) and ffmpeg_ready()
    outtmpl = str(base / "%(title)s.%(ext)s")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    if prefer_instagram:
        headers["Referer"] = "https://www.instagram.com/"
        headers["Origin"] = "https://www.instagram.com"
    if prefer_pinterest:
        headers["Referer"] = "https://www.pinterest.com/"
        headers["Origin"] = "https://www.pinterest.com"

    opts: Dict = {
        "outtmpl": outtmpl,
        "continuedl": True,
        "overwrites": False,
        "ignoreerrors": True,
        "retries": 12,
        "fragment_retries": 12,
        "file_access_retries": 10,
        "windowsfilenames": True,
        "noprogress": True,
        "quiet": True,
        "no_warnings": True,
        "consoletitle": False,

        "extractor_retries": 6,
        "socket_timeout": 45,
        "geo_bypass": True,
        "nocheckcertificate": True,

        # ✅ speed boosts
        "concurrent_fragment_downloads": int(FAST_CONCURRENT_FRAGMENTS),
        "http_chunk_size": int(FAST_HTTP_CHUNK_SIZE),
        "buffersize": int(FAST_BUFFER_SIZE),

        "http_headers": headers,
    }

    opts["noplaylist"] = (not allow_playlist)

    if playlist_end is not None:
        opts["playlistend"] = int(playlist_end)

    if playlist_items:
        opts["playlist_items"] = playlist_items

    if use_cookies:
        cfp = cookie_txt_path()
        if cfp.exists():
            opts["cookiefile"] = str(cfp)
        else:
            # default first try chrome (fallback will be handled in worker)
            opts["cookiesfrombrowser"] = ("chrome",)

    if audio_only:
        opts["format"] = "bestaudio/best"
    else:
        opts["format"] = _video_format(max_res=max_res, merge=merge)
        if merge:
            opts["merge_output_format"] = "mp4"

    return opts


# =========================
# ===== Probe count (py) ==
# =========================
def probe_entries_count_py(yt_dlp_mod, url: str, use_cookies: bool) -> Tuple[bool, int, str]:
    try:
        tmp: Dict = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "skip_download": True,
        }
        if use_cookies:
            cfp = cookie_txt_path()
            if cfp.exists():
                tmp["cookiefile"] = str(cfp)
            else:
                tmp["cookiesfrombrowser"] = ("chrome",)

        with yt_dlp_mod.YoutubeDL(tmp) as ydl:
            info = ydl.extract_info(url, download=False)
            entries = info.get("entries") or []
            return True, len(list(entries)), "ok"
    except Exception as e:
        return False, 0, str(e)


def instagram_needs_cookies(backend_type: str, yt_dlp_mod, url: str) -> bool:
    if backend_type != "py" or yt_dlp_mod is None:
        return True
    ok, count, _ = probe_entries_count_py(yt_dlp_mod, url, use_cookies=False)
    if ok and count > 0:
        return False
    ok2, count2, _ = probe_entries_count_py(yt_dlp_mod, url, use_cookies=True)
    return bool(ok2 and count2 > 0)


# =========================
# ===== Pinterest fallback =
# =========================
def resolve_redirect_final(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers=_smart_headers_for_direct(url))
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.geturl() or url
    except Exception:
        return url


def fetch_text(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers=_smart_headers_for_direct(url))
        with urllib.request.urlopen(req, timeout=35) as resp:
            raw = resp.read()
        return raw.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def pinterest_extract_media_urls(url: str) -> List[str]:
    final_url = resolve_redirect_final(url)
    html = fetch_text(final_url)
    if not html:
        return []
    found: List[str] = []
    mp4_patterns = [
        r'https?://v\.pinimg\.com/[^"\']+?\.mp4[^"\']*',
        r'https?://video-downloads\.pinterest\.com/[^"\']+?\.mp4[^"\']*',
        r'https?://i\.pinimg\.com/[^"\']+?\.mp4[^"\']*',
    ]
    for pat in mp4_patterns:
        for m in re.findall(pat, html, flags=re.I):
            if m and m not in found:
                found.append(m)

    m3u8_patterns = [
        r'https?://v\.pinimg\.com/[^"\']+?\.m3u8[^"\']*',
        r'https?://video-downloads\.pinterest\.com/[^"\']+?\.m3u8[^"\']*',
    ]
    for pat in m3u8_patterns:
        for m in re.findall(pat, html, flags=re.I):
            if m and m not in found:
                found.append(m)

    cleaned: List[str] = []
    for u in found:
        u2 = u.replace("\\u002F", "/").replace("\\/", "/").replace("&amp;", "&")
        if u2 not in cleaned:
            cleaned.append(u2)
    return cleaned


# =========================
# ===== Job Builder =======
# =========================
def build_job(
    backend_type: str,
    yt_dlp_mod,
    url: str,
    out_folder: str,
    kind_choice: str,
    audio_only: bool,
    max_res: Optional[int],
    use_cookies: bool
):
    if not url:
        raise ValueError("Empty URL")

    url = strip_tracking(url)
    auto_choice = normalize_kind_choice(kind_choice)
    kind = detect_kind(url) if auto_choice == "auto" else kind_choice

    # direct
    if kind == "direct_image":
        return "DIRECT_IMAGE", url, kind, None, url, 1, "photos"
    if kind == "direct_file":
        return "DIRECT_FILE", url, kind, None, url, 1, "direct_files"

    # youtube
    if kind == "yt_shorts":
        nurl = normalize_youtube_watch(url)
        opts = build_ydl_options(out_folder, "youtube_shorts", audio_only, max_res, allow_playlist=False,
                                playlist_end=None, playlist_items=None, use_cookies=use_cookies)
        return "YOUTUBE_SHORTS", nurl, kind, opts, None, 1, "youtube_shorts"

    if kind == "yt_video":
        nurl = normalize_youtube_watch(url)
        opts = build_ydl_options(out_folder, "youtube_video", audio_only, max_res, allow_playlist=False,
                                playlist_end=None, playlist_items=None, use_cookies=use_cookies)
        return "YOUTUBE_VIDEO", nurl, kind, opts, None, 1, "youtube_video"

    if kind == "yt_playlist":
        list_id = get_list_id(url)
        video_id = get_video_id(url)
        path = (urlparse(url).path or "").lower()
        purl = playlist_url(list_id) if (list_id and is_real_playlist_id(list_id)) else url

        if list_id and is_mix(list_id):
            if ("playlist" in path) and (not video_id):
                raise ValueError("Mix/Radio RD... direct /playlist URL sometimes fails. Use watch?v=...&list=RD...&start_radio=1")
            opts = build_ydl_options(out_folder, "youtube_mix", audio_only, max_res, allow_playlist=True,
                                    playlist_end=MIX_LIMIT, playlist_items=None, use_cookies=use_cookies)
            return f"YOUTUBE_MIX_FIRST_{MIX_LIMIT}", url, kind, opts, None, MIX_LIMIT, "youtube_mix"

        total = None
        if backend_type == "py" and yt_dlp_mod is not None:
            ok, count, _ = probe_entries_count_py(yt_dlp_mod, purl, use_cookies=False)
            if ok and count > 0:
                total = count
        opts = build_ydl_options(out_folder, "youtube_playlist", audio_only, max_res, allow_playlist=True,
                                playlist_end=total, playlist_items=None, use_cookies=use_cookies)
        return "YOUTUBE_PLAYLIST", purl, kind, opts, None, (total or 0), "youtube_playlist"

    # instagram
    if kind == "ig_reel":
        nurl = normalize_instagram(url)
        opts = build_ydl_options(out_folder, "instagram_reels", audio_only, max_res, allow_playlist=False,
                                playlist_end=None, playlist_items=None, use_cookies=use_cookies, prefer_instagram=True)
        return "INSTAGRAM_REEL", nurl, kind, opts, None, 1, "instagram_reels"

    if kind == "ig_post":
        nurl = normalize_instagram(url)
        if (not use_cookies) and instagram_needs_cookies(backend_type, yt_dlp_mod, nurl):
            raise ValueError("Instagram posts require cookies/login. Put cookies.txt next to EXE, or allow cookies.")
        opts = build_ydl_options(out_folder, "instagram_posts", audio_only, max_res, allow_playlist=True,
                                playlist_end=None, playlist_items=None, use_cookies=use_cookies, prefer_instagram=True)
        return "INSTAGRAM_POST", nurl, kind, opts, None, 0, "instagram_posts"

    # pinterest
    if kind == "pinterest":
        nurl = normalize_pinterest(url)
        use_cookies_p = bool(cookie_txt_path().exists())
        opts = build_ydl_options(out_folder, "pinterest", audio_only, max_res, allow_playlist=False,
                                playlist_end=None, playlist_items=None, use_cookies=use_cookies_p, prefer_pinterest=True)
        return "PINTEREST", nurl, kind, opts, None, 1, "pinterest"

    # generic
    opts = build_ydl_options(out_folder, "generic", audio_only, max_res, allow_playlist=False,
                            playlist_end=CHANNEL_LIMIT, playlist_items=None, use_cookies=use_cookies)
    return f"GENERIC_LIMIT_{CHANNEL_LIMIT}", url, kind, opts, None, 1, "generic"


# =========================
# ===== Font Loader =======
# =========================
def load_slytheris_bloodie_font() -> str:
    base = app_runtime_dir()

    candidate_files = [
        "Slytheris Bloodie.ttf",
        "SlytherisBloodie.ttf",
        "Slytheris_Bloodie.ttf",
        "SlytherisBloodieFont.ttf",
        "Slytheris Bloodie Font.ttf",
    ]

    for fn in candidate_files:
        fp = base / fn
        if fp.exists():
            fid = QtGui.QFontDatabase.addApplicationFont(str(fp))
            if fid != -1:
                fams = QtGui.QFontDatabase.applicationFontFamilies(fid)
                if fams:
                    return fams[0]

    installed = set(QtGui.QFontDatabase.families())
    for name in ["Slytheris Bloodie", "SlytherisBloodie", "Slytheris Bloodie Font"]:
        if name in installed:
            return name

    return "Consolas"


# =========================
# ===== Neon Red Hacker HUD
# =========================
HUD_BG_1 = QtGui.QColor(0, 0, 0)
HUD_BG_2 = QtGui.QColor(0, 0, 0)

HUD_LINE = QtGui.QColor(255, 0, 0)      # neon red
HUD_LINE_2 = QtGui.QColor(255, 16, 16)  # highlight
HUD_TEXT = QtGui.QColor(255, 0, 0)
HUD_DIM = QtGui.QColor(255, 0, 0, 32)
HUD_GLOW = QtGui.QColor(255, 0, 0, 190)


def apply_glow(widget: QtWidgets.QWidget, color: QtGui.QColor, blur: int = 28, strength: int = 1):
    fx = QtWidgets.QGraphicsDropShadowEffect(widget)
    fx.setBlurRadius(blur)
    fx.setOffset(0, 0)
    fx.setColor(color)
    widget.setGraphicsEffect(fx)


class HudBackground(QtWidgets.QWidget):
    """Static cyber background with subtle grid + noise (no animated blur)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._seed = random.randint(1, 999999)

    def paintEvent(self, e: QtGui.QPaintEvent):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, False)

        grad = QtGui.QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, HUD_BG_1)
        grad.setColorAt(1.0, HUD_BG_2)
        p.fillRect(self.rect(), grad)

        # grid
        p.setPen(QtGui.QPen(QtGui.QColor(HUD_LINE.red(), HUD_LINE.green(), HUD_LINE.blue(), 18), 1))
        step = 28
        for x in range(0, self.width(), step):
            p.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), step):
            p.drawLine(0, y, self.width(), y)

        # diagonal cyber traces
        p.setPen(QtGui.QPen(QtGui.QColor(HUD_LINE.red(), HUD_LINE.green(), HUD_LINE.blue(), 14), 1))
        for i in range(-self.height(), self.width(), 80):
            p.drawLine(i, 0, i + self.height(), self.height())

        # subtle static noise (fixed)
        random.seed(self._seed)
        p.setPen(QtGui.QPen(QtGui.QColor(255, 255, 255, 16), 1))
        for _ in range(220):
            x = random.randint(0, max(0, self.width() - 1))
            y = random.randint(0, max(0, self.height() - 1))
            p.drawPoint(x, y)

        p.end()


class ScanlinesOverlay(QtWidgets.QWidget):
    """Static scanlines + vignette."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.enabled = ENABLE_SCANLINES

    def paintEvent(self, e: QtGui.QPaintEvent) -> None:
        if not self.enabled:
            return
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, False)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QtGui.QColor(0, 0, 0, 22))
        for y in range(0, self.height(), 3):
            p.drawRect(0, y, self.width(), 1)

        # vignette
        center = self.rect().center()
        rad = float(max(self.width(), self.height())) * 0.92
        grad = QtGui.QRadialGradient(QtCore.QPointF(float(center.x()), float(center.y())), rad)
        grad.setColorAt(0.0, QtGui.QColor(0, 0, 0, 0))
        grad.setColorAt(0.78, QtGui.QColor(0, 0, 0, 60))
        grad.setColorAt(1.0, QtGui.QColor(0, 0, 0, 170))
        p.setBrush(grad)
        p.drawRect(self.rect())
        p.end()


class HudPanel(QtWidgets.QFrame):
    """HUD panel with neon glow."""
    def __init__(self, title: str, badge: str = "", parent=None):
        super().__init__(parent)
        self.title = title
        self.badge = badge

        self.setObjectName("hudPanel")
        self.setMinimumHeight(120)
        self.setMinimumWidth(200)

        self._wrap = QtWidgets.QVBoxLayout(self)
        self._wrap.setContentsMargins(10, 10, 10, 10)
        self._wrap.setSpacing(8)

        bar = QtWidgets.QHBoxLayout()
        bar.setContentsMargins(6, 2, 6, 2)

        self.icon_lbl = QtWidgets.QLabel("▣")
        self.icon_lbl.setFixedWidth(18)
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title_lbl = QtWidgets.QLabel(self.title)
        self.title_lbl.setObjectName("hudTitle")

        self.badge_lbl = QtWidgets.QLabel(self.badge)
        self.badge_lbl.setObjectName("hudBadge")
        self.badge_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.btn_exit = QtWidgets.QPushButton("✕")
        self.btn_exit.setObjectName("hudX")
        self.btn_exit.setFixedSize(26, 22)

        bar.addWidget(self.icon_lbl)
        bar.addWidget(self.title_lbl, 1)
        bar.addWidget(self.badge_lbl, 0)
        bar.addWidget(self.btn_exit, 0)

        self._wrap.addLayout(bar)

        line = QtWidgets.QFrame()
        line.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        line.setObjectName("hudLine")
        self._wrap.addWidget(line)

        self.body = QtWidgets.QWidget()
        self.body_lay = QtWidgets.QVBoxLayout(self.body)
        self.body_lay.setContentsMargins(6, 6, 6, 6)
        self.body_lay.setSpacing(8)
        self._wrap.addWidget(self.body, 1)

        # ✅ HEAVY GLOW
        apply_glow(self, QtGui.QColor(255, 0, 0, 255), blur=85)

    def paintEvent(self, e: QtGui.QPaintEvent):
        super().paintEvent(e)
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

        r = self.rect().adjusted(1, 1, -1, -1)

        # ✅ OUTER GLOW RING (3px as asked)
        glow_pen = QtGui.QPen(QtGui.QColor(255, 0, 0, 160), 3)
        p.setPen(glow_pen)
        p.setBrush(QtCore.Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r, 12, 12)

        # ✅ MAIN BORDER (3px)
        pen = QtGui.QPen(QtGui.QColor(255, 0, 0, 245), 3.0)
        p.setPen(pen)
        p.setBrush(QtGui.QColor(0, 0, 0, 190))
        p.drawRoundedRect(r, 10, 10)

        # ✅ INNER BORDER (andar wala) — 3px
        inner = r.adjusted(9, 9, -9, -9)
        p.setBrush(QtCore.Qt.BrushStyle.NoBrush)

        # inner glow ring (3px)
        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 90), 3))
        p.drawRoundedRect(inner, 9, 9)

        # inner hard border (3px)
        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 235), 3.0))
        p.drawRoundedRect(inner, 9, 9)

        # corner brackets (3px)
        p.setPen(QtGui.QPen(QtGui.QColor(HUD_LINE_2.red(), HUD_LINE_2.green(), HUD_LINE_2.blue(), 240), 3.0))
        c = 14
        p.drawLine(r.left()+6, r.top()+c, r.left()+6, r.top()+6)
        p.drawLine(r.left()+6, r.top()+6, r.left()+c, r.top()+6)

        p.drawLine(r.right()-6, r.top()+c, r.right()-6, r.top()+6)
        p.drawLine(r.right()-6, r.top()+6, r.right()-c, r.top()+6)

        p.drawLine(r.left()+6, r.bottom()-c, r.left()+6, r.bottom()-6)
        p.drawLine(r.left()+6, r.bottom()-6, r.left()+c, r.bottom()-6)

        p.drawLine(r.right()-6, r.bottom()-c, r.right()-6, r.bottom()-6)
        p.drawLine(r.right()-6, r.bottom()-6, r.right()-c, r.bottom()-6)

        p.end()


def hud_textbox(readonly=True) -> QtWidgets.QPlainTextEdit:
    t = QtWidgets.QPlainTextEdit()
    t.setReadOnly(readonly)
    t.setLineWrapMode(QtWidgets.QPlainTextEdit.LineWrapMode.NoWrap)
    t.setObjectName("hudText")
    t.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    t.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    return t


# =========================
# ===== Download Graph =====
# =========================
class SpeedGraph(QtWidgets.QWidget):
    """
    ✅ New animation (download-driven):
    - Sweep line moves by download % (not random)
    - Pulse intensity reacts to speed
    - Visual "charge bar" fills by progress
    """
    def __init__(self, parent=None, max_points: int = 90):
        super().__init__(parent)
        self._pts = deque(maxlen=max_points)
        self._last = 0.0
        self._last_pct = 0.0
        self._phase = 0
        self.setMinimumHeight(120)

        self._anim = QtCore.QTimer(self)
        self._anim.timeout.connect(self._tick)
        self._anim.start(50)  # ~20 fps

    def _tick(self):
        self._phase = (self._phase + 1) % 1000000
        self.update()

    def reset(self):
        self._pts.clear()
        self._last = 0.0
        self._last_pct = 0.0
        self.update()

    def push(self, mbps: float, pct: Optional[float] = None):
        try:
            mbps = float(mbps)
        except Exception:
            mbps = 0.0
        self._last = mbps

        if pct is not None:
            try:
                self._last_pct = max(0.0, min(100.0, float(pct)))
            except Exception:
                pass

        self._pts.append(mbps)
        self.update()

    def _y_at_x(self, poly: QtGui.QPolygonF, x: float) -> float:
        if poly.isEmpty():
            return 0.0
        pts = [poly[i] for i in range(poly.count())]
        for i in range(len(pts) - 1):
            a = pts[i]
            b = pts[i + 1]
            if (a.x() <= x <= b.x()) or (b.x() <= x <= a.x()):
                dx = b.x() - a.x()
                if abs(dx) < 1e-6:
                    return float(b.y())
                t = (x - a.x()) / dx
                return float(a.y() + t * (b.y() - a.y()))
        return float(pts[-1].y())

    def paintEvent(self, e: QtGui.QPaintEvent):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

        r = self.rect().adjusted(3, 3, -3, -3)

        p.fillRect(self.rect(), QtGui.QColor(0, 0, 0, 235))

        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 170), 3))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r, 12, 12)

        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 245), 3.0))
        p.drawRoundedRect(r, 10, 10)

        inner = r.adjusted(10, 10, -10, -10)
        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 90), 3))
        p.drawRoundedRect(inner, 9, 9)
        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 235), 3.0))
        p.drawRoundedRect(inner, 9, 9)

        fill_w = int((self._last_pct / 100.0) * max(1, inner.width()))
        pulse = 0.5 + 0.5 * math.sin(self._phase / max(2.0, 10.0 - min(8.0, self._last * 1.2)))
        alpha = int(25 + 60 * pulse)
        p.fillRect(inner.left(), inner.bottom() - 14, fill_w, 10, QtGui.QColor(255, 0, 0, alpha))

        sx = inner.left() + fill_w
        sweep_alpha = int(80 + 120 * pulse)
        p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, sweep_alpha), 3))
        p.drawLine(sx, inner.top() + 6, sx, inner.bottom() - 18)

        if len(self._pts) >= 2 and inner.width() > 10 and inner.height() > 10:
            mx = max(1e-6, max(self._pts))
            n = len(self._pts)
            xstep = inner.width() / max(1, (n - 1))

            poly = QtGui.QPolygonF()
            for i, v in enumerate(self._pts):
                x = inner.left() + i * xstep
                y = inner.bottom() - (v / mx) * (inner.height() - 24) - 18
                poly.append(QtCore.QPointF(float(x), float(y)))

            path = QtGui.QPainterPath()
            path.moveTo(poly[0])
            for pt in [poly[i] for i in range(1, poly.count())]:
                path.lineTo(pt)
            path.lineTo(QtCore.QPointF(float(inner.right()), float(inner.bottom() - 18)))
            path.lineTo(QtCore.QPointF(float(inner.left()), float(inner.bottom() - 18)))
            path.closeSubpath()

            fillg = QtGui.QLinearGradient(0, inner.top(), 0, inner.bottom())
            fillg.setColorAt(0.0, QtGui.QColor(255, 0, 0, 55))
            fillg.setColorAt(1.0, QtGui.QColor(255, 0, 0, 0))
            p.fillPath(path, fillg)

            p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 55), 7))
            p.drawPolyline(poly)
            p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 120), 4))
            p.drawPolyline(poly)
            p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 240), 2.2))
            p.drawPolyline(poly)

            yy = self._y_at_x(poly, float(sx))
            dot = QtCore.QPointF(float(sx), float(yy))
            dot_r = 6 + int(4 * pulse)
            p.setBrush(QtGui.QColor(255, 0, 0, 230))
            p.setPen(QtGui.QPen(QtGui.QColor(255, 0, 0, 90), 7))
            p.drawEllipse(dot, dot_r + 3, dot_r + 3)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(dot, dot_r, dot_r)

        p.setPen(QtGui.QPen(QtGui.QColor(255, 220, 230, 240), 1))
        p.drawText(inner.adjusted(10, 8, -10, -8),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                   f"SPD {self._last:0.2f} MB/s  •  {self._last_pct:0.0f}%")
        p.end()


# =========================
# ===== CLI progress parser
# =========================
def parse_cli_progress(line: str) -> Optional[dict]:
    m = re.search(r"\[download\]\s+(\d+(?:\.\d+)?)%", line)
    if not m:
        return None
    pct = float(m.group(1))
    spd = 0.0
    eta = 0
    ms = re.search(r"at\s+([\d\.]+)(KiB|MiB|GiB)/s", line)
    if ms:
        v = float(ms.group(1))
        unit = ms.group(2)
        mult = 1.0
        if unit == "KiB":
            mult = 1024.0
        elif unit == "MiB":
            mult = 1024.0 * 1024.0
        elif unit == "GiB":
            mult = 1024.0 * 1024.0 * 1024.0
        spd = v * mult
    me = re.search(r"ETA\s+(\d+):(\d+)", line)
    if me:
        eta = int(me.group(1)) * 60 + int(me.group(2))
    return {"pct": pct, "speed_bps": spd, "eta": eta}


def cli_args_from_opts(url: str, opts: Dict) -> List[str]:
    args = [
        "--newline",
        "--ignore-errors",
        "--no-warnings",
        "--retries", str(opts.get("retries", 12)),
        "--fragment-retries", str(opts.get("fragment_retries", 12)),
        "--concurrent-fragments", str(opts.get("concurrent_fragment_downloads", FAST_CONCURRENT_FRAGMENTS)),
        "--http-chunk-size", str(opts.get("http_chunk_size", FAST_HTTP_CHUNK_SIZE)),
        "--buffer-size", str(opts.get("buffersize", FAST_BUFFER_SIZE)),
        "--windows-filenames",
        "--no-overwrites",
        "-c",
        "-o", str(opts.get("outtmpl")),
    ]
    if opts.get("noplaylist", False):
        args += ["--no-playlist"]
    if opts.get("playlistend") is not None:
        args += ["--playlist-end", str(opts["playlistend"])]
    if opts.get("playlist_items"):
        args += ["--playlist-items", str(opts["playlist_items"])]
    if opts.get("format"):
        args += ["-f", str(opts["format"])]
    if opts.get("merge_output_format"):
        args += ["--merge-output-format", str(opts["merge_output_format"])]

    hh = opts.get("http_headers") or {}
    if hh.get("User-Agent"):
        args += ["--user-agent", str(hh["User-Agent"])]
    if hh.get("Referer"):
        args += ["--add-header", f"Referer:{hh['Referer']}"]
    if hh.get("Origin"):
        args += ["--add-header", f"Origin:{hh['Origin']}"]
    if hh.get("Accept-Language"):
        args += ["--add-header", f"Accept-Language:{hh['Accept-Language']}"]

    if opts.get("cookiefile"):
        args += ["--cookies", str(opts["cookiefile"])]
    elif opts.get("cookiesfrombrowser"):
        b = "chrome"
        try:
            cb = opts.get("cookiesfrombrowser")
            if isinstance(cb, (tuple, list)) and cb:
                b = str(cb[0])
            elif isinstance(cb, str) and cb:
                b = cb
        except Exception:
            b = "chrome"
        args += ["--cookies-from-browser", b]

    args += [url]
    return args


# =========================
# ===== Downloader Thread ==
# =========================
class StopRequested(Exception):
    pass


class YDLLogger:
    def __init__(self, emit_log):
        self.emit_log = emit_log

    def debug(self, msg):
        if msg:
            self.emit_log(str(msg) + "\n")

    def warning(self, msg):
        if msg:
            self.emit_log("[WARN] " + str(msg) + "\n")

    def error(self, msg):
        if msg:
            self.emit_log("[ERROR] " + str(msg) + "\n")


class DownloaderWorker(QtCore.QThread):
    log = QtCore.pyqtSignal(str)
    stats = QtCore.pyqtSignal(dict)
    event = QtCore.pyqtSignal(str)
    progress = QtCore.pyqtSignal(dict)
    finished_ok = QtCore.pyqtSignal(int)

    def __init__(
        self,
        backend_type: str,
        ydl_mod,
        ydl_exe: Optional[str],
        mode_label: str,
        url: str,
        out_folder: str,
        kind: str,
        ydl_opts: Optional[Dict],
        direct_url: Optional[str],
        items_total: int,
        subfolder: str
    ):
        super().__init__()
        self.backend_type = backend_type
        self.ydl_mod = ydl_mod
        self.ydl_exe = ydl_exe

        self.mode_label = mode_label
        self.url = url
        self.out_folder = out_folder
        self.kind = kind
        self.ydl_opts = ydl_opts
        self.direct_url = direct_url
        self.items_total = int(items_total or 0)
        self.subfolder = subfolder

        self._stop = False
        self._start_ts = 0.0
        self._files_before = set()
        self._items_done = 0
        self._proc: Optional[subprocess.Popen] = None

    def stop(self):
        self._stop = True
        try:
            if self._proc and self._proc.poll() is None:
                self._proc.terminate()
        except Exception:
            pass

    def _snapshot_files(self) -> set:
        out = set()
        base = normalize_out_dir(self.out_folder)
        if not base.exists():
            return out
        for p in base.rglob("*"):
            if p.is_file():
                out.add(str(p))
        return out

    def _emit_stats_basic(self, current_target: str = "-"):
        files_now = self._snapshot_files()
        new_files = len(files_now - self._files_before)
        elapsed = max(0.001, time.time() - self._start_ts)
        speed = new_files / elapsed
        self.stats.emit({
            "uptime": elapsed,
            "target": current_target,
            "files": len(files_now),
            "new_files": new_files,
            "speed": speed,
            "items_done": self._items_done,
            "items_total": self.items_total,
        })

    def _emit_progress(self, pct: float, speed_bps: float, eta: int, status: str, filename: str = ""):
        self.progress.emit({
            "pct": float(pct or 0.0),
            "speed_bps": float(speed_bps or 0.0),
            "eta": int(eta or 0),
            "status": status,
            "filename": filename or "",
            "items_done": int(self._items_done),
            "items_total": int(self.items_total),
        })

    def _hook(self, d: dict):
        if self._stop:
            raise StopRequested()

        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            pct = (done / total * 100.0) if total else 0.0
            spd = d.get("speed") or 0
            eta = d.get("eta") or 0
            fn = d.get("filename") or ""
            self.event.emit("Downloading…")
            self.log.emit(f"[download] {pct:5.1f}%  speed={spd/1024/1024:0.2f}MB/s  eta={eta}s\n")
            if fn:
                self.log.emit(f"         -> {fn}\n")
            self._emit_progress(pct, spd, eta, "downloading", fn)
            self._emit_stats_basic(self.url)

        elif status == "finished":
            fn = d.get("filename") or ""
            self._items_done += 1 if self.items_total != 1 else 1
            self.event.emit("Item completed")
            self.log.emit("[done] Finished downloading\n")
            if fn:
                self.log.emit(f"       -> {fn}\n")
            self._emit_progress(100.0, 0.0, 0, "finished", fn)
            self._emit_stats_basic(self.url)

    def _run_cli_with_cookie_fallback(self) -> int:
        if not self.ydl_exe:
            return 1

        base_opts = dict(self.ydl_opts or {})

        # Build cookie browser list only if cookiesfrombrowser active
        browsers: List[str] = []
        if base_opts.get("cookiefile"):
            browsers = []
        elif base_opts.get("cookiesfrombrowser"):
            existing = "chrome"
            try:
                cb = base_opts.get("cookiesfrombrowser")
                if isinstance(cb, (tuple, list)) and cb:
                    existing = str(cb[0])
                elif isinstance(cb, str) and cb:
                    existing = cb
            except Exception:
                existing = "chrome"

            seen = set()
            ordered = []
            for b in [existing] + COOKIE_BROWSER_TRY_ORDER:
                b2 = (b or "").strip().lower()
                if not b2 or b2 in seen:
                    continue
                seen.add(b2)
                ordered.append(b2)
            browsers = ordered

        # ✅ Instagram REEL: try WITHOUT cookies first, then cookie attempts
        attempts: List[Tuple[Dict, str, bool]] = []  # (opts, hint, no_cookie)
        if self.kind == "ig_reel" and (base_opts.get("cookiefile") or base_opts.get("cookiesfrombrowser")):
            o0 = dict(base_opts)
            o0.pop("cookiefile", None)
            o0.pop("cookiesfrombrowser", None)
            attempts.append((o0, " (no-cookies)", True))

        if base_opts.get("cookiefile"):
            attempts.append((dict(base_opts), " (cookies=file)", False))
        elif base_opts.get("cookiesfrombrowser") and browsers:
            for br in browsers:
                o = dict(base_opts)
                o.pop("cookiefile", None)
                o["cookiesfrombrowser"] = (br,)
                attempts.append((o, f" (cookies={br})", False))
        else:
            attempts.append((dict(base_opts), "", False))

        for idx, (opts, hint, no_cookie) in enumerate(attempts):
            if self._stop:
                return 2

            if no_cookie:
                self.log.emit("[INFO ] Instagram reel: trying without cookies first…\n")
            else:
                if opts.get("cookiefile"):
                    self.log.emit("[INFO ] Using cookies.txt\n")
                elif opts.get("cookiesfrombrowser"):
                    try:
                        cb = opts.get("cookiesfrombrowser")
                        br = str(cb[0]) if isinstance(cb, (tuple, list)) and cb else str(cb)
                        self.log.emit(f"[INFO ] Using browser cookies: {br}\n")
                    except Exception:
                        pass

            args = [self.ydl_exe] + cli_args_from_opts(self.url, opts)
            self.log.emit("[CLI ] " + " ".join(args) + "\n")

            cookie_error = False
            self._proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

            while True:
                if self._stop:
                    try:
                        if self._proc and self._proc.poll() is None:
                            self._proc.terminate()
                    except Exception:
                        pass
                    return 2

                line = self._proc.stdout.readline() if self._proc.stdout else ""
                if not line:
                    break

                self.log.emit(line)
                if _is_cookie_copy_error(line):
                    cookie_error = True

                pr = parse_cli_progress(line)
                if pr:
                    self._emit_progress(pr["pct"], pr["speed_bps"], pr["eta"], "downloading", "")

            rc = self._proc.wait()
            if self._stop:
                return 2

            if rc == 0:
                self._items_done += 1
                self._emit_progress(100.0, 0.0, 0, "finished", "")
                return 0

            # decide retry
            if idx < (len(attempts) - 1):
                if no_cookie:
                    self.log.emit("[INFO ] Reel needs cookies/login. Retrying with cookies…\n")
                    continue
                if cookie_error:
                    self.log.emit("[WARN] Cookies failed (browser DB copy). Trying next…\n")
                    continue

            return 1

        return 1

    def _pinterest_fallback(self) -> int:
        self.event.emit("Pinterest fallback scan…")
        urls = pinterest_extract_media_urls(self.url)
        if not urls:
            self.log.emit("[ERROR] Pinterest fallback could not find video url.\n")
            return 1
        mp4s = [u for u in urls if ".mp4" in u.lower()]
        chosen = mp4s[0] if mp4s else urls[0]

        base = normalize_out_dir(self.out_folder) / safe_name(self.subfolder)
        base.mkdir(parents=True, exist_ok=True)
        ext = _guess_ext_from_url(chosen, "mp4")
        out_file = base / safe_name(f"pinterest_{int(time.time())}.{ext}")

        def emit_cb(pr: dict):
            self._emit_progress(float(pr.get("pct", 0.0) or 0.0),
                                float(pr.get("speed_bps", 0.0) or 0.0),
                                int(pr.get("eta", 0) or 0),
                                pr.get("status", "downloading"),
                                pr.get("filename", "") or "")

        code = download_direct_file_resume(chosen, out_file, lambda: self._stop, emit_cb)
        if code == 0:
            self._items_done += 1
        return code

    def run(self):
        self._start_ts = time.time()
        self._files_before = self._snapshot_files()

        self.event.emit("Console armed")
        self.log.emit(f"[BOOT] {APP_NAME} core online (Neon Red)\n")
        self.log.emit(f"[MODE] {self.mode_label}\n")
        self.log.emit(f"[KIND] {self.kind}\n")
        self.log.emit(f"[TGT ] {self.url}\n\n")

        if self.kind == "direct_image" and self.direct_url:
            self.event.emit("Direct image detected")
            code = download_direct_image(self.direct_url, self.out_folder)
            self._emit_stats_basic(self.direct_url)
            self._emit_progress(100.0 if code == 0 else 0.0, 0.0, 0, "finished" if code == 0 else "failed", "")
            self.finished_ok.emit(code)
            return

        if self.kind == "direct_file" and self.direct_url:
            base = normalize_out_dir(self.out_folder) / safe_name(self.subfolder)
            base.mkdir(parents=True, exist_ok=True)
            ext = _guess_ext_from_url(self.direct_url, "mp4")
            out_file = base / safe_name(f"file_{int(time.time())}.{ext}")

            def emit_cb(pr: dict):
                self._emit_progress(float(pr.get("pct", 0.0) or 0.0),
                                    float(pr.get("speed_bps", 0.0) or 0.0),
                                    int(pr.get("eta", 0) or 0),
                                    pr.get("status", "downloading"),
                                    pr.get("filename", "") or "")

            code = download_direct_file_resume(self.direct_url, out_file, lambda: self._stop, emit_cb)
            self._emit_stats_basic(self.direct_url)
            self.finished_ok.emit(code)
            return

        if self.backend_type == "py" and self.ydl_mod is not None:
            try:
                ensure_local_bins_on_path()
                base_opts = dict(self.ydl_opts or {})
                base_opts["logger"] = YDLLogger(lambda s: self.log.emit(s))
                base_opts["progress_hooks"] = [self._hook]

                # Build cookie try-list (existing behavior)
                cookie_try_list: List[Dict] = [dict(base_opts)]
                if (not base_opts.get("cookiefile")) and base_opts.get("cookiesfrombrowser"):
                    existing = "chrome"
                    try:
                        cb = base_opts.get("cookiesfrombrowser")
                        if isinstance(cb, (tuple, list)) and cb:
                            existing = str(cb[0])
                        elif isinstance(cb, str) and cb:
                            existing = cb
                    except Exception:
                        existing = "chrome"

                    seen = set()
                    ordered = []
                    for b in [existing] + COOKIE_BROWSER_TRY_ORDER:
                        b2 = (b or "").strip().lower()
                        if not b2 or b2 in seen:
                            continue
                        seen.add(b2)
                        ordered.append(b2)

                    cookie_try_list = []
                    for b in ordered:
                        o = dict(base_opts)
                        o.pop("cookiefile", None)
                        o["cookiesfrombrowser"] = (b,)
                        cookie_try_list.append(o)

                # ✅ Instagram REEL: try WITHOUT cookies first (public reels), then cookie list
                try_list: List[Tuple[Dict, bool]] = []  # (opts, no_cookie)
                if self.kind == "ig_reel" and (base_opts.get("cookiefile") or base_opts.get("cookiesfrombrowser")):
                    o0 = dict(base_opts)
                    o0.pop("cookiefile", None)
                    o0.pop("cookiesfrombrowser", None)
                    try_list.append((o0, True))
                for o in cookie_try_list:
                    try_list.append((o, False))

                last_err = None
                ok_run = False
                for i, (opts, no_cookie) in enumerate(try_list):
                    if self._stop:
                        raise StopRequested()

                    if no_cookie:
                        self.log.emit("[INFO ] Instagram reel: trying without cookies first…\n")
                    else:
                        br = ""
                        if opts.get("cookiefile"):
                            self.log.emit("[INFO ] Using cookies.txt\n")
                        elif opts.get("cookiesfrombrowser"):
                            try:
                                cb = opts.get("cookiesfrombrowser")
                                if isinstance(cb, (tuple, list)) and cb:
                                    br = str(cb[0])
                                elif isinstance(cb, str):
                                    br = cb
                            except Exception:
                                br = ""
                        if br:
                            self.log.emit(f"[INFO ] Using browser cookies: {br}\n")

                    try:
                        with self.ydl_mod.YoutubeDL(opts) as ydl:
                            ydl.download([self.url])
                        ok_run = True
                        break
                    except StopRequested:
                        raise
                    except Exception as e:
                        last_err = e
                        msg = str(e)

                        # If first no-cookies try failed, always try next (cookies)
                        if no_cookie and i < (len(try_list) - 1):
                            self.log.emit("[INFO ] Reel needs cookies/login. Retrying with cookies…\n")
                            continue

                        # retry only for cookie/copy issues if more attempts remain
                        if _is_cookie_copy_error(msg) and i < (len(try_list) - 1):
                            self.log.emit("[WARN] Cookies failed (browser DB copy). Trying next browser...\n")
                            continue
                        raise

                if not ok_run and last_err:
                    raise last_err

                self.event.emit("Done")
                self._emit_stats_basic(self.url)
                self.finished_ok.emit(0)

            except StopRequested:
                self.log.emit("[INFO ] Paused by user.\n")
                self.event.emit("Paused")
                self._emit_stats_basic(self.url)
                self._emit_progress(0.0, 0.0, 0, "paused", "")
                self.finished_ok.emit(2)

            except Exception as e:
                msg = str(e)
                self.log.emit(f"[ERROR] {msg}\n")

                if "pinterest" in (self.url or "").lower():
                    self.log.emit("[INFO ] Trying Pinterest fallback…\n")
                    code = self._pinterest_fallback()
                    self.finished_ok.emit(code)
                    return

                if "instagram" in (self.url or "").lower():
                    cfp = cookie_txt_path()
                    if not cfp.exists():
                        self.log.emit(
                            "[TIP ] Instagram often needs login cookies.\n"
                            "      Put cookies.txt next to the EXE/script and try again.\n"
                            "      If browser cookies fail, close Chrome/Edge and retry.\n"
                        )

                self.event.emit("Failed")
                self._emit_stats_basic(self.url)
                self._emit_progress(0.0, 0.0, 0, "failed", "")
                self.finished_ok.emit(1)
            return

        if self.backend_type == "cli":
            code = self._run_cli_with_cookie_fallback()
            if code == 0:
                self.event.emit("Done")
            elif code == 2:
                self.event.emit("Paused")
            else:
                self.event.emit("Failed")
                if "pinterest" in (self.url or "").lower():
                    self.log.emit("[INFO ] Trying Pinterest fallback…\n")
                    code = self._pinterest_fallback()
            self._emit_stats_basic(self.url)
            self.finished_ok.emit(code)
            return

        self.log.emit("[ERROR] yt-dlp missing in this runtime.\n")
        self.log.emit("       Fix: run with .venv python OR put yt-dlp.exe next to EXE.\n")
        self.finished_ok.emit(1)


# =========================
# ===== Main Window =======
# =========================
def fmt_time(seconds: float) -> str:
    s = int(max(0, seconds))
    hh = s // 3600
    mm = (s % 3600) // 60
    ss = s % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def fmt_eta(seconds: int) -> str:
    try:
        seconds = int(seconds or 0)
    except Exception:
        seconds = 0
    m = seconds // 60
    s = seconds % 60
    if m >= 60:
        h = m // 60
        m2 = m % 60
        return f"{h:02d}:{m2:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} • 𝓗𝓤𝓓 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")
        self.resize(1200, 800)

        self.worker: Optional[DownloaderWorker] = None
        self.mono_font = load_slytheris_bloodie_font()

        self.backend_type, self.yt_dlp_mod, self.yt_dlp_exe = get_ydl_backend()

        self.bg = HudBackground()
        self.setCentralWidget(self.bg)

        grid = QtWidgets.QGridLayout(self.bg)
        grid.setContentsMargins(14, 14, 14, 14)
        grid.setSpacing(12)

        self.p_prog = HudPanel("𝓟𝓻𝓸𝓰𝓻𝓪𝓶𝓶𝓲𝓷𝓰 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")
        self.p_mid1 = HudPanel("𝓢𝓒𝓔𝓝𝓔")
        self.p_mid2 = HudPanel("𝓐𝓒𝓣𝓘𝓥𝓔")
        self.p_server = HudPanel("𝓐𝓬𝓬𝓮𝓼𝓼 𝓖𝓻𝓪𝓷𝓽𝓮𝓭")
        self.p_net = HudPanel("𝓝𝓮𝓽𝔀𝓸𝓻𝓴 𝓕𝓮𝓮𝓭")
        self.p_code = HudPanel("⚡ 𝓒𝓸𝓭𝓲𝓷𝓰 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")
        self.p_decode = HudPanel("⚡ 𝓓𝓮𝓬𝓸𝓭𝓲𝓷𝓰 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")

        for p in [self.p_prog, self.p_mid1, self.p_mid2, self.p_server, self.p_net, self.p_code, self.p_decode]:
            p.btn_exit.clicked.connect(self.close)
            apply_glow(p.btn_exit, QtGui.QColor(255, 0, 0, 200), blur=18)

        self._build_programming_console()
        self._build_mid_panels()
        self._build_server_panel()
        self._build_network_panel()
        self._build_coding_console()
        self._build_decoding_console()

        grid.addWidget(self.p_prog, 0, 0, 1, 2)

        mid_stack = QtWidgets.QVBoxLayout()
        mid_stack.setContentsMargins(0, 0, 0, 0)
        mid_stack.setSpacing(12)
        mid_wrap = QtWidgets.QWidget()
        mid_wrap.setLayout(mid_stack)
        mid_stack.addWidget(self.p_mid1, 1)
        mid_stack.addWidget(self.p_mid2, 1)
        grid.addWidget(mid_wrap, 0, 2, 1, 1)

        grid.addWidget(self.p_server, 0, 3, 1, 2)
        grid.addWidget(self.p_net, 1, 0, 1, 1)
        grid.addWidget(self.p_code, 1, 1, 1, 2)
        grid.addWidget(self.p_decode, 1, 3, 1, 2)

        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 2)
        grid.setColumnStretch(2, 1)
        grid.setColumnStretch(3, 2)
        grid.setColumnStretch(4, 2)
        grid.setRowStretch(0, 2)
        grid.setRowStretch(1, 2)

        self.status_strip = self._build_status_strip()
        grid.addWidget(self.status_strip, 2, 0, 1, 5)

        self.scan = ScanlinesOverlay(self.bg)
        self.scan.raise_()

        self._apply_styles()
        self._set_output_root(self.out_folder.text().strip() or "downloads")
        self._boot_texts()
        self._init_clock_timer()

    def resizeEvent(self, e: QtGui.QResizeEvent) -> None:
        super().resizeEvent(e)
        r = self.bg.rect()
        self.scan.setGeometry(r)

    def _apply_styles(self):
        mono = self.mono_font
        r, g, b = HUD_LINE.red(), HUD_LINE.green(), HUD_LINE.blue()

        self.setStyleSheet(f"""
        QMainWindow {{
            background: #000000;
        }}

        QScrollBar:vertical {{
            width: 0px;
            background: transparent;
            margin: 0px;
        }}
        QScrollBar:horizontal {{
            height: 0px;
            background: transparent;
            margin: 0px;
        }}

        #hudPanel {{
            background: rgba(0, 0, 0, 210);
        }}

        QLabel {{
            color: rgba(255,230,235,0.98);
            font-family: "{mono}";
        }}

        #hudTitle {{
            color: rgba(255,240,245,1.0);
            font-weight: 900;
            letter-spacing: 2px;
            font-size: 12px;
            font-family: "{mono}";
        }}

        #hudBadge {{
            color: rgba(255,120,150,1.0);
            font-weight: 900;
            letter-spacing: 2px;
            padding-right: 6px;
            font-size: 11px;
            font-family: "{mono}";
        }}

        #hudX {{
            background: rgba({r},{g},{b},0.14);
            border: 3px solid rgba({r},{g},{b},0.85);
            border-radius: 6px;
            color: rgba(255,235,240,0.98);
            font-weight: 900;
            font-family: "{mono}";
        }}
        #hudX:hover {{
            background: rgba({r},{g},{b},0.22);
            border: 3px solid rgba(255,120,150,0.95);
        }}

        #hudLine {{
            background: rgba(255,120,150,0.55);
            max-height: 3px;
        }}

        #hudText {{
            background: rgba(0,0,0,0.92);
            border: 3px solid rgba(255,40,75,0.55);
            border-radius: 10px;
            color: rgba(255,230,235,0.98);
            font-family: "{mono}";
            font-size: 12px;
            padding: 10px;
            selection-background-color: rgba(255,40,75,0.28);
        }}

        QLineEdit, QComboBox {{
            background: rgba(0,0,0,0.92);
            border: 3px solid rgba(255,40,75,0.95);
            border-radius: 10px;
            color: rgba(255,230,235,0.98);
            padding: 8px 10px;
            font-family: "{mono}";
            font-weight: 900;
        }}

        QPushButton {{
            background: rgba(255,40,75,0.16);
            border: 3px solid rgba(255, 0, 0, 0.90);
            border-radius: 12px;
            color: rgba(255,240,245,0.99);
            padding: 10px 12px;
            font-family: "{mono}";
            font-weight: 900;
            letter-spacing: 2px;
        }}
        QPushButton:hover {{
            background: rgba(255,40,75,0.26);
            border: 3px solid rgba(255,10,10,0.98);
        }}
        QPushButton:pressed {{
            background: rgba(255,0,0,0.35);
        }}

        QTreeView, QListWidget {{
            background: rgba(0,0,0,0.92);
            border: 3px solid rgba(255,0,0,0.80);
            border-radius: 10px;
            color: rgba(255,230,235,0.98);
            font-family: "{mono}";
            padding: 6px;
        }}

        QTabWidget::pane {{
            border: 3px solid rgba(255,0,0,0.55);
            border-radius: 10px;
            background: rgba(0,0,0,0.85);
        }}
        QTabBar::tab {{
            background: rgba(255,0,0,0.10);
            border: 3px solid rgba(255,0,0,0.40);
            padding: 6px 10px;
            margin-right: 6px;
            border-radius: 10px;
            color: rgba(255,230,235,0.98);
            font-family: "{mono}";
            font-weight: 900;
            letter-spacing: 1px;
        }}
        QTabBar::tab:selected {{
            background: rgba(255,40,75,0.22);
            border: 3px solid rgba(255,120,150,0.90);
        }}

        QProgressBar {{
            border: 3px solid rgba(255,40,75,0.75);
            border-radius: 10px;
            background: rgba(0,0,0,0.92);
            text-align: center;
            color: rgba(255,230,235,0.98);
            height: 18px;
            font-family: "{mono}";
            font-weight: 900;
        }}
        QProgressBar::chunk {{
            background: rgba(255,40,75,0.55);
            border-radius: 10px;
        }}
        """)

    # ---------- Panel contents ----------
    def _build_programming_console(self):
        ctrl = QtWidgets.QWidget()
        f = QtWidgets.QGridLayout(ctrl)
        f.setContentsMargins(0, 0, 0, 0)
        f.setSpacing(8)

        self.url_in = QtWidgets.QLineEdit()
        self.url_in.setPlaceholderText("𝓟𝓪𝓼𝓽𝓮 𝓣𝓪𝓻𝓰𝓮𝓽 𝓤𝓡𝓛 (YouTube / Instagram / Pinterest / direct)")

        self.out_folder = QtWidgets.QLineEdit("downloads")
        self.btn_browse = QtWidgets.QPushButton("BROWSE")
        self.btn_browse.clicked.connect(self._browse_folder)
        apply_glow(self.btn_browse, HUD_GLOW, blur=22)

        self.kind_box = QtWidgets.QComboBox()
        self.kind_box.addItems(["𝓐𝓾𝓽𝓸", "yt_playlist", "yt_video", "yt_shorts", "ig_reel", "ig_post", "pinterest", "direct_image", "generic"])

        self.mode_box = QtWidgets.QComboBox()
        self.mode_box.addItems(["𝓥𝓲𝓭𝓮𝓸", "𝓐𝓾𝓭𝓲𝓸-𝓸𝓷𝓵𝔂"])

        self.res_box = QtWidgets.QComboBox()
        self.res_box.addItems(["𝓐𝓾𝓽𝓸", "720", "1080", "1440", "2160"])

        self.btn_start = QtWidgets.QPushButton("START")
        self.btn_stop = QtWidgets.QPushButton("STOP")
        apply_glow(self.btn_start, QtGui.QColor(255, 0, 0, 220), blur=26)
        apply_glow(self.btn_stop, QtGui.QColor(255, 16, 16, 180), blur=22)

        self.btn_start.clicked.connect(self.start_download)
        self.btn_stop.clicked.connect(self.stop_download)

        f.addWidget(QtWidgets.QLabel("𝓣𝓐𝓡𝓖𝓔𝓣 𝓤𝓡𝓛"), 0, 0)
        f.addWidget(self.url_in, 0, 1, 1, 3)

        f.addWidget(QtWidgets.QLabel("𝓞𝓤𝓣𝓟𝓤𝓣"), 1, 0)
        f.addWidget(self.out_folder, 1, 1, 1, 2)
        f.addWidget(self.btn_browse, 1, 3)

        f.addWidget(self.kind_box, 2, 1)
        f.addWidget(self.mode_box, 2, 2)
        f.addWidget(self.res_box, 2, 3)

        info = QtWidgets.QLabel("Scanlines=ON  •  AutoStart=OFF")
        info.setStyleSheet("font-weight:900; letter-spacing:1px;")
        f.addWidget(info, 3, 1, 1, 3)

        f.addWidget(self.btn_start, 4, 1)
        f.addWidget(self.btn_stop, 4, 2)

        self.p_prog.body_lay.addWidget(ctrl)

        self.prog_text = hud_textbox(readonly=True)
        self.p_prog.body_lay.addWidget(self.prog_text, 1)

    def _build_mid_panels(self):
        self.mid1 = hud_textbox(readonly=True)
        self.mid2 = hud_textbox(readonly=True)
        self.p_mid1.body_lay.addWidget(self.mid1, 1)
        self.p_mid2.body_lay.addWidget(self.mid2, 1)

    def _build_server_panel(self):
        self.server_tabs = QtWidgets.QTabWidget()

        self.server_text = hud_textbox(readonly=True)
        tab1 = QtWidgets.QWidget()
        l1 = QtWidgets.QVBoxLayout(tab1)
        l1.setContentsMargins(0, 0, 0, 0)
        l1.addWidget(self.server_text, 1)
        self.server_tabs.addTab(tab1, "𝓢𝓔𝓡𝓥𝓔𝓡")

        tab2 = QtWidgets.QWidget()
        l2 = QtWidgets.QVBoxLayout(tab2)
        l2.setContentsMargins(0, 0, 0, 0)

        self.fs_model = QFileSystemModel(self)
        self.fs_model.setReadOnly(True)

        self.tree = QtWidgets.QTreeView()
        self.tree.setModel(self.fs_model)
        for col in range(1, 4):
            self.tree.hideColumn(col)

        self.tree.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        l2.addWidget(self.tree, 1)
        self.server_tabs.addTab(tab2, "𝓕𝓘𝓛𝓔𝓢")

        self.p_server.body_lay.addWidget(self.server_tabs, 1)

    def _build_network_panel(self):
        self.net_text = hud_textbox(readonly=True)
        self.p_net.body_lay.addWidget(self.net_text, 1)

    def _build_coding_console(self):
        self.code_text = hud_textbox(readonly=True)
        self.p_code.body_lay.addWidget(self.code_text, 1)

        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)

        self.btn_clear = QtWidgets.QPushButton("𝓒𝓛𝓔𝓐𝓡")
        self.btn_clear.clicked.connect(self._clear_logs)
        apply_glow(self.btn_clear, HUD_GLOW, blur=20)

        self.lbl_status = QtWidgets.QLabel("𝓢𝓣𝓐𝓣𝓤𝓢: 𝓐𝓡𝓜𝓔𝓓")
        self.lbl_status.setStyleSheet("font-weight:900; letter-spacing:2px;")

        row.addWidget(self.btn_clear, 0)
        row.addStretch(1)
        row.addWidget(self.lbl_status, 0)

        self.p_code.body_lay.addLayout(row)

    def _build_decoding_console(self):
        self.decode_text = hud_textbox(readonly=True)
        self.p_decode.body_lay.addWidget(self.decode_text, 1)

        self.summary = QtWidgets.QLabel("𝓡𝓮𝓽𝓾𝓻𝓷𝓼: 𝔀𝓪𝓲𝓽𝓲𝓷𝓰...")
        self.summary.setStyleSheet("font-weight:900; letter-spacing:2px;")
        self.p_decode.body_lay.addWidget(self.summary)

        self.dl_bar = QtWidgets.QProgressBar()
        self.dl_bar.setRange(0, 100)
        self.dl_bar.setValue(0)
        self.dl_bar.setFormat("0%")

        self.dl_meta = QtWidgets.QLabel("𝓓𝓛: 0.00 MB/s  •  ETA 00:00  •  0/0")
        self.dl_meta.setStyleSheet("font-weight:900; letter-spacing:2px;")

        self.dl_graph = SpeedGraph(max_points=90)
        apply_glow(self.dl_graph, QtGui.QColor(255, 0, 0, 255), blur=95)

        self.p_decode.body_lay.addWidget(self.dl_bar)
        self.p_decode.body_lay.addWidget(self.dl_meta)
        self.p_decode.body_lay.addWidget(self.dl_graph)

    def _build_status_strip(self):
        w = QtWidgets.QFrame()
        w.setObjectName("statusStrip")
        lay = QtWidgets.QHBoxLayout(w)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(10)

        def chip(text):
            b = QtWidgets.QPushButton(text)
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setFixedHeight(30)
            apply_glow(b, QtGui.QColor(255, 0, 0, 140), blur=18)
            return b

        self.tab_prog = chip("𝓟𝓻𝓸𝓰𝓻𝓪𝓶𝓶𝓲𝓷𝓰 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")
        self.tab_code = chip("𝓒𝓸𝓭𝓲𝓷𝓰 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")
        self.tab_dec = chip("𝓓𝓮𝓬𝓸𝓭𝓲𝓷𝓰 𝓒𝓸𝓷𝓼𝓸𝓵𝓮")
        self.tab_files = chip("𝓕𝓲𝓵𝓮𝓼")

        self.tab_prog.setChecked(True)

        self.tab_prog.clicked.connect(lambda: self._focus_panel(self.p_prog))
        self.tab_code.clicked.connect(lambda: self._focus_panel(self.p_code))
        self.tab_dec.clicked.connect(lambda: self._focus_panel(self.p_decode))
        self.tab_files.clicked.connect(self._open_files_tab)

        lay.addWidget(self.tab_prog)
        lay.addWidget(self.tab_code)
        lay.addWidget(self.tab_dec)
        lay.addWidget(self.tab_files)

        lay.addStretch(1)

        self.power_lbl = QtWidgets.QLabel("𝓟𝓸𝔀𝓮𝓻")
        self.sys_lbl = QtWidgets.QLabel("𝓢𝔂𝓼𝓽𝓮𝓶")
        self.clock_lbl = QtWidgets.QLabel(time.strftime("%H:%M:%S"))

        for lb in [self.power_lbl, self.sys_lbl, self.clock_lbl]:
            lb.setStyleSheet("font-weight:900; letter-spacing:2px;")

        lay.addWidget(self.power_lbl)
        lay.addWidget(self.sys_lbl)
        lay.addWidget(self.clock_lbl)

        return w

    def _init_clock_timer(self):
        self.clock_timer = QtCore.QTimer(self)
        self.clock_timer.timeout.connect(self._refresh_clock)
        self.clock_timer.start(1000)
        self._refresh_clock()

    def _refresh_clock(self):
        self.clock_lbl.setText(time.strftime("%H:%M:%S"))

    def _focus_panel(self, panel: HudPanel):
        panel.setFocus()

    def _open_files_tab(self):
        self.server_tabs.setCurrentIndex(1)
        self._focus_panel(self.p_server)

    def _boot_texts(self):
        self.prog_text.setPlainText(">> Paste URL, choose mode, press START.\n")

        self.mid1.setPlainText(
            "𝓢𝓒𝓐𝓝𝓝𝓘𝓝𝓖 𝓛𝓞𝓒𝓐𝓣𝓘𝓞𝓝𝓢\n"
            "  • 𝓔𝓓𝓖𝓔 𝓝𝓞𝓓𝓔: 𝓞𝓚\n"
            "  • 𝓡𝓞𝓤𝓣𝓔: 𝓢𝓣𝓐𝓑𝓛𝓔\n"
            "  • 𝓟𝓐𝓒𝓚𝓔𝓣𝓢: 128/𝓼\n\n"
            ">> awaiting target"
        )
        self.mid2.setPlainText(
            "𝓢𝓨𝓢𝓣𝓔𝓜 𝓓𝓘𝓐𝓖𝓝𝓞𝓢𝓣𝓘𝓒𝓢\n"
            "  𝓒𝓟𝓤: 𝓡𝓔𝓐𝓓𝓨\n"
            "  𝓡𝓐𝓜: 𝓢𝓣𝓐𝓑𝓛𝓔\n"
            "  𝓓𝓘𝓢𝓚: 𝓞𝓚\n"
            "  𝓝𝓔𝓣: 𝓞𝓝𝓛𝓘𝓝𝓔\n\n"
            f">> scanlines: {'ON' if ENABLE_SCANLINES else 'OFF'}"
        )

        backend = self.backend_type.upper()
        self.server_text.setPlainText(">> 𝓐𝓬𝓬𝓮𝓼𝓼 𝓖𝓻𝓪𝓷𝓽𝓮𝓭\n")
        self.net_text.setPlainText("𝓝𝓔𝓣 𝓣𝓡𝓐𝓒𝓔\n[INIT] sockets armed\n[INFO] waiting for target\n")
        self.code_text.setPlainText(f"console armed.\n[BACKEND] {backend}\n")
        self.decode_text.setPlainText("Returns:\n  decrypted_code = (waiting)\n")
        self.summary.setText("Returns: waiting...")

    def _set_output_root(self, path: str):
        base = normalize_out_dir(path)
        rp = str(base.resolve())
        self.fs_model.setRootPath(rp)
        self.tree.setRootIndex(self.fs_model.index(rp))

    def _append(self, box: QtWidgets.QPlainTextEdit, text: str):
        box.moveCursor(QtGui.QTextCursor.MoveOperation.End)
        box.insertPlainText(text)
        box.moveCursor(QtGui.QTextCursor.MoveOperation.End)

    def _clear_logs(self):
        self.code_text.setPlainText("console armed.\n")
        self.decode_text.setPlainText("Returns:\n  decrypted_code = (waiting)\n")
        self.summary.setText("Returns: waiting...")
        self.dl_bar.setValue(0)
        self.dl_bar.setFormat("0%")
        self.dl_meta.setText("𝓓𝓛: 0.00 MB/s  •  ETA 00:00  •  0/0")
        self.dl_graph.reset()

    def _browse_folder(self):
        p = QtWidgets.QFileDialog.getExistingDirectory(self, "Select Output Folder", str(Path.cwd()))
        if p:
            self.out_folder.setText(p)
            self._set_output_root(p)

    def stop_download(self):
        if self.worker and self.worker.isRunning():
            self._append(self.code_text, "\n[OPS] Pausing…\n")
            self.lbl_status.setText("STATUS: PAUSING")
            self.worker.stop()

    def start_download(self):
        if self.worker and self.worker.isRunning():
            self._append(self.code_text, "[OPS] Already running.\n")
            return

        self.backend_type, self.yt_dlp_mod, self.yt_dlp_exe = get_ydl_backend()
        if self.backend_type == "none":
            self._append(self.code_text, "[ERROR] yt-dlp missing in this runtime.\n")
            self._append(self.code_text, "Fix: run with .venv python OR put yt-dlp.exe next to EXE.\n")
            self.lbl_status.setText("STATUS: FAILED")
            return

        url = ensure_url_scheme(self.url_in.text().strip())
        url = unwrap_instagram_linkshim(url)
        if not url:
            self._append(self.code_text, "[ERROR] Paste a URL first.\n")
            self.lbl_status.setText("STATUS: FAILED")
            return

        out_folder = self.out_folder.text().strip() or "downloads"
        kind_choice = self.kind_box.currentText().strip()

        mode_norm = normalize_kind_choice(self.mode_box.currentText())
        audio_only = ("audio" in mode_norm)

        max_res = None
        if not audio_only:
            rv_norm = normalize_kind_choice(self.res_box.currentText())
            if rv_norm != "auto":
                m = re.search(r"\d{3,4}", rv_norm)
                if m:
                    try:
                        max_res = int(m.group(0))
                    except Exception:
                        max_res = None

        kind_auto = detect_kind(strip_tracking(url))
        use_cookies = bool(AUTO_COOKIES_FOR_INSTAGRAM and kind_auto in ("ig_post", "ig_reel"))

        self._set_output_root(out_folder)

        try:
            mode_label, norm_url, kind, ydl_opts, direct_url, items_total, subfolder = build_job(
                backend_type=self.backend_type,
                yt_dlp_mod=self.yt_dlp_mod,
                url=url,
                out_folder=out_folder,
                kind_choice=kind_choice,
                audio_only=audio_only,
                max_res=max_res,
                use_cookies=use_cookies,
            )
        except Exception as e:
            self._append(self.code_text, f"[ERROR] {e}\n")
            self.lbl_status.setText("STATUS: FAILED")
            return

        csrc = "cookies.txt" if cookie_txt_path().exists() else ("Chrome/Edge" if use_cookies else "OFF")

        self.server_text.setPlainText(
            f"Target:  {norm_url}\n"
            f"Mode:    {mode_label}\n"
            f"Audio:   {audio_only}\n"
            f"MaxRes:  {max_res or 'Auto'}\n"
            f"Cookies: {csrc}\n"
            f"Backend: {self.backend_type}\n"
            f"Scanln:  {'ON' if ENABLE_SCANLINES else 'OFF'}\n"
        )

        self.decode_text.setPlainText(
            "Returns:\n"
            f"  mode_label     = {mode_label}\n"
            f"  target         = {norm_url}\n"
            f"  kind           = {kind}\n"
            f"  ffmpeg         = {'READY' if ffmpeg_ready() else 'MISSING'}\n"
            f"  cookies        = {csrc}\n"
            f"  backend        = {self.backend_type}\n"
            f"  fast_fragments = {FAST_CONCURRENT_FRAGMENTS}\n"
        )
        self.summary.setText(f"Returns: running {mode_label} ...")

        self.dl_bar.setValue(0)
        self.dl_bar.setFormat("0%")
        self.dl_graph.reset()
        self.dl_meta.setText(f"𝓓𝓛: 0.00 MB/s  •  ETA 00:00  •  0/{items_total or 0}")

        self._append(self.code_text, f"\n[OPS] {mode_label}\n[OPS] Target: {norm_url}\n\n")
        self.lbl_status.setText("STATUS: RUNNING")

        self.worker = DownloaderWorker(
            backend_type=self.backend_type,
            ydl_mod=self.yt_dlp_mod,
            ydl_exe=self.yt_dlp_exe,
            mode_label=mode_label,
            url=norm_url,
            out_folder=out_folder,
            kind=kind,
            ydl_opts=ydl_opts,
            direct_url=direct_url,
            items_total=items_total,
            subfolder=subfolder,
        )
        self.worker.log.connect(lambda s: self._append(self.code_text, s))
        self.worker.event.connect(self._on_event)
        self.worker.stats.connect(self._on_stats)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished_ok.connect(self._on_finish)
        self.worker.start()

    def _on_event(self, ev: str):
        self._append(self.net_text, f"[{time.strftime('%H:%M:%S')}] {ev}\n")

    def _on_stats(self, st: dict):
        uptime = fmt_time(float(st.get("uptime", 0)))
        files = int(st.get("files", 0))
        newf = int(st.get("new_files", 0))
        spd = float(st.get("speed", 0.0))
        done = int(st.get("items_done", 0))
        total = int(st.get("items_total", 0))

        self.mid1.setPlainText(
            "𝓢𝓒𝓐𝓝𝓝𝓘𝓝𝓖 𝓛𝓞𝓒𝓐𝓣𝓘𝓞𝓝𝓢\n"
            f"  • 𝓤𝓟𝓣𝓘𝓜𝓔: {uptime}\n"
            f"  • 𝓕𝓘𝓛𝓔𝓢:  {files}\n"
            f"  • 𝓝𝓔𝓦:    {newf}\n"
            f"  • 𝓡𝓐𝓣𝓔:   {spd:0.2f} files/s\n"
            f"  • 𝓓𝓞𝓝𝓔:   {done}/{total if total else '?'}\n\n"
            ">> tracking output..."
        )

    def _on_progress(self, pr: dict):
        pct = float(pr.get("pct", 0.0) or 0.0)
        bps = float(pr.get("speed_bps", 0.0) or 0.0)
        eta = int(pr.get("eta", 0) or 0)
        done = int(pr.get("items_done", 0))
        total = int(pr.get("items_total", 0))

        mbps = bps / 1024 / 1024
        val = int(max(0, min(100, pct)))
        self.dl_bar.setValue(val)
        self.dl_bar.setFormat(f"{val}%")
        self.dl_meta.setText(f"𝓓𝓛: {mbps:0.2f} MB/s  •  ETA {fmt_eta(eta)}  •  {done}/{total if total else '?'}")
        self.dl_graph.push(mbps, pct)

    def _on_finish(self, code: int):
        self._append(self.code_text, f"\n[OPS] EXIT CODE: {code}\n")
        if code == 0:
            self.lbl_status.setText("𝓢𝓣𝓐𝓣𝓤𝓢: 𝓐𝓡𝓜𝓔𝓓")
            self.summary.setText("𝓡𝓮𝓽𝓾𝓻𝓷𝓼: 𝓢𝓾𝓬𝓬𝓮𝓼𝓼 ✓")
            self.dl_bar.setValue(100)
            self.dl_bar.setFormat("100%")
        elif code == 2:
            self.lbl_status.setText("𝓢𝓣𝓐𝓣𝓤𝓢: 𝓟𝓐𝓤𝓢𝓔𝓓")
            self.summary.setText("𝓡𝓮𝓽𝓾𝓻𝓷𝓼: 𝓟𝓪𝓾𝓼𝓮𝓭 ⏸")
        else:
            self.lbl_status.setText("𝓢𝓣𝓐𝓣𝓤𝓢: 𝓕𝓐𝓘𝓛𝓔𝓓")
            self.summary.setText(f"𝓡𝓮𝓽𝓾𝓻𝓷𝓼: 𝓕𝓪𝓲𝓵𝓮𝓭 ({code})")


def main():
    ensure_local_bins_on_path()
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    auto_relaunch_into_local_venv()
    main()
