# 交接记录 · V0.1.7 → V0.2.0 TEST

## 版本与设计

基线为当前工作区 `Nivea_Follower_V0_1_7` 的原完整包。交接 ZIP 的 SHA-256 均为 `f0ad95ce67918ad0f3da5238d826bccebf763011a16b0e65013fe3e0583d0e59`。构建使用工程内的交接包副本。

本次采用后续确认的英语配音方向，游戏内保留原中文选项与字幕，英文提示仅用于录音上下文。保留普通话实验记录。保留原有角色名、关系、战斗、服饰、模型和放置。未加入恋爱、婚姻、剧情进度假设或好感度刷取。

参考 [Sofia 的场景感知和评论设置](https://www.nexusmods.com/skyrimspecialedition/mods/2180) 和 [INIGO 的潜行静默](https://www.nexusmods.com/skyrimspecialedition/mods/1461?tab=description)。只读核对本机 Sofia 插件的对话类别。本版将主动交谈、天气闲谈和战斗反馈分别设条件，未引入第三方随从的文本、脚本、语音、资产或运行依赖。独立的是妮薇娅的语音类型、对话任务和状态门槛。随从操作仍使用原版 DialogueFollower 接口，占用正常随从位。

## M0 · 基线保护

[基线报告](../audit/README.md) 记录原件、工具、主文件引用、NIF 结构和缺口。运行前后比对 V0.1.7 与两个回滚目录的 52 个哈希。部署前的安装目录中，13 项均与旧完整包相同。基线关系编辑器名 Niv01Ally，Mutagen 读取的实际枚举为 Friend。没有据此假设随从已经入队。

## M1 · 交互与命令

- 延用 `NiveaFollower.esp` 及原有 FormID。唯一主文件 `Skyrim.esm`。旧 NPC 记录只修改 VTCK，指向女性语音 `Niv02Voice`，不启用默认通用台词。其余继承记录逐项不变。
- 新建启动任务 `Niv02Dlg` 与配套 SEQ。文件内 ID `01000807` 的高字节仅表示插件内部主文件顺序。10 个顶层分支、26 个 DIAL、31 个 INFO。三重限制为基础 NPC、唯一原放置引用和专有声线。共 26 条表内回应与 5 条静音命令。每条角色回复均由 LineID 原文生成。
- 阶段 0 表示未见过，10 表示相识，20 记住曾入队。实时状态结合队友标志、现役派系等级与 WaitingForPlayer。初次问候和入队后问候均可记录阶段。解散不会洗掉相识记录。首次邀请要求阶段 10，现役派系等级负数、普通随从计数为零，并由脚本再次确认原版随从别名为空。
- [五个命令](commands.tsv) 先执行 Begin，再通过 Invisible Continue 跳转至有后置条件的成功回复。脚本在招募后最多等 6 次，每次 0.2 秒。命令 WAV 预留 2.5 秒，若 NFF 延迟超过窗口，可能需要再次开启对话确认。交易在 End 片段请求打开背包，是否成功显示菜单仍需实机观察。详见 [脚本源与限制](../papyrus/README.md)。
- 风力问候采用室外且 GetWindSpeed ≥ 0.5 作为暂定条件，其他情况走中性回复。晴夜样本限 21 时至午夜前，战斗与天气各两条设为 Say Once。只在正常跟随且未处于对话或场景中尝试触发。战后使用 CombatToNormal、双方战斗状态和警戒条件近似判断风险，无法保证侦测到所有附近敌人。
- [未接入 11 条](lines.tsv) 包括重复跟随入口 1 条、深谈 2 条、战斗 4 条、进入特定地点 2 条、未来关系与剧情 2 条。保留企划和译文，不预设未实现的前置状态。

[Mutagen 回读](mutagen.txt) 以严格 UTF-8 检查条件类型、脚本、分支及本地链接。[条件测试](tests.txt) 从二进制读取 CTDA，输入人工构造的角色状态。[PEX 验证](../papyrus/verified-local.json) 对本机 API 签名和 91 组模拟调用进行检查。尚未经过 CK、官方脚本编译器、游戏虚拟机或实际 MO2 冲突胜出结果验证。

## M2 · 音频与映射

[37 行映射](lines.tsv) 包含英文台本、中文原文、实际 Quest、Topic、INFO、Response、Voice Type、测试 WAV、条件和验证状态。未接入项不编造记录，正式文件名留空。游戏文件名采用本机 SSEEdit 的 [Export dialogues.pas](https://github.com/Sharlikran/xEdit/blob/master/Edit%20Scripts/Export%20dialogues.pas) 所用的 InfoFileName 规则，由实际记录生成。另参考 [Beyond Skyrim 的语音接入说明](https://wiki.beyondskyrim.org/wiki/Arcane_University%3AVoice_Line_Implementation)。

[文件名复核](naming-check.txt) 仅比较已安装对照模组的文件名和 ESP 元数据。两组对照全部匹配，另两组存在额外声音或未配对记录，版本来源未判定。妮薇娅的 31 个测试名与回读记录逐项对应。正式 CK 导出及游戏查找仍待验证。

[试音](../voice_en/README.md) 使用本机 Microsoft Zira Desktop，美式英语。两档各三句通过英文 FaceFX 处理，另有三句只试听。[口型数据](../voice_en/lip-check.tsv) 可核对真实英文输入、音源哈希、LIP 和回码。现有模型有语音参数但缺少常见的头部和面部形变结构。静态结果只提示风险。未经实机确认不进入批量制作。

## M3 · 本机测试交付

[安装与回滚](../README.md)　·　[包校验和](../dist/SHA256SUMS.txt)　·　[内容清单](manifest.tsv)　·　[封包检查](sealed.txt)　·　[实机验收单](acceptance.md)

英文完整包包含 56 项，静音完整包 53 项，慢速档 6 项。前两者相同的美术资源全部沿用旧完整包。试音用于私人开发验证，尚未核实公开分发许可。

### MO2 部署检查

在隔离的 MO2 配置中，英语自然档已作为独立模组启用。新版 56 个文件逐个匹配安装包。旧模组停用并完整保留，13 个文件与 0.1.7 Full 一致。插件名、加载顺序及字幕设置均未变。回滚脚本只执行了预览，核对结果与安装前配置一致，唯一新增项为停用的新版。个人配置、备份和安装回执留在本机。未启动游戏、改写真实 Data 或操作存档。

## 维护者复核测试附件

1. 从 [0.1.7 发行版](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/tag/v0.1.7) 下载 Full 到仓库的 `Nivea_Follower_V0_1_7/`。
2. 用具备草稿访问权限的账号从 GitHub Releases 的 `v0.2.0-test` 草稿下载两个 Full ZIP 到 `Nivea_Follower_V0_2_0/dist/`。慢速覆盖包和 SHA256SUMS.txt 已随代码保存。
3. 在 `Nivea_Follower_V0_2_0/` 运行 `./Verify.ps1 -PackagesOnly`。可用 `-Python` 指定 Python 3.12 可执行文件路径。此模式只使用 Python 标准库，核对安装包、双语文本和已归档的验证结果，未重新调用游戏或本机 NFF。

## 本机重建

完整复核依赖本机开发环境。另需将 0.1.6 Full、0.1.7 Patch 放入各自版本目录。Git 不保存 `build/Data/`，首次构建在 `Nivea_Follower_V0_2_0/` 运行 `./Verify.ps1 -Rebuild`，会重建本项目脚本和测试安装包。已有本机构建时运行 `./Verify.ps1`。运行环境为 PowerShell 7、Python 3.12、.NET 8、本机缓存的 Mutagen 0.49.0、原版游戏与 NFF 文件、现有试听材料及本机工具。未配置网络包源。源表保持 UTF-8，制作流程由 [脚本报告](../papyrus/README.md) 和 [声音报告](../voice_en/README.md) 分别记录。
