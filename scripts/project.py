#!/usr/bin/env python3
"""初始化视频项目，按项目清单验证成片或完整发布包。"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import struct
import subprocess
import sys
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any

from runtime import run_python, safe_title

REQUIRED_PROCESS_FILES = ("INPUT.md", "RESEARCH.md", "SCRIPT.md", "STORYBOARD.md", "SOURCES.md")
TARGET_DIMENSIONS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
DELIVERIES = ("package", "video")
AUDIO_MODES = ("narrated", "sound", "silent")


def parse_size(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"([1-9][0-9]{0,4})[xX×]([1-9][0-9]{0,4})", value)
    if not match or max(map(int, match.groups())) > 65535:
        raise argparse.ArgumentTypeError("尺寸应为 宽x高，如 2400x1000，宽高均为 1 至 65535 的整数")
    return int(match[1]), int(match[2])


def read_manifest(project: Path) -> dict[str, Any]:
    path = project / "project.json"
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise SystemExit(f"无法读取 project.json：{exc.strerror}") from exc
    except ValueError as exc:
        raise SystemExit("project.json 必须是有效的 UTF-8 JSON 文件") from exc
    if not isinstance(manifest, dict):
        raise SystemExit("项目清单必须是 JSON 对象")
    # 旧清单始终交完整发布包，并核验字幕声学对齐凭据。
    if manifest.setdefault("delivery", "package") not in DELIVERIES:
        raise SystemExit(f"无效的 delivery，应为 {' 或 '.join(DELIVERIES)}")
    if manifest.setdefault("audio", "narrated") not in AUDIO_MODES:
        raise SystemExit(f"无效的 audio，应为 {' 或 '.join(AUDIO_MODES)}")
    for field in ("width", "height"):
        value = manifest.get(field)
        if type(value) is not int or not 1 <= value <= 65535:
            raise SystemExit(f"项目清单中的 {field} 必须是 1 至 65535 的整数")
    for field, default in (("fps", 30), ("targetDurationSeconds", 0)):
        value = manifest.setdefault(field, default)
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (field == "fps" and not value):
            raise SystemExit(f"项目清单中的 {field} 无效")
    return manifest


def output_paths(project: Path, title: str, delivery: str) -> dict[str, Path]:
    output = project / "产出"
    paths = {"video": output / f"{title}.mp4"}
    if delivery == "package":
        paths.update(
            coverHorizontal=output / "封面-1920×1080.png",
            coverVertical=output / "封面-1080×1920.png",
            publishCopy=output / "发布文案.md",
        )
    return paths


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def dump_json(data: Any, path: Path | None = None) -> None:
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if path is None:
        print(rendered, end="")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_title(title: str) -> str:
    try:
        return safe_title(title)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc


def write_new(path: Path, content: str) -> None:
    if path.exists():
        raise SystemExit(f"拒绝覆盖已有文件：{path}")
    path.write_text(content, encoding="utf-8")


def command_init(args: argparse.Namespace) -> int:
    if args.duration < 0:
        raise SystemExit("目标时长不能为负数，0 表示未指定")
    width, height = args.size or TARGET_DIMENSIONS[args.ratio]
    aspect = Fraction(width, height)
    ratio = f"{aspect.numerator}:{aspect.denominator}"
    duration = f"{args.duration} 秒" if args.duration else "未指定"
    title = validate_title(args.title)
    if title != args.title.strip():
        print(f"标题已转换为跨平台安全文件名：{title}", file=sys.stderr)
    root = args.root.expanduser().resolve()
    project = root / title
    if project.exists():
        raise SystemExit(f"项目已存在：{project}")

    for directory in (
        project,
        project / "assets" / "images",
        project / "assets" / "real-video",
        project / "audio" / "voice",
        project / "audio" / "music",
        project / "captions",
        project / "renders",
        project / "qc",
        project / "产出",
    ):
        directory.mkdir(parents=True, exist_ok=False if directory == project else True)

    manifest = {
        "schemaVersion": 1,
        "title": title,
        "createdAt": now_iso(),
        "platform": args.platform,
        "delivery": args.delivery,
        "audio": args.audio,
        "ratio": ratio,
        "width": width,
        "height": height,
        "fps": args.fps,
        "targetDurationSeconds": args.duration,
        "status": "initialized",
    }
    if args.audio == "narrated":
        manifest["captionReceipt"] = "captions/caption-receipt.json"
    dump_json(manifest, project / "project.json")
    dump_json({"schemaVersion": 1, "assets": []}, project / "asset-manifest.json")
    write_new(
        project / "INPUT.md",
        f"# 输入\n\n- 主题：{title}\n- 平台：{args.platform}\n- 画幅：{ratio}（{width}×{height}）\n"
        f"- 目标时长：{duration}\n- 交付：{args.delivery}\n- 声音：{args.audio}\n"
        "- 目标观众：\n- 希望观众带走什么：\n- 已有素材：\n- 约束：\n",
    )
    write_new(project / "RESEARCH.md", "# 研究\n\n## 已核实事实\n\n## 推断与判断\n\n## 风险与不确定性\n")
    write_new(project / "SCRIPT.md", "# 创作构想或脚本\n")
    write_new(
        project / "STORYBOARD.md",
        "# 分镜\n\n| 段落 | 画面与动作 | 镜头 | 声音或留白 | 素材 |\n|---|---|---|---|---|\n",
    )
    write_new(project / "SOURCES.md", "# 来源\n\n| 事实/素材 | 来源 | 日期 | 适用范围 | 授权/许可证 |\n|---|---|---|---|---|\n")
    print(project)
    return 0


def probe_video(path: Path) -> dict[str, Any]:
    if shutil.which("ffprobe") is None:
        return {"ok": False, "error": "缺少 ffprobe"}
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=format_name,duration:stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return {"ok": False, "error": "ffprobe 无法读取视频，请检查文件格式及完整性"}
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"ffprobe 返回了无效 JSON：{exc}"}
    streams = data.get("streams") or []
    video_streams = [item for item in streams if item.get("codec_type") == "video"]
    audio_streams = [item for item in streams if item.get("codec_type") == "audio"]
    video = video_streams[0] if video_streams else {}
    audio = audio_streams[0] if audio_streams else {}
    return {
        "ok": bool(video_streams),
        "format": (data.get("format") or {}).get("format_name", ""),
        "durationSeconds": float((data.get("format") or {}).get("duration") or 0),
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "frameRate": video.get("r_frame_rate"),
        "videoCodec": video.get("codec_name"),
        "audioCodec": audio.get("codec_name"),
        "audioCodecs": [item.get("codec_name") for item in audio_streams],
        "audioSampleRate": int(audio.get("sample_rate") or 0),
        "audioChannels": int(audio.get("channels") or 0),
        "audioTracks": len(audio_streams),
    }


def numeric_frame_rate(value: Any) -> float:
    try:
        return float(Fraction(str(value)))
    except (ValueError, ZeroDivisionError):
        return 0.0


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        with path.open("rb") as handle:
            header = handle.read(24)
    except OSError:
        return None
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", header[16:24])


def receipt_status(project: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    receipt = project / str(manifest.get("captionReceipt") or "captions/caption-receipt.json")
    if not receipt.is_file():
        return {"ok": False, "path": receipt.name, "error": "缺少字幕声学对齐凭据"}
    script = Path(__file__).resolve().parent / "caption_gate.py"
    result = run_python(
        script,
        ["verify", "--receipt", str(receipt), "--json"],
    )
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": "无法读取字幕校验结果"}
    return {
        "ok": result.returncode == 0 and data.get("ok") is True,
        "receipt": receipt.name,
        "provider": data.get("provider"),
        "error": (data.get("error") or "").replace(str(project), ".") or None,
    }


def media_errors(media: dict[str, Any], manifest: dict[str, Any]) -> list[str]:
    if not media.get("ok"):
        return [media.get("error") or "最终视频缺少有效视频流"]
    errors = []
    if "mp4" not in media["format"].split(","):
        errors.append("最终视频必须为 MP4 容器")
    if (media["width"], media["height"]) != (manifest["width"], manifest["height"]):
        errors.append(
            f"最终视频尺寸应为 {manifest['width']}×{manifest['height']}，实际为 {media['width']}×{media['height']}"
        )
    if media["durationSeconds"] <= 0:
        errors.append("最终视频时长无效")
    elif media["durationSeconds"] < manifest["targetDurationSeconds"] * 0.9:
        errors.append("最终视频明显短于项目目标时长")
    target_fps = manifest["fps"]
    actual_fps = numeric_frame_rate(media["frameRate"])
    if actual_fps <= 0 or abs(actual_fps - target_fps) > 0.05:
        errors.append(f"最终视频帧率应约为 {target_fps:g}fps，实际为 {media['frameRate']}")
    if media["videoCodec"] != "h264":
        errors.append(f"最终视频编码应为 H.264，实际为 {media['videoCodec'] or '未知'}")
    if manifest["audio"] == "silent":
        if media["audioTracks"]:
            errors.append("silent 模式要求视频不含音轨")
    elif not media["audioTracks"]:
        errors.append(f"{manifest['audio']} 模式要求视频包含 AAC 音轨")
    elif any(codec != "aac" for codec in media["audioCodecs"]):
        errors.append("最终音频编码应为 AAC")
    return errors


def command_verify(args: argparse.Namespace) -> int:
    project = args.project.expanduser().resolve()
    errors: list[str] = []
    manifest = read_manifest(project)
    title = validate_title(str(manifest.get("title") or ""))

    missing_process = [name for name in REQUIRED_PROCESS_FILES if not (project / name).is_file()]
    if missing_process:
        errors.append(f"缺少过程文件：{', '.join(missing_process)}")

    output = project / "产出"
    expected = output_paths(project, title, manifest["delivery"])
    for label, path in expected.items():
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"缺少最终文件 {label}：{path.name}")

    media = {"ok": False}
    if expected["video"].is_file():
        media = probe_video(expected["video"])
        errors.extend(media_errors(media, manifest))

    for label, size in (("coverHorizontal", (1920, 1080)), ("coverVertical", (1080, 1920))):
        path = expected.get(label)
        if path and path.is_file() and png_dimensions(path) != size:
            errors.append(f"{label} 必须是 {size[0]}×{size[1]} PNG")
    caption = (
        receipt_status(project, manifest)
        if manifest["audio"] == "narrated"
        else {"ok": True, "skipped": True}
    )
    if not caption.get("ok"):
        errors.append(f"字幕门未通过：{caption.get('error', '未知错误')}")

    unexpected = []
    if output.is_dir():
        expected_paths = set(expected.values())
        unexpected = [path.relative_to(project).as_posix() for path in output.iterdir() if path not in expected_paths]
        if unexpected:
            errors.append("产出目录包含非交付文件")

    report = {
        "ok": not errors,
        "project": project.name,
        "delivery": manifest["delivery"],
        "audio": manifest["audio"],
        "title": title,
        "errors": errors,
        "media": media,
        "captions": caption,
        "unexpectedOutputFiles": unexpected,
        "files": {
            key: {"path": path.relative_to(project).as_posix(), "sha256": sha256(path) if path.is_file() else None}
            for key, path in expected.items()
        },
    }
    if args.json:
        dump_json(report)
    else:
        print("PASS" if report["ok"] else "FAIL")
        for error in errors:
            print(f"- {error}")
    return 0 if report["ok"] else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init_parser = sub.add_parser("init")
    init_parser.add_argument("--root", type=Path, default=Path("videos"))
    init_parser.add_argument("--title", required=True)
    init_parser.add_argument("--platform", default="generic")
    init_parser.add_argument("--delivery", choices=DELIVERIES, default="package", help="完整发布包或仅成片")
    init_parser.add_argument("--audio", choices=AUDIO_MODES, default="narrated", help="旁白及字幕凭据、有声或无音轨")
    dimensions = init_parser.add_mutually_exclusive_group()
    dimensions.add_argument("--ratio", choices=TARGET_DIMENSIONS, default="16:9")
    dimensions.add_argument("--size", type=parse_size, metavar="WIDTHxHEIGHT", help="自定义分辨率，如 2400x1000")
    init_parser.add_argument("--fps", type=int, choices=(24, 25, 30, 50, 60), default=30)
    init_parser.add_argument("--duration", type=int, default=0, help="目标秒数，0 表示未指定")
    init_parser.set_defaults(handler=command_init)

    verify_parser = sub.add_parser("verify")
    verify_parser.add_argument("--project", type=Path, required=True)
    verify_parser.add_argument("--json", action="store_true")
    verify_parser.set_defaults(handler=command_verify)
    return parser


if __name__ == "__main__":
    parsed = build_parser().parse_args()
    raise SystemExit(parsed.handler(parsed))
