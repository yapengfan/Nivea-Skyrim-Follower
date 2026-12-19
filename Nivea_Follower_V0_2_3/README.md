# 妮薇娅 V0.2.3 · NFF 整合测试版

一个 MO2 模组包含 V5.4 外观、HairFit 刘海、NFF 招募与队伍指令、英语临时配音、中文选项及字幕。需要自行安装 Nether’s Follower Framework，本版核对的是 **2.8.6.0b**。使用其他版本前应重新验证控制器。没有打包 NFF 或游戏本体。

本次整合按原配置的覆盖顺序取每个文件的最终版本。66 个文件与切换前逐字节一致。插件名、记录 ID、任务阶段和脚本字节保持原样，因此 ESP 的内部说明与日志前缀仍沿用 0.2.2。版本号 0.2.3 标记整合后的发行包。此版本没有额外改写招募逻辑或重录语音。

| 原模组，从高优先级到低优先级 | 进入整合包的文件 |
| --- | --- |
| `NiveaFollower_SE_0.2.1a_HairFit` | 1 个最终 NIF |
| `NiveaFollower_SE_0.2.1_V54_Model` | 11 张 DDS |
| `NiveaFollower_SE_0.2.2_NFF_EN_ZH_TEST` | ESP、SEQ、8 个 PEX、39 个 FUZ、5 张 DDS |

模型直接引用 16 张贴图中的 15 张。沿用的 braid.dds 也保留在包内。39 条回应使用 33 段不同的英语合成语音，含实验口型。Microsoft Zira 临时测试音的公开分发许可尚未确认。完整包及回滚包仅存放在维护者的 GitHub 草稿中。公开源码不含这批语音。

## 安装与回滚

1. 保留测试前存档。退出游戏及相关编辑工具，选择 MO2 的 `Nivea01Test`。已有本次整合版时无需重复安装。
2. 安装 `NiveaFollower_SE_0.2.3_NFF_EN_ZH_TEST_Full.zip` 为独立模组，命名为 `NiveaFollower_SE_0.2.3_NFF_EN_ZH_TEST`。只启用这个妮薇娅版本。上表三层、0.2.0 及更早的目录保留并停用。
3. 保留 NFF，确认右栏 `nwsFollowerFramework.esp` 在 `NiveaFollower.esp` 之前，后者只有一项。无需手动导入妮薇娅。
4. **回滚**时退出游戏，停用 0.2.3，重新勾选上表三个原模组，保证 HairFit 覆盖 V54，V54 覆盖 0.2.2。0.2.0 和更早版仍停用。确认插件后读取测试前的存档。模组回滚不会撤销存档中的任务或随从状态。
5. 若旧目录遗失，先解压 `NiveaFollower_SE_pre-0.2.3_RollbackLayers.zip`，分别安装其中的三个原 ZIP，并按上表命名和排序。不要直接把外层备份作为模组启用。

## 实机验收

- 等 NFF 初始化完毕，在龙霄宫非战斗状态与妮薇娅交谈。第一次和已问过身份后，检查首层 **【招募】我们结伴同行吧。** 和询问打算后的邀请。核对中文选项、字幕、英语播放和口型。
- 招募后在 NFF 名单中确认妮薇娅占用新位置，已有同伴不变。队伍满员或招募失败时，检查是否出现错误的成功回应。
- 测试等待、继续走、交易、解散、**【再招募】愿意再次同行吗？** 和重新读档。检查刘海在转头与表情动作下的贴合。

## 离线结果与复查

[切换前](qa/before.json) 与 [切换后](qa/after.json) 的清单摘要一致，实际来源从三层变为一个模组。检查覆盖指定 MO2 配置、松散文件优先级、4 个 NFF 文件及模型几何。[Mutagen 回读](qa/mutagen.txt) 识别到 11 个顶层分支、28 个话题、39 条回应和 9 个脚本绑定。已核对 21 个脚本调用并通过 307 个模拟用例。游戏内菜单、NFF 实际入队、声音播放、口型和存档兼容性待实测。

- [对话、双语映射和脚本复查](dialogue/) · [模型与刘海复查](art/)
- [整包及回滚包 SHA-256](SHA256SUMS) · [66 个文件的 SHA-256](files.sha256)

从本目录运行，使用 Python 3.12。第一行可在只有公开源码时运行。其余命令需自备完整包或从回滚包解出的三个原 ZIP。Mutagen 读取需要 .NET 8。

```powershell
python -B dialogue/verify.py --source-only
python -B package.py --verify dist/NiveaFollower_SE_0.2.3_NFF_EN_ZH_TEST_Full.zip --extract
python -B dialogue/verify.py --data build/Data
dotnet run --project qa/check
python -B package.py --layers inputs --rollback-bundle
```

重建时 `inputs` 中放三个原始 ZIP。不同压缩库可能影响外层 ZIP 校验值，以逐文件清单复核内容。构建工具会拒绝覆盖不同的同名 ZIP。

### 已有三层的本机配置

仅适用于 Windows 下保留了原三个目录、0.2.0 和 0.1 测试目录的 `Nivea01Test`。关掉游戏、MO2、LOOT 和编辑器。将 `$mo2` 设为包含 mods 和 profiles 的根目录。在以下预演命令后附加 `--apply` 才会执行对应切换。切换前后列表与回执保存在本地 deployment 目录。回滚只调整妮薇娅相关行，保留其他模组的现有设置。

```powershell
python -B switch_profile.py --mo2 $mo2
python -B switch_profile.py --mo2 $mo2 --rollback
```

在相应状态下用 `qa/verify_install.py --mo2 $mo2 --package $zip --phase before` 或 `--phase after` 核对覆盖关系。将 `$zip` 设为完整包路径。加 `--nif --nif-lib <PyNifly目录>` 可复核模型、贴图及额前截面。
