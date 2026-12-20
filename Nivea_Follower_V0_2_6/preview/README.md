# 路上聊什么 · V0.2.6 日常对白第一辑

双击 [离线试听页](../dist/Nivea_Daily_01_Audition.html) 可查看 92 个话题、174 条中英对白与 52 个玩家选项。页面内置英语试音，无需网络，打开时保持安静。单击播放键试听，拖动波形调整进度。在互动话题中选择 A 或 B，查看妮薇娅的回答与相应后续。页面选择不会修改游戏。

## 按编号定位

目录中的数字是话题首句编号。输入 `#037` 或 `37` 可定位第 37 句并自动切到相应分支。也可按最低关系、类别、中英文关键词和触发条件查找。每句均显示最低关系、触发方式和条件，详细前置见 [接入表](../qa/integration.tsv)。

“测试指令”仅供独立 QA 覆盖包在临时测试存档使用。点开后选中并复制对应的 `set NivLabLine to 数字`。请另行按正常触发条件验收。正式测试包无需输入这些指令。

## 复建及验证

在 V0.2.6 工程根目录运行。使用 Python 3.11 或更高版本和 NumPy。浏览器验收使用 Node.js、Playwright 与本机 Chrome。

```powershell
python -B preview/build_preview.py --require-gates
node preview/check.cjs
```

- 生成器以 `data/Nivea_Daily_01.tsv` 为双语源表，读取 `data/slots.tsv`、`qa/integration.tsv`、`voice/fuz-check.tsv` 及 `voice/master/*.wav`。在更新接入表后重新运行两条命令。
- 优先使用 `preview/audio` 中按母本 SHA-256 命名的 MP3。缺失时从系统路径或 `FFMPEG` 环境变量指定的可执行文件调用 FFmpeg。无需读取其它版本工程。未带 `--require-gates` 且缺失实际触发表时，仅生成设计预览。
- 验收脚本以离线静音模式逐条核对页面与接入表，检查 26 组互斥选项及 12 条记忆后续，并在 320、390、780 和 1310 像素宽度逐一搜索 174 个编号。浏览器独立解码全部 MP3，将音量包络与对应 WAV 比较。结果写入 [验收记录](../qa/preview.json)，桌面和手机截图位于 `preview/view-1310.png` 和 `preview/view-390.png`。
- 浏览器验证只涵盖本地页面和试听音频。游戏内语音、口型、字幕同步及任务触发仍待实机验收。
