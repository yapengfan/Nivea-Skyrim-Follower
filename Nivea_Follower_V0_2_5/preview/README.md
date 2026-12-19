# D1 日常对白离线试听

直接打开 `dist/Nivea_Daily_01_Audition.html`。单文件内嵌 174 条英语试听和简体中文字幕，无需服务器或网络。可按话题、最低关系或中英文关键词筛选，手动点播并切换回答。Zira 临时配音仅供本地评估，页面显示全部台本，游戏内开放范围另由插件决定。

## 复建

在 V0.2.5 项目根目录运行。台词只取 `data/Nivea_Daily_01.tsv`，还需已生成的 `voice/master/<LineID>.wav`、`voice/fuz-check.tsv` 和已有的 `dist` 目录。Python 3 环境需有 NumPy，生成脚本复用相邻 V0.2.2 工程的 `voicefix/fuz.py` 及其中指定的 FFmpeg 环境。自动验收另需 Node.js、Playwright 与 Chrome。音频、截图和这些工具均未随本目录提供。

```powershell
python -B preview/build_preview.py
node preview/check.cjs
```

生成器校验每条 VoiceEN 与 WAV 哈希，转成 22.05 kHz 单声道 MP3，再将文本和声音嵌入模板。重新生成会覆盖同名试听页。验收脚本以离线静音方式打开页面，在本目录输出桌面和手机截图。

## 本轮验收

Chrome 已逐一解码全部 174 条录音，均有非静音波形。已核对 92 个话题、26 组分支、52 个玩家回答和 12 条对应后续。搜索“我在呢”会展开对应的 B 分支。播放、暂停、切换话题停止播放及移动端选择均通过。320、390、780 和 1310 像素宽度无页面横向溢出。此次验证不涵盖人工听感、游戏事件、存读档或角色口型。
