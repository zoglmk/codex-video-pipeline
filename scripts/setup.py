#!/usr/bin/env python3
"""按需盘点可用工具或保存偏好。创作前无需初始化，不安装软件，不检查服务密钥。"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# 兼容既有命令行参数。只回显这些已知选项，避免把自定义配置中的路径或凭据带进报告。
TTS = ("agent", "manual", "doubao")
CAPTIONS = ("auto-acoustic", "agent-acoustic", "mlx-whisper", "whisper-cli", "external-json")
FOOTAGE = ("pexels-optional", "manual", "none")


def default_config_path() -> Path:
    override = os.environ.get("CODEX_VIDEO_PIPELINE_CONFIG")
    if override:
        return Path(override).expanduser()
    legacy = Path.home() / ".config" / "codex-video-pipeline" / "config.json"
    if platform.system() == "Windows" and os.environ.get("APPDATA"):
        windows_path = Path(os.environ["APPDATA"]) / "codex-video-pipeline" / "config.json"
        return legacy if legacy.exists() and not windows_path.exists() else windows_path
    xdg = os.environ.get("XDG_CONFIG_HOME")
    return Path(xdg) / "codex-video-pipeline" / "config.json" if xdg else legacy


DEFAULT_CONFIG = default_config_path()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def emit(data: Any, as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if isinstance(data, dict):
        for key, value in data.items():
            print(f"{key}: {value}")
    else:
        print(data)


def module_ready(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def skill_ready(name: str) -> bool:
    home = Path.home()
    for folder in (".codex", ".agents", ".claude"):
        if (home / folder / "skills" / name / "SKILL.md").is_file():
            return True
    cache = home / ".codex" / "plugins" / "cache"
    return any(path.is_file() for path in cache.glob(f"**/skills/{name}/SKILL.md"))


def load_config(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, None
    except (UnicodeError, json.JSONDecodeError):
        return None, "配置应为 UTF-8 编码的 JSON 文件"
    except OSError:
        return None, "无法读取配置，请检查文件类型和访问权限"
    if not isinstance(data, dict):
        return None, "配置顶层必须是 JSON 对象"
    return data, None


def config_summary(config: dict[str, Any] | None) -> dict[str, Any] | None:
    if config is None:
        return None
    allowed = {
        "renderer": ("hyperframes",),
        "research": ("agent-web",),
        "imageProvider": ("imagegen",),
        "ttsProvider": TTS,
        "captionProvider": CAPTIONS,
        "realFootageProvider": FOOTAGE,
        "musicProvider": ("user-or-licensed",),
    }
    summary = {key: config[key] for key, values in allowed.items() if config.get(key) in values}
    if config.get("schemaVersion") == 1:
        summary["schemaVersion"] = 1
    return summary


def doctor(args: argparse.Namespace) -> int:
    config, config_error = load_config(args.config.expanduser())
    python_ok = sys.version_info >= (3, 10)
    actions = []
    if not python_ok:
        actions.append({"id": "python", "message": "运行仓库脚本请选用 Python 3.10 或更高版本"})
    if config_error:
        actions.append({"id": "check-config", "message": config_error})

    ok = not actions
    report = {
        "schemaVersion": 1,
        "checkedAt": now_iso(),
        "python": {"ready": python_ok, "version": platform.python_version()},
        "core": {},
        "optional": {
            **{name: {"ready": bool(shutil.which(name))}
               for name in ("ffmpeg", "ffprobe", "node", "npm", "npx", "git")},
            "hyperframes": {"ready": skill_ready("hyperframes")},
            "agentReach": {"ready": skill_ready("agent-reach")},
            "mlxWhisper": {"ready": module_ready("mlx_whisper")},
            "whisperCli": {"ready": bool(shutil.which("whisper") or shutil.which("whisper-cli"))},
        },
        "config": {
            "required": False,
            "ready": config is not None,
            "error": config_error,
            "summary": config_summary(config),
        },
        "actions": actions,
        "ok": ok,
        "readyForProduction": ok,
        "scope": "ok 和兼容字段 readyForProduction 仅表示脚本环境和可选配置检查通过。具体作品需按所选工具和实际导出验收。",
    }
    emit(report, args.json)
    return 0 if ok else 2


def configure(args: argparse.Namespace) -> int:
    config_path = args.config.expanduser()
    config = {
        "schemaVersion": 1,
        "createdAt": now_iso(),
        "security": {"storeSecretsInProject": False},
    }
    for key, value in (
        ("ttsProvider", args.tts),
        ("captionProvider", args.captions),
        ("realFootageProvider", args.footage),
    ):
        if value is not None:
            config[key] = value

    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with config_path.open("w" if args.force else "x", encoding="utf-8") as handle:
            json.dump(config, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
    except FileExistsError:
        raise SystemExit("配置已存在。如需替换请明确使用 --force") from None
    except OSError:
        raise SystemExit("无法写入配置，请检查目标目录、文件类型及写入权限") from None
    emit({"ok": True, "config": config_summary(config), "secretsWritten": False}, args.json)
    return 0


def guide(args: argparse.Namespace) -> int:
    steps = {
        "title": "按作品需要选择工具",
        "steps": [
            "从创作目标、现有素材和交付要求出发，直接开始构思或续做。",
            "需要使用仓库脚本时选用 Python 3.10 或更高版本。可用 doctor 盘点部分工具，缺项可跳过。",
            "需要记录偏好时才运行 configure。只保存明确选择的选项，密钥留在安全存储中。",
            "按本次需求检查实际交付物。涉及新增付费、安装或对外发布时核对授权。",
        ],
    }
    emit(steps, args.json)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    doctor_parser = sub.add_parser("doctor", help="只读检查环境和配置")
    doctor_parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    doctor_parser.add_argument("--json", action="store_true")
    doctor_parser.set_defaults(handler=doctor)

    configure_parser = sub.add_parser("configure", help="按需保存偏好，不写入密钥")
    configure_parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    configure_parser.add_argument("--recommended", action="store_true", help="兼容旧用法，与普通 configure 相同")
    configure_parser.add_argument("--tts", choices=TTS)
    configure_parser.add_argument("--captions", choices=CAPTIONS)
    configure_parser.add_argument("--footage", choices=FOOTAGE)
    configure_parser.add_argument("--force", action="store_true")
    configure_parser.add_argument("--json", action="store_true")
    configure_parser.set_defaults(handler=configure)

    guide_parser = sub.add_parser("guide", help="查看可选的环境准备说明")
    guide_parser.add_argument("--json", action="store_true")
    guide_parser.set_defaults(handler=guide)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
