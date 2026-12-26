# 五章个人剧情的英语试音与口型

V0.3.0 使用和 V0.2.9 相同的 Microsoft Zira Desktop 美式英语试音，Rate 为 0，Volume 为 90。所有创作内容以 [quest.json](../data/handoff/quest.json) 为准，只有 voices 表内 125 条 VoiceEN 进入配音流程。122 条基础及分支回应和 3 条回忆替换句各有独立音轨。守风者的 11 句、书信、提示与玩家选项均无配音。合成试音供本地测试，公开分发授权尚未核实。

## 逐句核对

- [sources.tsv](sources.tsv) 记录配音文本、声线及母带哈希。master 目录下 125 条 WAV 为 22,050 Hz 16 位单声道 PCM。
- [fuz-check.tsv](fuz-check.tsv) 记录母带至游戏文件的哈希、时长、包数、采样数、音量、原文与口型输入。FaceFXWrapper 采用 ASCII 命令行，25 条口型输入仅调整弯引号、弯撇号或省略号。合成器与试听页保留原英文。
- assets 目录的 125 个 FUZE v1 文件各内含一份 Skyrim 英语 LIP 和一条 44,100 Hz 单声道 xWMA。插件构建器负责按话题及 INFO 编号映射实际路径。请用完整包测试，直接复制创作编号的文件无法正确匹配游戏记录。
- [xaudio2.tsv](xaudio2.tsv) 记录 125 段音频经过本机 XAudio2 静音播放的完成状态。[mp3.tsv](mp3.tsv) 记录试听用的 64 kbps MP3 与母带对照。音频输入按创作标识匹配，试听页可按编号查询。
- bridge 目录保留上一版的共享无声载体及其校验记录，0.27864 秒，全零采样，口型长度为零。它不计入任何新增试音。
- [q30sound.json](../qa/q30sound.json) 的 name_occurrences 列出核对过的专名和称谓所在句。对照了 Taya、Pinecone、Nivea、Windkeeper、Frostscales、Whiterun、Bannered Mare、Windpeak Inn、Dawnstar 和 Mum 的英文、口型输入及中文字幕。守风者的文字另查中英署名，不使用妮薇娅的声音代读。

## 复核及重做

使用 Windows、PowerShell 7、Python 3.11 或更新版本和 NumPy。禁用 Python 优化选项，以便执行全部断言。另需 Windows Media Foundation、XAudio2、FFmpeg。完整重做时请提供本机 Microsoft Zira Desktop 和可用的 FaceFXWrapper 及 FonixData。外部程序、词典和游戏安装目录均不随源码提供。

在工程根目录设置 FFMPEG、FACEFXWRAPPER、FONIX_CDF 三个环境变量，分别指向对应本机工具的绝对路径。构建时核对口型程序与词典的 SHA-256。只复核现有的 FUZ、WAV、MP3 和上次原生播放记录时，提供 FFmpeg 后运行以下命令。

    python -B qa/q30sound.py

完整重做时，先在带 Windows SDK 的 x64 Visual Studio Developer PowerShell 内编译两个本地工具。如果工具已在 toolkit 内，可跳过第一步。

    pwsh -NoProfile -File voice/toolkit/Compile.ps1
    pwsh -NoProfile -File voice/Synthesize.ps1
    python -B voice/build_voice.py
    python -B voice/mp3.py
    python -B qa/q30sound.py
    python -B preview/build_q30.py
    node preview/check_q30.cjs

已有母带、口型及游戏音轨在相关哈希全部一致时可复用。work 目录都是中间文件。重新生成共享无声载体可单独运行 python -B voice/bridge.py。若改动音频，在完成音频复核后重新构建插件，确保脚本时长、实际文件和测试报告相符。[试听页说明](../preview/README.md)列出浏览器依赖。

## 验证边界

FFmpeg 对 125 条 xWMA 解码合计 820.036 秒，最低无偏移波形相关度 0.99936。各段 XAudio2 均完成，125 份 LIP 结构及哈希通过核对。试听 MP3 最低相关度 0.99931，11 条末尾最多补 44 个零采样，约 2 毫秒。合成器只读取 VoiceEN，情绪提示由真人审听时参照。游戏音量、专名自然发音、字幕时机、角色口部运动与停顿仍需实机验收。
