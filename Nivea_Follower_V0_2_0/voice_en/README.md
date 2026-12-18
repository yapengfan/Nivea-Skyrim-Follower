# 妮薇娅 · 英语试音与口型测试

打开 [本地试听页](index.html) 可边看中文字幕，边对比英文声音。页面只读本地文件。游戏内保留中文选项和字幕，英语表演稿与上下文见 [完整双语台词本](../localization/README.md)。

本机的 System.Speech 只提供一位英语女声 Microsoft Zira Desktop。A 和 B 使用同一位美式英语合成声，B 的语速比 A 慢一档。“自然”和“克制”指试音方向，正式表演和角色声线仍待选定。切换片段时，上一段自动暂停。

## 对比片段

| 场景 | A · Natural | B · Reserved | 口型生成结果 |
| --- | ---: | ---: | --- |
| 问候 NV_GREETING_001 | [6.90 秒](Natural/NV_GREETING_001.wav) | [7.57 秒](Reserved/NV_GREETING_001.wav) | 两份 LIP，8,132 和 8,678 字节 |
| 等待 NV_FOLLOW_002 | [4.92 秒](Natural/NV_FOLLOW_002.wav) | [5.43 秒](Reserved/NV_FOLLOW_002.wav) | 两份 LIP，2,103 和 2,302 字节 |
| 战斗 NV_COMBAT_001 | [2.63 秒](Natural/NV_COMBAT_001.wav) | [2.92 秒](Reserved/NV_COMBAT_001.wav) | 两份 LIP，1,246 和 2,094 字节 |

另有三句仅供本地试听，使用 A 档。[魔法与保护](Natural/NV_TALK_002.wav) 侧重温和与关切，[山路](Natural/NV_TALK_003.wav) 侧重克制的幽默，[陌生人的经历](Natural/NV_TALK_008.wav) 侧重长句停顿与温柔语气。没有生成这三句的口型，也没有把它们放进安装包。[十条试音清单](auditions.tsv) 标明了另外四条待录台词。批量录制前需确认实际面部运动、播放效果和声线授权。

## 实测范围

- 9 个原始 WAV 使用本机离线 System.Speech 生成。语言 en-US，令牌 `TTS_MS_EN-US_ZIRA_11.0`，音量 90，默认音高。A 日常语速 0、战斗 +2，B 日常 −1、战斗 +1。[来源记录](sources.tsv) 包含实际英文输入、中文字幕、语速和原始音频 SHA-256。全部英文发声文本逐字核对 [英文源表](../localization/en.tsv)，中文逐字核对交接书附件。
- [音频检查](wave-check.tsv) 读回 9 个 22,050 Hz 母本和 6 个 44,100 Hz 副本，均为单声道 16 位 PCM。副本使用 64 点 Kaiser 窗 sinc 插值，时长未变，原始采样值逐点保留，升采样没有增加频带信息。所有文件非静音，峰值介于 −6.77 至 −4.38 dBFS，未见样本满幅截断。
- 本机 Chrome 离线静音逐一启动 9 个播放器，已验证时长读取、播放进度及互斥暂停。390 和 1024 像素宽度均无水平溢出。听感和混音仍待人工判断。
- 使用 [FaceFXWrapper](https://github.com/Nukem9/FaceFXWrapper) 的 Skyrim、USEnglish 参数，输入各自的真实英语表演稿与音频。6 次均返回 0，16 kHz 内部重采样的时长误差均小于 1 毫秒，6 个 LIP 有不同的 SHA-256，头部版本 1、标记 13。[运行记录](probe/1/result.json) 包括本机程序与 Fonix 数据路径、工具哈希和每次参数。[文件对照](lip-check.tsv) 同时列出音频与口型的哈希、字节数和台词。

## 游戏与授权边界

供本机测试打包的两组文件位于 `ck44100/Natural` 和 `ck44100/Reserved`。同一句的 WAV 和 LIP 必须来自同一档。这里以台词 ID 编号，游戏路径以 [插件映射](../reports/lines.tsv) 为准。请通过项目测试包安装，勿将本目录直接放入 Data。原始波形和 FaceFX 中间文件不作为运行依赖。

本轮确认到口型文件生成。游戏是否识别响应路径、中文选项和字幕是否随语音正确显示、角色的实际张口和闭口是否匹配，均需在隔离档观察。先在龙临堡观察问候句三处停顿及尾音，再核对等待回应与战斗触发。若能听见声音但面部静止，先用已知可动的头部对照，排查资源路径和驱动问题，再另行评估已有整体模型的 FaceGen 和 TRI 支持。此轮没有改动模型。

临时声源为本机 Windows 随附的系统语音，沿用本机软件许可。未核实合成音频的公开再分发授权，仅用于个人本地技术测试。没有克隆真人、使用原版游戏配音、联网合成或复制语音引擎与第三方工具。公开发布前应另行确认声音授权。

## 重现

在本目录运行。使用本机 PowerShell 7.7、System.Speech、Python 3.12 和 NumPy 2.3.5。脚本会复用哈希和参数匹配的原始 WAV，重新写入对照表、44.1 kHz 副本及口型，并将新一轮中间记录保留在独立编号目录。

```powershell
./Make-Samples.ps1
$python = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $python -B ./prepare.py
& $python -B ./probe.py
& $python -B ./listen.py
```
