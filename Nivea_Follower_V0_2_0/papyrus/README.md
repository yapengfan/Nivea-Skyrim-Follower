# V0.2.0 测试版对话脚本

本目录有 8 个独立的 TopicInfo 脚本。游戏只装 `Scripts/*.pex`。源文件、验证器和记录留在工程中，不覆盖任何现有原版脚本。每个片段均为 `Fragment_0(ObjectReference akSpeakerRef)`，无脚本属性、无常驻轮询、无存档更新事件。

## 入口和行为

| 脚本后缀 | 挂载 | 允许的操作 |
|---|---|---|
| GREETING_001 | Begin | 第一次主动见面时将所属对话任务从 0 设为 10 |
| GREETING_003 | Begin | 若已成为队友且现役派系等级非负，补记任务阶段 20 |
| RECRUIT_001 | 命令 Begin | 阶段 10 时尝试首次招募。确认队友和派系后才写 20 |
| FOLLOW_006 | 命令 Begin | 阶段 20 时再次招募。保留相识记录 |
| FOLLOW_002 | 命令 Begin | 仅在跟随中调用 FollowerWait |
| FOLLOW_003 | 命令 Begin | 仅在等待中调用 FollowerFollow |
| FOLLOW_004 | End | 仅对已入队的妮薇娅执行 OpenInventory(False) |
| FOLLOW_005 | 命令 Begin | 调用 DismissFollower(0, 0)，保留相识记录 |

先从 `NiveaFollower.esp` 解析本地引用 `0x805` 并与实际说话者比对。角色死亡、战斗中或查询失败即退出。不要更名或压缩插件 FormID。

从原版任务 `DialogueFollower`（000750BA）获取系统随从脚本。招募前要求原版随从别名 0 为空、PlayerFollowerCount（000BCC98）为 0、角色未成为队友、CurrentFollowerFaction（0005C84E）等级为负。这个策略在支持多随从的整合包中也会保守地限制招募。原版和 NFF 实际执行招募、等待、恢复与解散。脚本不自行增删派系，不直接改随从数量，不清空或强填任何别名。

### 本机 NFF 兼容处理

本机 Nivea01Test 的 modlist.txt 启用了 Nether's Follower Framework。检查其安装文件时发现，DialogueFollowerScript 的同名函数与原版接收相同形参，但使用不同别名。实际 MO2 虚拟文件优先级和尚未验证的其它随从框架仍可能影响结果。

- 原版等待、恢复、解散使用任务别名 0，必须正好是妮薇娅。
- 发现 `nwsFollowerFramework.esp` 的 0x434F 控制任务时，还要核实其别名 2（followerSpeaker）为妮薇娅。若原版别名 0 有其他人，同样拒绝操作。这个可选查询只使用原版 Game.GetFormFromFile，无需 NFF 或 SKSE 作为新增运行依赖。
- 由 NFF 自身在玩家激活角色时填入说话者并在命令后清理。命令成功后结束当前对话，再次按交互键开启下一轮。若命令因空别名被拒绝，重新主动交谈再试。不会代替 NFF 写入说话者。
- 本机 NFF 招募、等待与恢复可通过 0.2 秒的延迟更新处理。招募片段至多发出 6 次 0.2 秒的 WaitMenuMode 请求。执行耗时受游戏调度影响。若复查时仍未入队，本次不写阶段 20。稍后若入队成功，再次主动交谈会补记。等待、恢复和解散由插件在后续回复前复查状态。
- 未试验 NFF 多人编队、旧存档、脚本冲突、对话片段与界面刷新时序。测试中若有异常，应回到测试前独立存档。请勿在已存档的正式流程中拆除脚本验证卸载。

## 构建与验证

本机未找到可用的 Creation Kit、PapyrusCompiler、Caprica 或 PapyrusAssembler。本次以 Python 3.12 标准库构建。以下命令在此目录执行，无需安装模块。

```powershell
$python = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $python -B build.py
& $python -B verify.py
& $python -B verify.py --local "D:\V6.1\iniRePather-Skyrim"
```

1. `build.py` 的 fragment 函数是行为源，生成可审阅的 PSC，再按本项目的有限语法汇编为 Skyrim 3.2 大端 PEX。每次重建都会重写此目录的 Source 和 Scripts 中同名文件，直接改生成的 PSC 不会保留。未使用官方编译器，未对任意 Papyrus 语法提供支持。
2. `inspect_pex.py` 逐项解析已生成的文件，独立读取对象、状态、局部变量、调用、分支和方法签名。它也能在内存中读取本机 Skyrim - Misc.bsa 中的未压缩原版脚本，未将其或 NFF 的脚本复制到测试包。
3. `verify.py` 检查源文件和 PEX 重建一致性、片段入口、分支目标与禁止直接改派系或别名的调用，并在 Python 模拟环境里逐条解释 Fragment_0 指令。通过 91 个案例，包括非目标角色、死亡、战斗、占用中的随从槽、派系和队友不一致、错阶段、延迟招募、重复等待、恢复、交易和解散。结果在 `verified-offline.json`。
4. `--local` 额外比对本机原版 TIF__0005C83B 的入口、GetState 和 GotoState，检查 20 种调用的参数、返回值、实例或静态属性，并复核 NFF 的四个命令和说话者查找。哈希和调用清单见 `verified-local.json`。

**验证边界**　实际运行过本地汇编、反读和模拟。模拟使用代替游戏的对象与调用返回值，无法证明 Skyrim 虚拟机接受自制 PEX、任务别名正常填充、原版或 NFF 真正执行命令或字幕按预期衔接。仍须在隔离测试档中实际走完对话、招募、等待、恢复、交易、解散和再招募，并检查存读档与跨区行为。

技术对照使用了 [Open Papyrus 文件格式说明](https://open-papyrus.github.io/docs/Pex_File_Format/) 和 [PapyrusPexParser 的 Skyrim 格式说明](https://github.com/MANOLOV02/FO4_Base_Library/blob/main/PapyrusPexParser.vb)。具体游戏调用和别名以本机原版与 NFF 的文件读回结果为依据。
