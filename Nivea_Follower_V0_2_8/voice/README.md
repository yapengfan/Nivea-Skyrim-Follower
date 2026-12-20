# 恋爱篇 · 英语测试配音与口型

[双语台本](../data/handoff/Lines.tsv)的 100 句妮薇娅回应全部使用 Windows 本机 Microsoft Zira Desktop 美式英语合成，速率 0、合成音量 90，与第二辑一致。只读 VoiceEN。选项、语气提示和中文对白不进入音轨。音色用于本地测试，尚未核实对外分发许可。

## 资源与实测结果

- [母本](sources.tsv)为 22,050 Hz、单声道、PCM16，总时长 585.876 秒。100 句中有 27 句含弯双引号或省略号。为兼容旧版 FaceFXWrapper，仅在口型输入中删除弯双引号、把省略号写成三个英文句点。合成文本与双语台本保持一致。
- [逐句制作记录](fuz-check.tsv)按台本顺序排列。编号 97 至 100 对应婚礼誓词、商量居所、确认搬家与稍后再定。这四句的游戏播放还需要原版流程正确选择对应语音。
- 每个 `assets/<LineID>.fuz` 含一份 LIP 和一条 44,100 Hz 单声道 xWMA。实际游戏文件名由插件话题及 INFO 编号决定。100 个 FUZ 共 4,664,040 字节，内含 634,006 字节口型数据。FFmpeg 7.1 全部解码，总长 588.440 秒，单句 1.672 至 8.777 秒。逐句解码样本数与包表一致，解码波形与各自工作波形的最低零时差相关性为 0.99944532。
- [静音 XAudio2 播放](xaudio2.tsv)的 100 句均收到结束回调，无错误或残留队列。[试听 MP3](mp3.tsv)使用同一批母本，22,050 Hz 单声道，64 kbps，最低波形相关性为 0.99926169。7 段尾部有编码器添加的全零样本，最长 39 个，不到 2 毫秒。
- [独立复核报告](../qa/r01sound.json)列出逐句源表序号、哈希、时长样本和波形检查。只验证文件与解码过程。游戏选播、表情与口型同步、英语重音和字幕断行仍需实机观察。试听方法见[互动试听说明](../preview/README.md)。

## 在工程副本内复核与重制

在 V0.2.8 根目录运行。验证已制资源需要 Python 3.11 或更高版本、NumPy 及可解码 xWMA 的 FFmpeg。将 `FFMPEG` 设为完整可执行路径，也可以传入 `--ffmpeg` 参数。

```powershell
python -B qa/r01sound.py
```

重制需要 Windows、PowerShell 7、System.Speech、Microsoft Zira Desktop、Windows SDK、Media Foundation WMA 编码器、XAudio2、MSVC C++17、FaceFXWrapper、FonixData.cdf 和支持 libmp3lame 的 FFmpeg。将 `FACEFXWRAPPER`、`FONIX_CDF`、`FFMPEG` 设为本机完整文件路径。口型工具与数据文件由脚本校验 SHA-256，工程不附带这两个外部文件。

在 x64 Visual Studio Developer PowerShell 7 中按顺序运行。首行编译项目自带 C++ 编码及静音测试程序。已有匹配母本和口型时会复用缓存。

```powershell
./voice/toolkit/Compile.ps1
./voice/Synthesize.ps1
python -B voice/build_voice.py
python -B voice/mp3.py
python -B qa/r01sound.py
python -B preview/build_r01.py
```

音轨有更新时，需同步重建游戏对白片段、安装包和互动试听页，重新核对载入路径、音频时长与播放结果。
