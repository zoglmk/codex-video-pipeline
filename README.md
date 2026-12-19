# Codex Video Pipeline

给创作型 Agent 使用的视频 Skill。可以从一个意象、一段音乐、一份资料或已有工程开始，做一部原创短片、讲清一个操作，也可以只修一个镜头。

**工具由作品决定。** 不需要先安装指定渲染器、选择发布平台或配置某家服务。可以用代码构建三维场景与声音，采用手绘、实拍、录屏、剪辑，或结合多种技术。实际生成能力取决于当前 Agent、设备、可用工具与授权。

## 开始使用

让支持 Skill 的 Agent 安装本仓库，或把仓库放到它的 Skill 目录中，文件夹名保留 `codex-video-pipeline`。例如可以直接对 Agent 说：

> 请安装 https://github.com/zoglmk/codex-video-pipeline ，然后检查能否使用 $codex-video-pipeline。先不要安装其他软件或调用付费服务。

安装后直接给创作任务。下面是彼此独立的示例。

> 用 $codex-video-pipeline 做一部关于“回声”的短片。声音先出现，最后才看到声音从哪里来。其他由你发挥，只交成片。

> 给展厅做一段方屏无声循环。用折纸表现四季交替。连播几次，确认首尾接得上。

> 把这份虚构会议记录做成有旁白的操作教程。演示如何提取行动项，明确哪些决定还没定。我要视频、横竖封面和发布文案。

> 只改最后五秒的声音，画面和前面的混音都保留。在新文件中交付。

## 它如何工作

[创作指南](SKILL.md)把创意选择留给每部作品。可以先试最难的光影、动作或声音，也可以先剪出全片节奏。看过实际预演再决定怎样调整。教程和实测保留真实证据，创意短片可以靠画面与声音直接叙事。只在用户要求的范围内交付。

| 我需要 | 从这里开始 |
|---|---|
| 新创作、续作、局部修改 | [创作与交付](SKILL.md) |
| 研究和操作演示 | [研究与脚本](references/research-and-script.md) · [虚构练习](references/example-run.md) |
| 配音与字幕同步 | [字幕文件与验证](references/captions.md) |
| 输出检查与发布准备 | [质量检查](references/quality-gates.md) · [封面与文案](references/cover-system.md) |
| 使用可选命令行工具 | [首次使用](references/first-run.md) · [跨平台运行](references/cross-platform.md) · [项目与打包](references/project-contract.md) |

## 可选脚本

以下工具负责配置、项目管理和验收。创作与渲染由 Agent 使用适合本片的工具完成。使用脚本时需要 Python 3.10+，音视频探测另需 `ffprobe`。从仓库根目录运行，Windows 可将 `python3` 换成 `py -3` 或可用的 `python`。

~~~bash
python3 scripts/setup.py doctor --json
python3 scripts/project.py init --root videos --title 纸间 --size 1440x1440 --fps 24 --delivery video --audio silent
~~~

第一条只读盘点环境，缺少可选工具不阻止创作。第二条创建无声方屏项目，不会自动渲染。将自己渲染的 H.264 无音轨 MP4 放在该项目的 `renders/final.mp4` 后，可用：

~~~bash
python3 scripts/package_outputs.py --project videos/纸间 --title 纸间 --video videos/纸间/renders/final.mp4
python3 scripts/project.py verify --project videos/纸间 --json
~~~

`--delivery video` 只交视频，`package` 另含两张封面和文案。声音可选 `silent`（无音轨）、`sound`（有声，无需口播字幕凭据）或 `narrated`（有声并核对字幕凭据）。旧项目未指定这两项时，沿用完整发布包与字幕凭据检查。脚本支持一组常用 MP4 规格，其他格式用对应工具交付与验证。

## 隐私与素材

个人偏好、实际工程、媒体、语音授权和密钥保留在自己的工作区。示例使用虚构资料。配置文件只存工具偏好。分享前检查导出元数据、可见画面、日志和素材回执，不要上传用户目录、服务凭据或未经授权的素材。发布包准备完成后，是否公开发布由用户决定。

## 开发与许可

~~~bash
python3 -m unittest discover -s tests -v
~~~

GitHub Actions 覆盖 Linux、macOS 和 Windows。部分媒体测试只有在安装 FFmpeg 和 ffprobe 时运行。

连续运动的早期设计参考了 [rn-motion-director](https://github.com/Pluviobyte/rnskill/tree/main/skills/rn-motion-director)。仓库采用 [MIT License](LICENSE)。外部素材和服务按各自许可使用。
