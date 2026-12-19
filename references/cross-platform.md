# 跨平台使用命令行工具

使用本仓库的辅助脚本时需要 Python 3.10+。在仓库根目录执行命令，路径中有空格时使用引号。使用其他工具创作时按它们各自的要求准备。

| 环境 | 检查示例 |
|---|---|
| macOS 或 Linux | `python3 scripts/setup.py doctor --json` |
| Windows PowerShell | `py -3 scripts/setup.py doctor --json` 或 `python scripts/setup.py doctor --json` |

使用当前环境中实际可用的解释器。脚本间调用使用 `sys.executable` 和独立的参数数组。命令示例中的相对路径均相对运行目录。初始化器会转换 Windows 保留字符、结尾空格或句点以及保留名称，后续以返回的路径为准。

## 按需依赖

- `ffprobe` 用于测量字幕源音频、核实交付文件参数。可用 `ffprobe -version` 验证当前进程是否能找到它。
- `ffmpeg` 可用于转码、完整解码或媒体测试。选择特定渲染器时再检查它自己的运行环境。工具盘点里出现某个名称不代表必须安装。
- 安装系统软件、变更系统路径和使用付费能力前，先确认授权。不要把密钥或真实素材写进仓库。

## 可选配置

`setup.py` 优先使用显式 `--config`，其次是 `CODEX_VIDEO_PIPELINE_CONFIG`。默认遵循系统配置位置，在 Windows 兼容既有配置，在 macOS 和 Linux 支持 `XDG_CONFIG_HOME`。配置只记录偏好。旧版配置可以继续读取，环境报告仅摘要已知选项。

## 开发验证

在干净目录中运行 `python3 -m unittest discover -s tests -v`，按实际系统换解释器。检查空环境、带空格的中文路径、可移动字幕凭据和不同交付组合。缺少外部媒体工具时会跳过相应测试，跳过不算已经验证媒体输出。
