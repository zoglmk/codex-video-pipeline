#!/usr/bin/env python3
"""把已验收文件复制到项目的中文产出目录。"""

from __future__ import annotations

import argparse
import os
import shutil
import uuid
from pathlib import Path

from project import media_errors, output_paths, probe_video, read_manifest, validate_title


def source(path: Path, label: str) -> Path:
    value = path.expanduser().resolve()
    if not value.is_file() or value.stat().st_size == 0:
        raise SystemExit(f"{label}不存在或为空：{value}")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--cover-horizontal", type=Path)
    parser.add_argument("--cover-vertical", type=Path)
    parser.add_argument("--copy", type=Path, dest="publish_copy")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    title = validate_title(args.title)
    project = args.project.expanduser().resolve()
    manifest = read_manifest(project)
    if manifest.get("title") != title:
        raise SystemExit(f"标题与项目不一致：项目为 {manifest.get('title')}，参数为 {title}")
    expected = output_paths(project, title, manifest["delivery"])
    inputs = {
        "video": (args.video, "--video"),
        "coverHorizontal": (args.cover_horizontal, "--cover-horizontal"),
        "coverVertical": (args.cover_vertical, "--cover-vertical"),
        "publishCopy": (args.publish_copy, "--copy"),
    }
    mapping = []
    for key, (path, option) in inputs.items():
        if key in expected:
            if path is None:
                parser.error(f"完整发布包需要 {option}")
            mapping.append((source(path, option), expected[key]))
        elif path is not None:
            parser.error(f"仅交付视频时不能提供 {option}")
    output = project / "产出"
    for _, dst in mapping:
        if dst.exists() and not args.overwrite:
            raise SystemExit(f"目标已存在：{dst}；如确需替换请明确使用 --overwrite")

    errors = media_errors(probe_video(args.video.expanduser().resolve()), manifest)
    if errors:
        raise SystemExit("\n".join(errors))
    output.mkdir(parents=True, exist_ok=True)
    staged: list[tuple[Path, Path]] = []
    try:
        for src, dst in mapping:
            temporary = dst.with_name(f".{dst.name}.{uuid.uuid4().hex}.tmp")
            shutil.copy2(src, temporary)
            staged.append((temporary, dst))
        for temporary, dst in staged:
            os.replace(temporary, dst)
    finally:
        for temporary, _ in staged:
            if temporary.exists():
                temporary.unlink()
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
