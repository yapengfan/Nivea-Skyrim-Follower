# 妮薇娅随从 SE　0.3.0 R1 · Art68

在 0.3.0 R1 Lite 上移植 Nivea_V6.8.blend 的静态修补、部分材质与低面数结构。原工程与 MO2 中的旧 R1 目录保留。测试包和预览工程随维护者发行草稿提供。

## 安装与回退

**整合版，推荐。** 在 MO2 中用独立名称安装 `NiveaFollower_SE_0.3.0_R1_Lite_Art68_NFF_EN_ZH_TEST_Full.zip`。保留 R1 所需依赖与排序，停用旧 R1 和独立 Art68 补丁，仅启用整合版。退出游戏后停用整合版并启用旧 R1，即可恢复原外观。本机 Nivea01Test 已使用整合版。

整合版有 1,339 个文件，替换 1 个模型和 2 张贴图，新增 12 张贴图。插件、脚本和语音均与 R1 一致。[合并明细](reports/integrated.json) · [安装记录](reports/installed.json) · [发行文件校验](reports/release.sha256)

**仅装补丁，和整合版二选一。**

1. 保留 R1 本体及其依赖。在 MO2 中选择从压缩包安装，选择 `NiveaFollower_SE_0.3.0_R1_Art68_Patch.zip`，使用独立名称。不要合并进本体。
2. 在左栏启用补丁，让它的文件优先级高于 R1。本体仍需启用。确认 Nivea.nif、silk.dds、pumps.dds 的冲突由补丁胜出。若另装妮薇娅外观包，先确认没有后加载的同名文件。
3. 重启游戏后读取存档。回退时退出游戏，在 MO2 取消勾选这一项。没有新增 ESP、脚本、任务、语音、骨架文件或存档操作。

只适用于本次核对过的 R1。模型基线 SHA-256 为 `451040a7b204a7514fdbb8e40b31e925c68598496a663fb2e054da26e07e854d`。补丁仅含妮薇娅专属目录中的 1 个 NIF 和 14 个 DDS，另有 13 个 DDS 引用由原版 R1 提供。

## 先看模型修补

| 观察角度 | R1 | Art68 |
| --- | --- | --- |
| 隐藏唇片，查看脸壳上的旧嘴沟 | [原脸壳](renders/before_relief.png) | [修补后](renders/after_relief.png) |
| 嘴唇侧面 | [原侧面](renders/before_profile.png) | [贴合后](renders/after_profile.png) |
| 正面唇色 | [原贴图](renders/before_mouth.png) | [新贴图](renders/after_mouth.png) |
| 头部斜面 | [原头部](renders/before_portrait.png) | [新头部](renders/after_portrait.png) |
| 轻微转头 | [原转头](renders/before_tilt.png) | [新转头](renders/after_tilt.png) |
| 隐藏紫晶腿环，查看旧扣痕迹 | [原凸片](renders/before_garter.png) | [清理后](renders/after_garter.png) |
| 正常佩戴腿环 | [原腿环](renders/before_leg.png) | [新腿环](renders/after_leg.png) |
| 龙翼 | [原翼膜](renders/before_wing.png) | [新翼膜](renders/after_wing.png) |
| 龙尾 | [原鳞片](renders/before_tail.png) | [新鳞片](renders/after_tail.png) |
| 鬓角编结 | [原结饰](renders/before_braid.png) | [精简后](renders/after_braid.png) |
| 腰饰 | [原腰饰](renders/before_detail.png) | [重新贴合](renders/after_detail.png) |
| 全身 | [正面](renders/before_full.png) · [背面](renders/before_back.png) | [正面](renders/after_full.png) · [背面](renders/after_back.png) |
| 离线关节试姿 | [原版](renders/before_flex.png) | [补丁](renders/after_flex.png) |

