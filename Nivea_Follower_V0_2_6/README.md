# 妮薇娅 V0.2.6 R1 · 同行时间调整

**招募即为旅伴，挚友和生死相托的伙伴分别要求累计有效同行 3 小时和 15 小时。** 积分和共同经历条件不变。旧存档会保留已经获得的关系阶段。详见[关系成长](docs/关系.md)。

保留 V0.2.5 的 34 句并新增 140 句，第一辑共 174 句，另有 52 个中文玩家选项。20 组人物见闻、6 组日常互动，每组均有互斥回答。6 组日常另有 12 条回忆。角色继续使用英语测试配音、中文字幕与中文选项。中英源表未改动。

**当前为待实机验收的本地版本。** 174 条均通过正式脚本的离线场景测试，覆盖不同时间、任务和选择的并集。游戏是否选中闲聊、存档升级和实际发声还需实机验证。Nivea01Test 已启用 R1，原版 V0.2.6 和 V0.2.5 均停用并保留供回滚。更早的本体及补丁已从 MO2 移除。核对结果见[安装后检查](qa/deployed.json)。

## 从这里开始

以下 dist 文件链接供本地工程使用。GitHub 公开仓库提供代码、双语源表、说明和验证记录。R1 完整安装包、独立 QA 包、试听页、语音库、带原始构建输入的源代码归档及 SHA256SUMS 存在维护者的 `v0.2.6-r1-test` 发行草稿中。原版保留在 `v0.2.6-test`。公开克隆缺少 inputs、voice/assets、voice/master 和 preview/audio，若需重建，可将同版本完整归档内的这四个目录复制到此处。

| 内容 | 入口 |
|---|---|
| 唯一完整安装包 | [MO2 完整包](dist/NiveaFollower_SE_0.2.6_R1_D1_NFF_EN_ZH_TEST_Full.zip) · [安装、升级和回滚](docs/安装升级回滚.md) |
| 集中验收 | [中文实机清单与控制台指令](docs/实机测试.md) · [174 行测试记录表](docs/实机逐句记录.csv) |
| 测试辅助 | [独立 QA 覆盖包](dist/NiveaFollower_SE_0.2.6_R1_QA_ONLY.zip)仅供一次性存档，正常验收不启用 |
| 试听 | [离线互动页](dist/Nivea_Daily_01_Audition.html) · [独立语音库，不能当模组安装](dist/Nivea_Daily_01_VoiceLibrary_NOT_A_MOD.zip) |
| 逐句查询 | [接入、触发、选项、字幕、INFO 和 FUZ 路径](qa/integration.tsv) · [各编号通过的测试](qa/reachability.tsv) |
| 路线与系统 | [人物 20 组](docs/people.md) · [九城 27 句](docs/cities.md) · [天气与旅行等 25 句](docs/world.md) · [关系与记忆](docs/关系.md) |
| 验证及构建 | [离线报告与限制](docs/验证.md) · [交付校验值](SHA256SUMS) · [源码归档](dist/NiveaFollower_SE_0.2.6_R1_Source.zip) |

## 工程布局

- [原始台本](data/Nivea_Daily_01.tsv)、[原始交接说明](data/先读我.md)、[固定编号](data/slots.tsv)、[成长和冷却参数](data/balance.json)。原始材料反映写作时的方案，实际行为以本版的接入清单、模块和实机测试说明为准。
- [模块](modules/) 按日常、事件、人物、城镇、世界、关系与主循环分开。修改模块后重建。[主控源码](scripts/NivD1Controller.psc)、[玩家别名](scripts/NivD1Player.psc)、[生成的对白片段](scripts/fragments/) 和[保留的招募脚本源文件](scripts/legacy/) 可对照检查。lab.inc 只注入可选的覆盖包。
- [生成器](src/) 使用 V0.2.5 完整包和 V0.2.4 冻结插件，按校验值锁定继承资源。只替换主插件、主控及玩家别名，另加 140 段语音和对应片段。V0.2.5 既有 144 个记录 ID 全保留，SEQ 保持不变。
- [原始母本与语音工具](voice/README.md) 以及[试听页工具](preview/README.md) 单独维护。重建不需要重录。压缩包带本机测试声音和原有模型，供本地测试使用，公开分发前需另行核对授权。

## 复建

需要 PowerShell 7、Python 3.11 或更新版与 NumPy、.NET 8 SDK、Mutagen.Bethesda.Skyrim 0.49.0、[Caprica 0.3.0](https://github.com/Orvid/Caprica/releases/tag/v0.3.0)。维护者本地工程的 local/tools 文件夹已有编译器。源码归档不带第三方可执行程序或游戏文件，可用 -Compiler 指定现有编译器。编译器 SHA-256 记录在 [compiled.json](qa/compiled.json)。

```powershell
./Build.ps1 -Python python -Compiler 'C:\Tools\Caprica.exe'
```

上述命令从工程根目录运行，输出放在 dist。源码归档解压后先执行构建再打开试听页。默认使用随附的临时接口声明，这些声明由已安装 PEX 提取签名产生，不会打进模组。已有 NuGet 缓存可加 -OfflineNuget。用 -MO2 指定本机根目录可重新提取签名。-CheckBaseline 只用于包含完整旧层的安装前快照。V0.2.6 部署后无需此选项。用 `python -B qa/deployed.py --mo2 "<MO2 根目录>" --rehearse` 核验当前三版本配置并在临时副本演练回滚。

- 可选的 -VerifyMedia 还需要 FFmpeg、Node.js、Playwright 与本机 Chrome。用 -FFmpeg 指向非 PATH 的程序。详见 [试听说明](preview/README.md) 和 [音频验证](voice/README.md)。
- 只复测时用 `python -B qa/run.py`。安装包回读用 `python -B src/package_d1.py --verify`。构建后用 `python -B src/delivery.py` 重新打包源码和校验清单。这些构建命令不切换 MO2 配置。单独运行 [switch.py](switch.py) 且传入 --apply 才会切换。
