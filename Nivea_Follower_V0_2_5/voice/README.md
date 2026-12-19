# D1 英语临时配音

[源表](../data/Nivea_Daily_01.tsv) 的 174 个 LineID 已全部生成英语音频、LIP 和 FUZ，合计 7,540,489 字节。音轨只使用 VoiceEN，保留中文显示方案。玩家选项和语气提示不读出。这里的文件以内容编号命名，游戏实际启用范围与路径由插件和打包映射决定。请勿将本目录直接装入 MO2。

- [母本记录](sources.tsv) 采用 Windows 本地 Microsoft Zira Desktop，美式英语，语速 0，音量 90。174 条 PCM 母本共约 15 分 33 秒。仅供本机开发试听，尚未确定正式声线或核实公开分发授权。
- [逐条回读](fuz-check.tsv) 列出母本、44.1 kHz 工作副本、LIP 和 FUZ 的 SHA-256。FaceFXWrapper 使用 USEnglish。为适配旧工具，在 25 句的口型输入中移除弯双引号或将省略号展开为三个句点。原始合成文本保持不变。每个 FUZE v1 文件包含相应 LIP 和 44.1 kHz 单声道 xWMA。
- FFmpeg 对 174 个 FUZ 逐条拆包后独立解码，解码样本数均与 dpds 一致，解码波形和 PCM 的零延时归一化相关性最低 0.997962。[本机 XAudio2 静音测试](xaudio2.tsv) 全部触发播放结束，采样计数匹配，无错误回调。尚未在游戏里逐句核对触发、字幕时点、专名读音与角色面部运动。

在本目录依次运行 `./Synthesize.ps1` 和 `python -B build_voice.py`。仅本机可直接复用已有 V0.2.2 制作环境，需要 PowerShell 7、System.Speech 的 Zira 声线、Python 3、NumPy、旧工程的 voicefix 编码及校验工具、FaceFXWrapper、Fonix 数据和 FFmpeg。已匹配参数、台本和哈希的片段会被复用并重新检查。游戏包仅取实际映射所需的 `assets/<LineID>.fuz`，不带母本、工具与中间文件。
