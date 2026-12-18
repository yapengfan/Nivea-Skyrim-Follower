# V0.2.0 · M0 基线与工具核验

2026-12-18 在本机只读检查 V0.1.7。检查覆盖归档、MO2 模组目录、ESP 结构与引用、模型和贴图。没有启动游戏、Creation Kit 或 xEdit。当前存档的关系、实际随从行为、冲突胜出记录与面部运动仍须游戏验证。

## 可回滚性

| 检查 | 结果 |
| --- | --- |
| 稳定目录与回滚目录 | [保护清单](baseline.sha256) 包含 V0.1.7 的 48 个文件和 Rollback_0.1.5、Rollback_0.1.6 的 4 个文件。再次计算 SHA-256 相同。 |
| 归档 | Full 有 13 个成员，Patch 有 3 个。所有成员读到结尾并通过 CRC 校验。[归档清单](archives.json) 保存各成员的 SHA-256、大小及纹理头字段。 |
| 正向覆盖 | 在内存中以 Patch 覆盖 V0.1.6 Full 的路径与哈希，所得清单逐项等于 V0.1.7 Full。变更仅有 Nivea.nif、silk.dds 与 silk_n.dds。 |
| 反向覆盖 | 在内存中将 Rollback_0.1.6 的 3 项覆盖到 V0.1.7 清单，所得内容等于 V0.1.6 Full。没有实际覆盖游戏文件，没有验证存档兼容性。 |
| MO2 现有安装 | NiveaFollower_SE_0.1_TEST 的 13 个游戏文件逐项等于 V0.1.7 Full。检查的是磁盘模组目录，未模拟 MO2 虚拟文件系统。 |

| 对象 | SHA-256 |
| --- | --- |
| Full | `732cb3676671732176c16347fd17519b6865db1ae472841b7918a40f9dd057f4` |
| Patch | `06f4ee33b1d26925458d837350ad651ab06d6b817e79b27efaf63d0d85811872` |
| NiveaFollower.esp | `0ad0380f261af5a497fac6754029697c37956530a357d16313a95027d60c12f0` |
| meshes/Nivea01/Nivea.nif | `9179077e1ffb668d7de598b2e45b210483b58ef4e8f483986c2d61593a67b57d` |

## ESP 与随从状态

使用 Mutagen.Bethesda.Skyrim 0.49.0.0 读取与 Full 字节一致的已安装 ESP，另以二进制记录边界遍历 Full 中的 ESP 和本机 Skyrim.esm。唯一主文件为 Skyrim.esm。头部记录与分组计数 17，下一本地 ID 为 000806。Mutagen 枚举的 4 个自有与 40 个主文件非空链接均找到对应记录，另核对了覆盖的 CELL。详见 [Mutagen 结果](mutagen.json) 与 [实际记录及主文件解析](records.json)。以下 01 是插件文件内部的索引，不能直接作为实际加载序号。

| 记录 | 实际内容 |
| --- | --- |
| RACE 01000800 · Niv01Race | 含 AllowPcDialog 和 UsesHeadTrackAnims，女性默认语音 00013ADD。仍带 RaceNord 与 PowerNordBattleCry 效果。 |
| ARMO 01000801 · Niv01Skin | NonPlayable，Body 槽，指向 Niv01Appearance。 |
| ARMA 01000802 · Niv01Appearance | 女性全身模型为 Nivea01/Nivea.nif，沿用 Niv01Race。 |
| NPC_ 01000803 · Niv01Nivea | 显示名 Nivea。Female、Essential、Unique、AutoCalcStats，等级倍率 1，范围 6–50。VTCK 为 00013ADD FemaleEvenToned。没有 NPC 脚本。 |
| FACT 引用 | 0005C84D PotentialFollowerFaction 等级 0，0005C84E CurrentFollowerFaction 等级 −1。 |
| AI 与战斗 | 仅有 0001B217 DefaultSandboxEditorLocation512。Aggressive、Foolhardy、HelpsFriendsAndAllies，精力 50、AnyCrime、Neutral。职业 CombatMageDestruction，风格 csHumanMagic，法术 Frostbite、IceSpike、FastHealing、HealingHands。 |
| RELA 01000804 · Niv01Ally | 父项 00000007 Player，子项 01000803。Mutagen 将原始枚举 3 解析为 Friend。编辑器名称不能代表实际关系，当前存档关系值未测。 |
| CELL 000165A3 · WhiterunDragonsreach | 已有原版单元格覆盖。原始 FULL 按 UTF-8 为“龙霄宫”，与设计稿所写“龙临堡”对应同一记录。需留意与其他室内、光照和翻译模组的覆盖顺序。 |
| ACHR 01000805 · Niv01NiveaRef | Persistent，基对象 01000803，坐标 (−153, 52, −316)，旋转 (0, 0, 2.8)。 |

