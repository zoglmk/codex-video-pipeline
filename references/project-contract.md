# 可选的 MP4 项目与打包工具

适合需要可重复检查的本地交付。创作方法和使用的渲染器不限。脚本校验 H.264 MP4，存在音轨时使用 AAC。其他编码、封面规格、已有工程或单项交付可以用合适的工具直接验收。

## 选择交付范围

先在仓库根目录执行一个示例。Windows 按[跨平台运行](cross-platform.md)替换 Python 命令。

~~~bash
python3 scripts/project.py init --root videos --title 纸间 --delivery video --audio silent --size 1440x1440 --fps 24
~~~

| 选项 | 用法 |
|---|---|
| `--delivery video` | 只交同名 MP4 |
| `--delivery package` | 交 MP4、`封面-1920×1080.png`、`封面-1080×1920.png` 和 `发布文案.md` |
| `--audio silent` | 成片无音轨。静音的音频流仍算有音轨 |
| `--audio sound` | 须有 AAC 音轨，适合配乐、现场声等无需语音字幕凭据的作品 |
| `--audio narrated` | 须有 AAC 音轨，并检查[声学字幕凭据](captions.md) |
| `--size 宽x高` | 自定义尺寸，与 `--ratio` 二选一。比例预设为 `16:9`、`9:16` 或 `1:1` |
| `--platform`、`--fps`、`--duration` | 目标渠道、帧率与目标秒数。时长为 0 表示未指定，已指定时会排查明显短于目标的导出 |

交付和声音独立选择。为兼容原调用，未指定时使用 `package`、`narrated`、1920×1080、30 fps。旧清单没有这两个模式字段时仍按完整发布包与字幕凭据校验。不要降低已有项目的验收要求来绕过真实错误。

## 制作与打包

初始化器创建 `project.json`、素材目录和过程文档。使用命令返回的项目路径，保留脚本处理过的安全标题。制作完成后将已检查的源文件放在 `renders/` 等过程目录，`产出/` 留给最终文件。不要用空文件模拟交付。

仅成片的项目可执行：

~~~bash
python3 scripts/package_outputs.py --project videos/纸间 --title 纸间 --video videos/纸间/renders/final.mp4
python3 scripts/project.py verify --project videos/纸间 --json
~~~

完整包在打包命令中另传 `--cover-horizontal`、`--cover-vertical` 与 `--copy` 三个源文件路径。两种模式打包和验收时都需要 `ffprobe`。旧文件默认受保护，覆盖须获授权并保留可回退版本。打包后再运行 `verify`，检查结果和退出码，最后按[实际观看体验](quality-gates.md)复核。

## 交付隔离

只交付约定文件。`project.json`、`INPUT.md`、`RESEARCH.md`、`SCRIPT.md`、`STORYBOARD.md`、`SOURCES.md`、素材清单、凭据、原始媒体和检查报告属于工作文件。按项目需要保留来源和重建依据。移动工程时一起移动字幕凭据及其引用的文件。分享前审查输出，勿直接提交工作目录。
