# Nivea Follower SE 0.1.7 · 手臂校正与白紫刺绣

## 更新

- 沿本机女性人形骨架的肩、肘、腕位置调整手臂。把偏内的肘部向外校正，腕部向前转，指尖稍收。手部、指甲、臂环、腕饰与袖片一起移动。减轻肩部对胸衣的拖拽，重新分配肘腕过渡权重，长垂袖下段逐渐由腰腿带动。
- 在高领和胸衣两侧加入银白绣边，沿开衩、下摆、层叠荷叶边布置花叶、菱纹、珠点与双道绳绣，裙身使用浅薰衣草紫缎面暗纹。更新两张 4096 × 4096 的 BC7 贴图，含 13 级 mip，法线贴图的 Alpha 用于高光。清理部分旧底色混入袖片的问题。
- 保留珍珠白高跟鞋、0.1.6 饰品图集、五官、发型和龙系部件。保持原版人形骨架与动作系统。未修改 ESP、存档、原版资源或 V4.15 源工程。

## 安装和恢复

初装使用 Full。原有完整 0.1.6 时只需用 Patch 覆盖该版。两者选其一，无新增插件。文件夹名沿用 NiveaFollower_SE_0.1_TEST，关闭游戏后从原 MO2 配置启动。直接更新时，项目目录下的 Rollback_0.1.6 保留本次替换前的 3 个文件，按目录结构复制回原模组根目录即可回退。

- meshes/Nivea01/Nivea.nif
- textures/Nivea01/silk.dds
- textures/Nivea01/silk_n.dds

## 预览与边界

before_ 前缀为上版，其他 PNG 为新版。full 全身，arm 腕肘，side 侧面，bend 抬臂屈肘，flex 模拟摆臂，bodice 胸衣，hem 前裙，drape 垂袖和侧裙，back 背面。场景 Nivea_SE_Readback.blend 采用游戏模型与解码贴图，内置简化的摆臂和迈步检查动作。Blender 光照与游戏着色存在差异。

回读 78 个形状、245040 个三角面。为避开原图集中相互覆盖的区域，将 895 个三角面的 UV 移至空处，并处理半精度坐标舍入。接缝所需的顶点数有增加，面数不变，原有少数极小三角面的退化 UV 未全局重展。检查网格、贴图、分区、法线、绑定矩阵和每点最多四骨权重。arm_report.txt 的弯曲数据是独立屈肘测试中边长变化的统计，排除长度小于 0.03 的原始边，不代表整件衣服的平均变化。

尚未在 Skyrim 内验证待机、施法或战斗。不同动作包可能有额外肩腕旋转，极限屈肘仍有局部拉伸，长袖与腰裙可能接触。腕部小坠饰仍随手臂刚性为主，未加物理。袖根和腰侧仍有少量原有遮挡与接合痕迹。

## 制作文件

scripts 文件夹是工作区 work/follower01/fit17 的版本留档，依赖相邻的 fit15/kinds、fit16 的 readback 和 Data、padded/silk.png、PyNifly、DirectXTex、Python（NumPy、SciPy、Pillow）与 Blender。安装无需运行脚本。shifts.npz、arm_roles.npy 保留最终 UV 偏移和袖片识别数据。重建使用 clothmap.py --relocate、build.py、audit.py、weave.ps1、verify.py、studio.py。textures 中提供无损原图。
