# V0.2.6 日常对白第一辑英语试音

本轮原样复用 V0.2.5 的 174 份英语试音和口型，共 7,540,489 字节。游戏包按 [接入表](../qa/integration.tsv) 将 `assets/<LineID>.fuz` 映射到插件要求的语音路径。请安装完整测试包，不要把本目录直接装入 MO2。常规打包无需合成、重做口型或编译音频工具。

[双语台词](../data/Nivea_Daily_01.tsv) 的 VoiceEN 是英语音轨内容。52 个中文玩家选项和语气提示不读出。[母本记录](sources.tsv) 采用 Microsoft Zira Desktop 美式英语，语速 0，音量 90。仅供本机测试，尚未核实公开分发授权。

## 本轮只读回读

在 V0.2.6 工程根目录执行下列命令。需要 Python 3.11 或以上、NumPy 和能解码 xWMA 的 FFmpeg。若 FFmpeg 已经在系统路径中，直接执行即可。

```powershell
python -B qa/sound.py
```

也可通过 `--ffmpeg` 参数或 `FFMPEG` 环境变量指向本机可执行文件。脚本只写 [音频核验记录](../qa/sound.json)。它按编号核对双语源表、母本、[原制作记录](fuz-check.tsv) 和现有 FUZ，在内存中还原 44.1 kHz 工作波形，拆开 FUZE v1 口型与音轨，通过管道逐条解码，不生成或替换音频文件。

本轮使用 FFmpeg 7.1。174 条口型、母本、工作波形和 FUZ 的 SHA-256 均与制作记录一致。174 条单声道音轨全部解码，解码总长 936.414 秒，各句样本数均符合 dpds 数据包表。与对应工作波形的零延时归一化相关性最低 0.99796213，均方根电平介于 −29.0369 和 −21.6784 dBFS。

[XAudio2 静音结果](xaudio2.tsv) 来自原制作阶段，本轮未重跑。哈希与波形核对无法判定角色发音是否自然，也无法检验游戏内语音触发、字幕时点与面部同步。

## 可选重制

仅在需要更换录音或台词时，于独立工程副本中执行。本流程会重新写入工作文件、母本或成品和制作记录。工具源代码在 [toolkit](toolkit/) 目录，不需要读取旧版工程。本轮只做了 Python 工具导入、PowerShell 语法解析和两份 C++ 源码的 MSVC 语法检查，未执行重制。

1. 使用 Windows 的 x64 Visual Studio Developer PowerShell 7，准备 C++17、MSVC、Windows SDK、Media Foundation 的 WMA 编码器和 XAudio2。已有母本可略过语音合成。重新合成还需要 System.Speech 和 Microsoft Zira Desktop。
2. 准备 FFmpeg、FaceFXWrapper 和 FonixData.cdf。将 `FFMPEG`、`FACEFXWRAPPER`、`FONIX_CDF` 设为各自的完整文件路径。重制脚本会比对原制作使用的 FaceFXWrapper 和 FonixData 哈希。工具包不含外部可执行文件、游戏资源或 Fonix 数据。
3. 在 V0.2.6 工程根目录按需执行下列步骤。

```powershell
./voice/toolkit/Compile.ps1
# 仅当需要重做英语母本时执行
./voice/Synthesize.ps1
python -B voice/build_voice.py
python -B qa/sound.py
```

`encode.cpp` 通过系统编码器生成 WMA2 数据包，`xcheck.cpp` 将生成的 xWMA 在测试进程内静音校验。口型使用 Skyrim、USEnglish。为适配旧工具，当前 25 句的口型输入去除了弯双引号或将省略号展开为三个句点，原始英语合成文本保留不变。

如更换音轨，请重新构建对话脚本、安装包和试听页并复验。对白结束片段使用解码时长判断是否完整听完。
