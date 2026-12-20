# 妮薇娅 · Nivea Follower SE

《上古卷轴 V：天际 特别版》独立随从 MOD。妮薇娅是一名擅长寒霜与恢复魔法的龙人法师。角色沿用银白色长发、弯角、膜翼、鳞尾与白紫长裙，使用独立的模型与贴图路径。

**[V0.2.6 R1 日常对白第一辑测试版](Nivea_Follower_V0_2_6/README.md)** 已接入第一辑全部 174 句，包含 52 个中文选项、26 组对话和 12 条记忆回调。与原有 39 条回应合计 213 条游戏语音。保留原有外观、NFF 招募和英语测试配音。[关系成长](Nivea_Follower_V0_2_6/docs/关系.md)调整为累计有效同行至少 3 小时达到挚友、15 小时达到生死相托的伙伴，保留已取得的阶段。246 项离线验证通过，游戏内表现和旧存档兼容性仍需实测。

[安装与回滚](Nivea_Follower_V0_2_6/docs/安装升级回滚.md) · [逐句条件](Nivea_Follower_V0_2_6/qa/integration.tsv) · [实机清单](Nivea_Follower_V0_2_6/docs/实机测试.md) · [安装核验](Nivea_Follower_V0_2_6/qa/deployed.json) · [上一版 V0.2.5](Nivea_Follower_V0_2_5/README.md) · [颈部与高领对比](Nivea_Follower_V0_2_4/README.md#颈部与高领) · [NFF 脚本](Nivea_Follower_V0_2_3/dialogue/) · [模型与发型](Nivea_Follower_V0_2_3/art/)

源码标签为 `v0.2.6-r1-test`，保留原版 `v0.2.6-test`、`v0.2.5-test` 及对应发行草稿。测试配音的公开分发许可尚未确认。含音频的完整包、试听页面、语音库和带构建输入的工程压缩包均限维护者在发行草稿中访问。公开源码不含这些资源。

**默认公开发行版为 [0.1.7](https://github.com/yapengfan/Nivea-Skyrim-Follower/releases/tag/v0.1.7)**，本版校正了手臂和手腕的蒙皮，沿开衩、荷叶袖和裙摆加入了花叶刺绣与缎面暗纹。

历史测试版 [0.2.3](Nivea_Follower_V0_2_3/README.md)、[0.2.0](Nivea_Follower_V0_2_0/README.md) 及 [37 条双语台词本](Nivea_Follower_V0_2_0/localization/README.md) 保留供回查。测试 0.2.6 时请停用早期版本和独立颈部补丁。

| 正面 | 背面 | 屈肘测试 |
| :---: | :---: | :---: |
| ![正面](Nivea_Follower_V0_1_7/full.png) | ![背面](Nivea_Follower_V0_1_7/back.png) | ![屈肘](Nivea_Follower_V0_1_7/bend.png) |

这些预览由 Blender 读取导出的游戏模型和贴图后渲染。游戏内光照及动作包会影响表现。0.1.7 完成了离线蒙皮与资源检查，实机待机、施法和战斗动作仍待复测。

## 用 MO2 安装 0.1.7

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

## 下载和校验发行包

完整包和补丁保存在 GitHub Releases。克隆工程后，可在根目录使用有仓库访问权限的 GitHub CLI 账号下载并核对 0.1.7 完整包。

```powershell
gh release download v0.1.7 --repo yapengfan/Nivea-Skyrim-Follower --pattern "*.zip" --dir Nivea_Follower_V0_1_7 --skip-existing
Get-FileHash Nivea_Follower_V0_1_7/NiveaFollower_SE_0.1.7_Full.zip -Algorithm SHA256
```

将输出与 [SHA256SUMS.txt](Nivea_Follower_V0_1_7/SHA256SUMS.txt) 中同名文件的校验值对照。
