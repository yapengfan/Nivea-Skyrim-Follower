# 妮薇娅 · Nivea Follower SE

《上古卷轴 V：天际 特别版》独立随从 MOD。妮薇娅是一名擅长寒霜与恢复魔法的龙人法师。角色沿用银白色长发、弯角、膜翼、鳞尾与白紫长裙，使用独立的模型与贴图路径。

**当前可安装版本为 [0.1.7](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/tag/v0.1.7)**，本版校正了手臂和手腕的蒙皮，沿开衩、荷叶袖和裙摆加入了花叶刺绣与缎面暗纹。

| 正面 | 背面 | 屈肘测试 |
| :---: | :---: | :---: |
| ![正面](Nivea_Follower_V0_1_7/full.png) | ![背面](Nivea_Follower_V0_1_7/back.png) | ![屈肘](Nivea_Follower_V0_1_7/bend.png) |

这些预览由 Blender 读取导出的游戏模型和贴图后渲染。游戏内光照及动作包会影响表现。0.1.7 完成了离线蒙皮与资源检查，实机待机、施法和战斗动作仍待复测。

## 用 MO2 安装

| 现有版本 | 选择一个安装包 |
| --- | --- |
| 首次安装或从更早版本升级 | [0.1.7 Full 完整包](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/download/v0.1.7/NiveaFollower_SE_0.1.7_Full.zip) |
| 已有完整 0.1.6 | [0.1.7 Patch 增量包](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/download/v0.1.7/NiveaFollower_SE_0.1.7_Patch.zip) |

1. 退出游戏，在 MO2 中选择「从压缩包安装模组」，选取上表的 ZIP。GitHub 自动生成的 Source code 包仅供查看工程。
2. 启用模组和 `NiveaFollower.esp`。使用 Patch 时保留原有 0.1.6，并让 Patch 在 MO2 左栏覆盖它。
3. 从相同的 MO2 配置启动游戏，前往雪漫城龙霄宫寻找妮薇娅。

如需定位，在控制台输入 `help "Nivea" 4`，从 NPC 记录获取本次加载顺序的前两位。用它们替换下方的 `xx`，即可把玩家传送到已放置的妮薇娅身边。

```text
player.moveto xx000805
```

本版 NPC 基础记录为 `xx000803`，已放置的角色引用为 `xx000805`。避免使用 `placeatme` 生成重复角色。

## 工程与回退

| 内容 | 入口 |
| --- | --- |
| 0.1.7 手臂与刺绣 | [修改说明](Nivea_Follower_V0_1_7/README.md) · [Blender 回读工程](Nivea_Follower_V0_1_7/Nivea_SE_Readback.blend) · [安装包校验值](Nivea_Follower_V0_1_7/SHA256SUMS.txt) |
| 0.1.6 绑带、流苏与宝石 | [历史发行包](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/tag/v0.1.6) · [修改说明](Nivea_Follower_V0_1_6/README.md) |
| 覆盖安装前备份 | [0.1.6 原文件](Rollback_0.1.6/) · [0.1.5 原文件](Rollback_0.1.5/) |

单独安装补丁时，停用补丁即可退回上一版。如果直接覆盖了 0.1.6，将 `Rollback_0.1.6` 内的 `meshes` 与 `textures` 按原目录结构复制回妮薇娅的模组目录。回退目录只含被替换的文件。

各版本的 `scripts` 记录模型转换、贴图制作和校验过程。重新制作需要上游美术工程、本地中间数据、Blender、PyNifly 和 DirectXTex。玩家直接使用发行包即可。

## 0.2.0 开发快照

本阶段沿用 0.1.7 的模型与贴图，加入问候、招募、跟随指令和个人对话。[0.2.0 对话测试版](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/tag/v0.2.0-test) 仅供内部测试，仍需在游戏中验证。日常安装请使用 0.1.7。

两个测试整包只选一个。`TEST_Full` 使用静音占位，`TEST_EN_ZH_Full` 保留中文字幕，另有三句英语试音及口型。校验表中的 `LOCAL_Reserved_TEST` 是私有工程内的慢速试听覆盖包，仅供与英语版对照。语音样本只用于个人开发试听。

- [设计与开发交接书](Nivea_Follower_V0_2_0_Design/NIVEA_V0.2.0_设计与开发交接书.md) 和 [37 条台词](Nivea_Follower_V0_2_0_Design/NIVEA_V0.2.0_台词库.tsv)
- [对话与插件生成代码](Nivea_Follower_V0_2_0/src/) 和 [记录校验工具](Nivea_Follower_V0_2_0/check/)
- [中英台词对照](Nivea_Follower_V0_2_0/localization/) · [英语试听](Nivea_Follower_V0_2_0/voice_en/) · [早期普通话试听](Nivea_Follower_V0_2_0/voice/) · [离线校验结果](Nivea_Follower_V0_2_0/reports/sealed.txt)

开发脚本会核对设计交接包和 0.1.7 完整包的 SHA-256。基线检查还会读取 0.1.6 完整包及 0.1.7 补丁。克隆主分支后，用有仓库访问权限的 GitHub CLI 账号在项目根目录执行以下命令，即可补齐各版本的安装包。

```powershell
gh release download v0.1.6 --repo yapengfan/Nivea-Skyrim-Follower --pattern "*.zip" --dir Nivea_Follower_V0_1_6 --skip-existing
gh release download v0.1.7 --repo yapengfan/Nivea-Skyrim-Follower --pattern "*.zip" --dir Nivea_Follower_V0_1_7 --skip-existing
gh release download v0.2.0-test --repo yapengfan/Nivea-Skyrim-Follower --pattern "*_Full.zip" --dir Nivea_Follower_V0_2_0/dist --skip-existing
Get-FileHash Nivea_Follower_V0_1_7/NiveaFollower_SE_0.1.7_Full.zip -Algorithm SHA256
```

将输出与 [SHA256SUMS.txt](Nivea_Follower_V0_1_7/SHA256SUMS.txt) 对照。部分工具依赖本机安装的 Skyrim、.NET、语音引擎和制作工具，请在运行前检查本地路径。
