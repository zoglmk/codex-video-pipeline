# 人声字幕与文件校验

本页适用于需要与真实人声同步的字幕。画面文字、无声短片或纯音乐作品无需生成或伪造语音凭据。

## 正式字幕的来源

必须使用成片最终旁白文件进行声学转写或强制对齐。以下来源不能用于发布：

- 按字符数平均分配时间；
- 用预估语速切句；
- 先对齐旧音频，再替换新旁白；
- 只整体平移字幕轨掩盖局部错位；
- `estimated`、`unknown` 或没有提供方记录的时间轴。

## JSON 格式

~~~json
{
  "items": [
    {"text": "你看到的是一份很乱的会议记录", "start": 0.08, "end": 2.76},
    {"text": "AI先把决定和行动项分开", "start": 2.84, "end": 5.41}
  ]
}
~~~

时间单位为秒，按开始时间递增，`end` 必须大于 `start`。

## 按观看场景排版

按语义和呼吸断句，尽量保留完整词组、人名、数字和单位。按实际画幅与观看距离选择字号、行数和显示方式。在最复杂的背景上检查对比度和遮挡。检查出现、停留和消失的时机，让观众读得完，同时能跟上画面变化。

正式交付前抽查句首、句中、句尾和剪辑点。若字幕与实际人声有偏差，回到对应音频修正。

## 凭据

`caption_gate.py record` 会记录音频和字幕文件的 SHA-256。任一文件变化后，`verify` 都会失败。复查变动，必要时重新对齐，再另存凭据。

新凭据只保存相对路径，无法计算时请先将文件放入同一工程。只要整个项目目录一起移动，macOS、Windows 和 Linux 都能继续验证。旧版凭据中的绝对路径仍可读取，但换电脑或移动项目后需要重新执行 `record`。

在项目目录中准备实际音频和已对齐的 JSON。以下示例将 `SKILL_ROOT` 作为仓库目录的占位符，`ASR_NAME` 替换为实际对齐工具名。

~~~bash
python3 SKILL_ROOT/scripts/caption_gate.py record --audio audio/voice/final.wav --captions captions/lines.json --provider ASR_NAME --output captions/caption-receipt.json
python3 SKILL_ROOT/scripts/caption_gate.py verify --receipt captions/caption-receipt.json --json
~~~

记录工具不会自动转写或证明听感正确。核对真正使用的声音和画面，切勿把访问地址、密钥或个人文件路径写进提供方名称。凭据留在工程内，分享前核查其中的文件名和相对路径。
