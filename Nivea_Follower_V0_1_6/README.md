# Nivea Follower SE 0.1.6 · 饰品材质

## 安装与回退

- 首次安装使用 Full。已装 0.1.5 时可以只用 Patch，放在原模组之后覆盖。两个包任选其一，保留已有 NiveaFollower.esp 的加载顺序。若直接更新原模组目录，关闭游戏再启动即可加载新资源。
- 本次只更新 meshes/Nivea01/Nivea.nif、textures/Nivea01/finery.dds 和 finery_n.dds。无新增插件或运行时依赖。单独安装补丁时停用该补丁即可回退。直接覆盖时可从 0.1.5 完整包恢复旧 NIF，旧版不会读取新增贴图。
- 桌面 V4.15 美术工程保持原样。此目录内的 Nivea_SE_Readback.blend 是从游戏网格和 DDS 回读的离线检查场景，保留原作工程另存的工作流程。

## 本次细节

33 个网格使用新饰品图集。脚背、腕带用菱纹织带与细边，腰部与头侧的流苏用纵向丝束和银质收口，菱形坠饰采用浅紫切面，链扣、珍珠、交叉系绳及结饰分别处理反光、编织方向和法线。鞋面、鞋跟、鞋底继续使用 0.1.5 的纯珍珠白材质。两张 2048 × 2048 BC7 贴图含 12 级 mip，法线图 Alpha 控制高光强度。

## 检查范围

- NIF 回读 78 个网格、245040 个三角面。逐三角面核对饰品的坐标和骨权重，另 45 个网格回读数据沿用上一版。UV 接缝处的顶点拆分有变化。检查了法线、分区、绑定矩阵、每点最多四组权重及所有漫反射和法线文件引用。
- 同机位的 before_ 图片为 0.1.5，其他为 0.1.6。waist 腰饰、temple 头饰、wrist 腕饰、ankle 脚踝、bodice 胸衣、full 全身。均为 Blender 模拟光照，未在游戏中实测本版。部分与衣料合在一起的底纹沿用旧贴图，未改衣料本体或衣褶。高光受游戏光照和画质配置影响。
- scripts 是工程留档，依赖工作区 work/follower01/fit16、相邻 fit15、上游 braid.p 与 jewel.p、PyNifly、texconv 及 Blender。brocade.py 生成图集，texconv 压制 DDS，layout.py 和 build.py 输出 NIF，audit.py 和 check.py 回读核对，再用 studio.py 渲染。安装无需运行脚本。