基线没有独立 VTYP、QUST、DLBR、DIAL、INFO 或自带脚本。现有关系、派系和活动包能解释初始配置，无法单凭这些字段确认招募、等待、物品交换与解散有效。默认已存在 Essential 标志，后续不在本阶段改变战斗配置。

## 模型与口型缺口

PyNifly 从哈希匹配的已安装 NIF 中读到 SKYRIMSE、78 个形状、168,699 个顶点、245,040 个三角面。面索引均在范围内。所有形状的漫反射和法线槽有值，直接引用的 10 个不同文件均在包内。11 个 DDS 的 DX10 头、BC7_UNORM、尺寸、完整 mip 链及文件长度通过校验。braid.dds 在包内，未出现在直接材质引用中，例如 Niv40_braid 使用 finery.dds 与 finery_n.dds。保留全部 11 个文件。

[形状和权重数据](shapes.json) 显示 Niv37_face 的权重只涉及脊柱、头、颈，Niv38_face 与 Niv39_face 仅绑定头部。未见独立唇颌骨。RACE 有 43 条 PHWT 和 FaceFxPhonemes，但男女 HeadData 均空，MorphRace 为空。NPC 没有 HeadParts、FaceParts、FaceMorph、头部贴图或着色层。Full 未附带独立 FaceGen、TRI、LIP 或 FUZ。

**AC07 尚未通过。** 静态结构提示发声时嘴部可能保持静止。应先用同一短句对照已知可动的头部，观察正脸与侧脸的开合、停顿和结束帧。若仅整体头部转动，不能计为口型通过。若对照有效而妮薇娅无动作，另开分支评估独立头部、TRI 口型形变及原面部遮挡。若两者均无动作，先排查 Voice Type、文件名、资源路径与播放。详见 [语音试验记录](../voice/README.md)。本轮未调整稳定模型。

## 本机环境

MO2 读取自 `%LOCALAPPDATA%\ModOrganizer\Skyrim Special Edition\ModOrganizer.ini`。所选配置为 Nivea01Test，根目录 `D:\V6.1\iniRePather-Skyrim`。下表以此为相对起点。

| 用途 | 实际路径与验证范围 |
| --- | --- |
| MO2 2.4.4 | `ModOrganizer.exe`，读取配置、modlist.txt 和 plugins.txt |
| Skyrim SE 1.5.97.0 | `StockGame\SkyrimSE.exe`，读取版本与 `StockGame\Data\Skyrim.esm` |
| xEdit 4.1.5.0 | `StockGame\SSEEdit 4.1.5f\SSEEdit.exe` 和 `Optional\SSEEdit64.exe`，仅核对文件版本 |
| 现有实例 | `mods\NiveaFollower_SE_0.1_TEST` |
| 口型程序 | `mods\Mantella\Sound\Voice\Processing\FaceFXWrapper.exe` |
| 口型数据 | `mods\FonixData_File_Mod_Manager_Install\Sound\Voice\Processing\FonixData.cdf` |

**兼容性风险**　当前配置同时启用了 NiveaFollower.esp 和 nwsFollowerFramework.esp。Nether’s Follower Framework 模组目录里有独立的 Scripts/DialogueFollowerScript.pex。不能直接把原版脚本行为当作此配置的实测结果。建议使用隔离测试配置和新档，分别检查仅原版依赖、再加入 NFF 时的招募名额、重复指令、等待、解散与再招募。不要在进行中的存档卸载框架作对照。

旧工具目录位于 `C:\Users\menji\Documents\Codex\2026-11-21\ca\work\follower01`。复核使用 `Validate\bin\Debug\net8.0\Mutagen.Bethesda.Skyrim.dll` 和 `lib\io_scene_nifly\NiflyDLL.dll`。本机 Windows 中文语音位于 `C:\Windows\Speech_OneCore\Engines\TTS\zh-CN`。归档检查使用 Python 3.12 的 zipfile，另有 `C:\Program Files\7-Zip\7z.exe`。

在 C、D 盘可访问文件名中未定位 CreationKit.exe、PapyrusCompiler.exe、Caprica.exe、独立 LipGenerator、xWMAEncode 或专用 FUZ 打包器。此结果不覆盖访问受限目录和未解压的工具。未安装依赖，未写入真实 Data、MO2 配置或存档。

## 复核命令

在本工程的 audit 目录使用 PowerShell 7。首条命令从原有工具位置读入 Mutagen，若目标插件哈希不同则拒绝覆盖审计结果。第二条使用本机 Python 重算保护清单、归档、安装目录、主文件及 NIF。重新运行不需要初始化参数。

```powershell
.\Read-Baseline.ps1
$python = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $python -B .\check.py
```

仅比对稳定目录、回滚包、旧包覆盖结果与新测试包的模型和纹理时，可使用 `check.py --assets-only --package <测试包路径>`，无需读取当前 MO2 模组或加载本地工具。此模式还检查新包根目录包含已变更的 ESP。它不检查新插件行为。
