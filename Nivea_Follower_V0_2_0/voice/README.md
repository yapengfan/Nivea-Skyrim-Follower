# 妮薇娅 V0.2.0 普通话试音与口型记录

打开 [离线对比页](index.html) 可试听同一句话的两个版本。切换音频时上一段自动暂停。文件可直接在本机播放，无需打开游戏。此目录只供开发与个人试听，不要把整个目录装入 MO2 或复制到 Data。

## 实测结果

| 台词 | 用途 | A · Microsoft Huihui Desktop | B · Microsoft Yaoyao |
| --- | --- | ---: | ---: |
| NV_GREETING_001 | 观察问候的语速与问句结尾 | [6.69 秒](Huihui/NV_GREETING_001.wav) | [6.07 秒](Yaoyao/NV_GREETING_001.wav) |
| NV_FOLLOW_002 | 观察“路上小心”的停顿与关切 | [4.94 秒](Huihui/NV_FOLLOW_002.wav) | [4.55 秒](Yaoyao/NV_FOLLOW_002.wav) |
| NV_COMBAT_001 | 检查警告句的起音与清晰度 | [2.20 秒](Huihui/NV_COMBAT_001.wav) | [1.91 秒](Yaoyao/NV_COMBAT_001.wav) |

此次先取交接书指定的少量试音，覆盖普通问候、关切与战斗。[十条试音清单](auditions.tsv) 保留了另外七条的完整原文，包括温柔、含蓄幽默与较长思考句。待确认声线与面部可行性后再补齐，完整表演验收仍待进行。战斗样本可独立试听，不能据此判断战斗事件已挂接。

Windows 本地 System.Speech 输出的 6 个母本为 22,050 Hz 单声道 16 位 PCM。目标兼容副本在 `ck44100`，采用 64 点 Kaiser 窗 sinc 插值升至 44,100 Hz，未增加原信号的有效带宽。读回 12 个 WAV，采样率、声道、位深和帧数符合预期。每个副本时长与对应母本相同，偶数索引处的采样值逐点一致。所有样本非静音，峰值介于 −8.13 和 −3.23 dBFS，未见数字满幅截断。详见 [逐文件测量及 SHA-256](wave-check.tsv)，首尾检测阈值约 −50 dBFS。两种声线的有效音量可能不同，尚未混音或归一化。

在本机 Chrome 中离线静音逐一启动 6 个播放器，核对时长、播放进度与互斥暂停，检查 390 和 1024 像素宽度均无水平溢出。听感、普通话发音、字幕时点、战斗环境混音和游戏播放均待实测。

## 声音来源和限制

两种临时系统合成声均为本机已安装的 Windows 中文女声，未使用真人克隆、原版游戏音频或在线合成。A 的令牌为 `TTS_MS_ZH-CN_HUIHUI_11.0`，B 为 `MSTTS_V110_zhCN_YaoyaoM`。语言 `zh-CN`，音量 90，问候和等待语速 0，战斗语速 +2，音高默认。[源记录](sources.tsv) 包含逐条输入、令牌和母本哈希。

许可依据限于本机 Windows 软件随附条款。未核实合成结果对外再分发或用于正式模组的许可，未选定正式声线。此轮文件只作本机技术评估，不随公开发行包分发。正式录制前需落实可用于模组发布的授权。没有复制或分发语音引擎、声库、FaceFXWrapper 或 Fonix 数据文件。

## 口型工具与缺口

找到了本地工具 `D:\V6.1\iniRePather-Skyrim\mods\Mantella\Sound\Voice\Processing\FaceFXWrapper.exe` 与 `D:\V6.1\iniRePather-Skyrim\mods\FonixData_File_Mod_Manager_Install\Sound\Voice\Processing\FonixData.cdf`。在游戏、MO2、Steam、常用程序和项目目录中未发现可用的 Creation Kit、独立 LipGenerator、xWMAEncode 或 FUZ 打包程序。未安装组件。

只测试 A 的 `NV_GREETING_001`。按 [FaceFXWrapper 上游用法](https://github.com/Nukem9/FaceFXWrapper) 传入 Skyrim、USEnglish、上述数据文件、44.1 kHz 中文录音和无声调 ASCII 近似转写。英文引擎无法据此证明普通话音素对齐。进程返回 0，产生 16 kHz 单声道 16 位中间 WAV（6.68756 秒）与 8,344 字节的 LIP。输入、完整命令、哈希、LIP 头部和工具结果见 [独立测试记录](probe/1/result.json)。输出仅在 `probe/1` 中，不视为可用中文口型，不要把它套在 B 或其他录音上。

现有整体外观模型是否能驱动口部仍待实机确认。未在 CK 中导入，未核对实际语音文件名，未打包 FUZ。这里的文件名仅用于将试听内容关联到台词 ID。[语音导入工作流](https://wiki.beyondskyrim.org/wiki/Arcane_University:Voice_Line_Implementation) 可用于后续核对。

1. 用获准发布的录音与实际插件响应逐条核对 Voice Type、目录、文件名和字幕。先将一条问候作为独立可撤销的测试资源。
2. 在隔离测试档近看正面与侧脸，记录“你好”“安好”和“吗”三处开闭口、停顿和语音终止时点。用已知可动的头部作对照，以区分语音路径、口型文件和角色面部驱动问题。
3. 如对照头部有动作而妮薇娅无动作，另开模型分支评估头部网格、FaceGen、TRI 形变和遮挡。若能动但音素不符，改用支持普通话的对齐方案或人工校正。本轮保留旧模型，暂缓批量配音。

## 重现

在本目录按顺序运行下列脚本。环境为 PowerShell 7.7、System.Speech、Python 3.12 和 NumPy 2.3.5，仅用于制作。前两步会重建本目录的试音与清单。第三步检查本地工具哈希，另建编号子目录保留旧记录。

```powershell
./Make-Samples.ps1
$python = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $python -B ./prepare.py
& $python -B ./probe.py
```
