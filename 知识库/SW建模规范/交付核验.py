"""离线检查解压件与 ZIP 一致性。验播仅解码指定本地 MP4，不运行任何包内程序。"""
import hashlib
import re
from urllib.parse import unquote
import json
import math
import shutil
import subprocess
import zipfile
from fractions import Fraction
from pathlib import Path, PurePosixPath

from 专项明细 import digest


def check_presentation_files(base, enabled, movies):
    """对照本次范围排除旧演示目录和入口，保留静态图解与运动实测。"""
    flagged = []
    registered = {p.resolve() for p in movies}
    def looks_like_demo(name):
        rel = PurePosixPath(unquote(name).replace(chr(92), "/").split("#", 1)[0].split("?", 1)[0])
        lower = rel.name.casefold()
        if any(re.fullmatch(r"(?:[0-9]+[-_])?(?:演示动画|演示验播|爆炸动画|爆炸视图动画)", f)
               for f in rel.parts):
            return True
        if re.search(r"(?:动作时间码|动画接触面布尔复核|视频时间索引|动画分段与逐件位移)", lower):
            return True
        return (rel.suffix.lower() in {".mp4", ".mov", ".avi", ".mkv", ".webm", ".gif", ".html", ".htm"}
                and re.search(r"爆炸|复装|explode[d]?|explosion", lower))
    for file in base.rglob("*"):
        if not file.is_file():
            continue
        name = file.relative_to(base).as_posix()
        if looks_like_demo(name):
            if not enabled or (file.suffix.lower() == ".mp4" and file.resolve() not in registered):
                flagged.append(name)
        elif not enabled and file.suffix.lower() in {".htm", ".html", ".md"}:
            if file.is_symlink() or not file.resolve().is_relative_to(base):
                raise ValueError("交付目录含外部引用 " + name)
            src = file.read_text(encoding="utf-8-sig", errors="replace")
            links = re.findall(r"""(?:href\s*=\s*["']|src\s*=\s*["']|\]\()([^"'<>\r\n)]+)""", src, re.I)
            if any(looks_like_demo(ref) for ref in links):
                flagged.append(name + " 含遗留演示链接")
    if flagged:
        raise ValueError("发现本次未登记的爆炸演示或旧附件 " + "、".join(sorted(flagged)[:6]))


def verify_zip(base, archive):
    archive = Path(archive).resolve()
    if archive.is_relative_to(base):
        raise ValueError("请用独立解压目录作为交付根，ZIP 置于其外")
    paths = {}
    for p in base.rglob("*"):
        if p.is_symlink() or not p.resolve().is_relative_to(base):
            raise ValueError("交付目录含链接或外部目标 " + p.name)
        if p.is_file():
            paths[p.relative_to(base).as_posix()] = p
    if not paths:
        raise ValueError("解压目录为空")
    with zipfile.ZipFile(archive) as z:
        files = {}
        names = set()
        for info in z.infolist():
            raw = info.filename
            if (info.flag_bits & 1 or "\\" in raw or ":" in raw or raw.startswith("/")
                    or ".." in PurePosixPath(raw).parts or (info.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError("ZIP 中出现加密项、非相对路径或外部链接 " + raw)
            if info.is_dir():
                continue
            if raw.casefold() in names:
                raise ValueError("ZIP 中有重名文件 " + raw)
            names.add(raw.casefold())
            files[raw] = info
        # 兼容平铺或仅包一层目录的 ZIP。无须假设压缩包的根名与用户解压目录同名。
        if set(files) != set(paths):
            top = {p.partition("/")[0] for p in files}
            if len(top) == 1 and all("/" in p for p in files):
                files = {p.partition("/")[2]: info for p, info in files.items()}
        if set(files) != set(paths):
            diff = sorted(set(files) ^ set(paths))
            raise ValueError("ZIP 与解压目录的文件清单不一致 " + "、".join(diff[:4]))
        for name, info in files.items():
            p = paths[name]
            if info.file_size != p.stat().st_size:
                raise ValueError("ZIP 与解压文件大小不符 " + name)
            h = hashlib.sha256()
            with z.open(info) as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(block)
            if h.hexdigest() != digest(p):
                raise ValueError("ZIP 与解压文件摘要不符 " + name)
    return f"{archive.name} 共 {len(files)} 份文件，逐文件比对通过。ZIP SHA-256 为 {digest(archive)}。"


def verify_video(movie, probe, decoder):
    source = ["-v", "error", "-protocol_whitelist", "file", "-f", "mov", "-i", str(movie)]
    opts = dict(capture_output=True, encoding="utf8", errors="replace", check=True)
    data = subprocess.run([probe, *source, "-select_streams", "v:0", "-show_entries",
                           "stream=codec_name,width,height,avg_frame_rate,duration,nb_frames",
                           "-of", "json"], timeout=90, **opts)
    streams = json.loads(data.stdout).get("streams", [])
    if not streams:
        raise ValueError("MP4 缺视频轨 " + movie.name)
    stream = streams[0]
    width, height = int(stream["width"]), int(stream["height"])
    duration = float(stream["duration"])
    rate = Fraction(stream["avg_frame_rate"])
    if min(width, height, duration, rate) <= 0 or not math.isfinite(duration):
        raise ValueError("无有效尺寸、时长或帧率 " + movie.name)
    # 对每一帧缩小取摘要，防止只有海报或一帧反复循环的文件被报作完整演示。
    run = subprocess.run([decoder, "-nostdin", "-xerror", *source, "-map", "0:v:0", "-an", "-sn",
                          "-vf", "scale=128:72,format=rgb24", "-fps_mode", "passthrough",
                          "-f", "framehash", "-"], timeout=1800, **opts)
    hashes = [r.rsplit(",", 1)[-1].strip() for r in run.stdout.splitlines() if r and not r.startswith("#")]
    frames = len(hashes)
    expected = stream.get("nb_frames", "N/A")
    if frames < 2 or len(set(hashes)) < 2 or expected != "N/A" and int(expected) != frames:
        raise ValueError(f"视频无有效运动画面或解码不完整 {movie.name}，解码 {frames} 帧，声明 {expected} 帧")
    return (f"{movie.name}　{width}×{height}　{stream['codec_name']}　{float(rate):.3f} 帧/秒　"
            f"{duration:.3f} 秒　{frames} 帧完整解码。")


def review(base, archive, movies, decode):
    notes, errors, todo = [], [], []
    if archive:
        try:
            notes.append(verify_zip(base, archive))
        except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, EOFError) as exc:
            errors.append("压缩包检查失败 " + str(exc))
    if (archive or decode) and movies:
        probe, decoder = shutil.which("ffprobe"), shutil.which("ffmpeg")
        if not probe or not decoder:
            todo.append("缺少 ffprobe 或 ffmpeg。补齐本机解码工具后复查最终包，保留实际播放证据。")
        else:
            for p in sorted(movies):
                try:
                    notes.append(verify_video(p, probe, decoder))
                except (OSError, ValueError, KeyError, ZeroDivisionError, subprocess.SubprocessError) as exc:
                    errors.append("视频解码检查失败 " + p.name + " " + str(exc)[:250])
            notes.append("帧检查只验证可解码性和画面变化，另查动作顺序、缺件、镜头、复位与交互。")
    return notes, errors, todo

