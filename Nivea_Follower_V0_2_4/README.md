# 妮薇娅 V0.2.4 · 颈部整合测试版

0.2.4 将 0.2.3 本体、0.2.3a NeckFit 和 0.2.3b NeckSupport 的最终生效内容合成一个 MO2 模组。0.2.3b 完整覆盖 0.2.3a 的同名模型。其余 65 个文件沿用 0.2.3，包含插件、任务启动文件、8 个脚本、39 段语音和 16 张贴图。没有改动招募、解散、角色 ID、插件名称或共用动画。

## 安装与回滚

- 前置依赖为 Skyrim Special Edition 与自行安装的 Nether’s Follower Framework。本次核对的 NFF 版本为 2.8.6.0b。含 Microsoft Zira 临时测试音的完整包和回滚包仅上传到维护者的 GitHub 发行草稿，公开分发许可尚未确认。
- 退出游戏并保留旧存档。在 MO2 安装 `NiveaFollower_SE_0.2.4_NFF_EN_ZH_TEST_Full.zip`，启用 `NiveaFollower_SE_0.2.4_NFF_EN_ZH_TEST` 并停用旧版妮薇娅及独立补丁。右栏只保留一个 `NiveaFollower.esp`，排在 `nwsFollowerFramework.esp` 之后。
- 回退到合并前的配置时，停用 0.2.4，再启用 0.2.3、0.2.3a 和 0.2.3b，后者覆盖前者。如需回到较大转头幅度的 0.2.3a，同时停用 0.2.3b。旧目录若遗失，请解压 `NiveaFollower_SE_pre-0.2.4_RollbackLayers.zip` 后分别安装其中的三个 ZIP。不要将外层备份当作模组安装。切换文件不会回退存档中的任务或随从状态。

## 颈部与高领

| 0.2.3a | 0.2.4（含 0.2.3b） |
| --- | --- |
| ![侧倾时原来的颈部](art/before_tilt.png) | ![修正颈部和领口的跟随效果](art/after_tilt.png) |

以上为相同镜头和骨骼输入下的 Blender 离线预览。减少头部对颈部的拉扯，扩大颈根到下颌的权重过渡范围，给高领和领扣更多躯干支撑。颈骨侧倾 10°、头骨再倾 24° 时，下巴横移从 3.16 降至 1.39 个游戏单位。对 8 段本机动作的 3,786 帧取头颈相对旋转，颈部皮肤网格边长增幅的逐帧第 95 百分位均值从 32.0% 降到 5.8%。[逐段统计](qa/sweep.json) · [姿态检查](qa/motion.json)

只调整头、颈和上脊柱的蒙皮权重。[模型检查](qa/audit.json) 核对了顶点、法线、UV、材质和骨骼变换。单独由头骨驱动的转头幅度会减小，头颈反向旋转时面朝方向可能变化。游戏内实时注视、动作混合、颈侧与领口穿插仍需实测。

## 核验与重建

[切换前](qa/before.json) 与 [切换后](qa/after.json) 的 66 个文件摘要一致。静态检查包含 MO2 文件优先级、NFF 插件及脚本、贴图引用和对话关联。未启动游戏或改写存档。[逐文件校验值](files.sha256) · [发行包校验值](SHA256SUMS)

以下命令在本目录运行，使用 Python 3.12 和同仓库的 0.2.3 检查工具。重建时将回滚包中的三个原始 ZIP 放在 inputs 目录。仅核对完整包时使用第二行即可。

```powershell
python -B release.py --build --inputs inputs
python -B release.py --verify dist/NiveaFollower_SE_0.2.4_NFF_EN_ZH_TEST_Full.zip
```

仅在 Windows 的 Nivea01Test 配置保留了三层原始目录时使用自动切换。先退出游戏、MO2 和编辑器。将 $mo2 设为含 mods 和 profiles 的目录。命令默认预演，附加 `--apply` 才会修改列表。切换前后的列表及回执保存在本地 deployment 目录。

```powershell
python -B release.py --mo2 $mo2
python -B release.py --mo2 $mo2 --rollback
```

如需单独重建模型，准备已解压的 0.2.3 完整包，将环境变量 MOD 指向包含 meshes 的目录，PORT 指向包含 lib/io_scene_nifly 和 NiflyDLL.dll 的工具工程根目录（DLL 放在 io_scene_nifly 内），并准备 NumPy 与 PyNifly 所需依赖。运行 `python -B art/neck_fit.py` 和 `python -B art/audit_neck.py`，对照 files.sha256 中的 NIF 摘要。
