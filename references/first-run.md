# 按需准备工具

可以直接从用户的请求开始。使用已有工程时，先确认当前版本、可编辑源文件和产出位置。无需先运行示例，也不用为每项能力接入服务。

## 仓库中的可选工具

在仓库根目录执行，Python 命令按[实际系统](cross-platform.md)替换。

~~~bash
python3 scripts/setup.py guide
python3 scripts/setup.py doctor --json
~~~

`doctor` 盘点部分命令和已知集成，不进行真实渲染、不安装软件。`ok` 和兼容字段 `readyForProduction` 表示脚本环境及可选配置检查通过。`optional` 中缺项不妨碍使用其他方式。有配置但不能解析时，检查报告中的错误，保留原文件。

想保存工具偏好时可运行 `python3 scripts/setup.py configure --recommended`，只建立最小无密钥配置。用 `configure --help` 查看现有可选参数。已有配置不会自动覆盖。配置属于当前使用者，旧配置中的服务或引擎也只作为偏好。

## 按作品选择

- 画面可以来自自制场景、真实素材、手绘或已获准的生成工具。采用某个引擎时才查它需要的运行时、渲染与预览方法。
- 有人声时优先核实使用授权和质量。需要同步字幕时，按[字幕说明](captions.md)对齐最终人声。没有旁白也可以有声音设计。安静或无音轨的作品无需接入 TTS。
- 选择 Pexels 时，仅向当前进程提供 `PEXELS_API_KEY`。用 `scripts/pexels_video.py status` 检查配置状态，`search --help` 与 `download --help` 查看参数。先核实候选素材、作者、许可与使用语境，下载后保留同名 `.source.json`。不把可以下载视作已获得所有用途的许可。
- 本仓库不附带音乐或个人配音授权。新增付费、安装或对外发送前确认范围，不向用户索要可直接粘进聊天的密钥。

## 要做什么就验证什么

可参考[项目与打包](project-contract.md)建立项目，或继续已有工程。想练习带字幕的教程时使用[虚构会议记录](example-run.md)。示例初始化只准备资料，成片需另行制作与回看。