这些图由 Blender 回读两个实际 SE 网格与 DDS 后用相同灯光、机位渲染。诊断视图只在拍摄时临时隐藏唇片或紫晶件。游戏中的物体全部保留，旧扣残片除外。预览工程 `Nivea_030R1_Art68_SE_Readback.blend` 内嵌预览所用贴图，40 帧试姿仅供查看关节动作，未导入游戏。

## 具体改动

- 口周沿用 V6.8 内的 620 和 621 修补。只改脸壳上 136 个口周点和 19 个鼻底点的深度，更新相邻表面法线，分层贴合唇线、口腔、牙舌。原有微笑宽高、眼睛、鼻尖、下巴和 R1 的头颈蒙皮不变。把原来的两层唇色转为独立贴图。两条眉毛用原 52 点贴合游戏额头，保留眉形。
- 在交付 NIF 上用源模型尺度复测。每 0.5 毫米采样，口周深度二阶差分均方根由 0.172 降到 0.010 毫米。唇缘最大前凸由 1.619 降到 0.097 毫米。眉部采样最大离面量由 3.251 降到 0.375 毫米。唇缘外沿允许约 0.048 毫米嵌入，避免悬空。[口周复测](reports/contact.json)
- 右腿两片旧扣共 198 个三角面。对 198 个面中心及 158 个位置逐一检查下层皮肤，再移除旧扣。重新投射大腿至膝盖的肤色过渡，仅替换两张原有 4K 贴图内相应的 BC7 压缩块。紫晶、双绳与侧扣保留。
- 按 R1 实际承托面调整两枚腰结、两枚臂结和两枚裙结的安装深度。鬓角连接杆与鞋尖饰片已有接触，保留原位。按 V6.8 纹理通道重建角质生长纹、半透明感翼膜、尾鳞、流苏和发束高光。膜翼保持原本的游戏不透明材质。
- 保留原游戏站姿、偏头修正、发际线及蒙皮骨骼。每个保留顶点和 UV 拆分副本均继承原权重。13 枚编结均保留实体镂空，双手保留额外腕部与指节分段。V6.8 的 199 骨、动画和表情驱动仍在美术原件内。

## 面数与验证范围

| 部位 | R1 三角面 | Art68 三角面 |
| --- | ---: | ---: |
| 13 枚编结 | 74,724 | 19,344 |
| 四组流苏 | 30,008 | 8,603 |
| 双手主体 | 29,640 | 18,906 |
| 六组细发束及高光 | 27,624 | 9,636 |
| 袖缘及裙边 | 19,536 | 6,692 |
| 双鞋鞋壳 | 18,848 | 9,288 |
| 腿环与腰饰镶座 | 10,788 | 4,564 |
| 21 节实体银链 | 6,720 | 2,016 |
| 整体，含未改部分 | **344,265** | **205,228** |

共减少 139,037 个三角面，约 40.4%。含接缝的顶点数由 235,853 变为 154,184。NIF 文件由 21.69 MB 降至 13.99 MB。新贴图增加约 37.0 MiB 的压缩资源，实际帧率与显存占用未测。

94 个网格分区中 45 个有改动，仍使用原 47 根蒙皮骨。回读检查未发现新增零面积 UV、保留面翻转或缺失 DDS。剩余 4,591 个零面积 UV 三角面沿用原版。按坐标焊接统计的 256 条多面共边、76 条绕序冲突未增加，未对未确认的原始结构全局重建。静态口部层间距较小，需在游戏远近镜头下确认无闪烁。翼膜下缘的强阴影和手部屈伸仍值得在游戏内复核。未启动 Skyrim，未验证实机动作、物理与光照。

[分件统计](reports/parts.json) · [NIF 及贴图核对](reports/audit.json) · [文件校验](reports/files.sha256) · [本机重建入口](scripts/Rebuild.ps1)

重建脚本使用本机既有 Blender、Python、Nifly、texconv 和早期工程缓存，需具备对应输入。默认重建补丁，附加 `-Previews` 会重新生成对照图和 Blender 回读工程。安装补丁无需这些工具。
