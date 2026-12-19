# 0.2.3 对话与 NFF 脚本

整合版沿用 0.2.2 的 ESP、SEQ、8 个对话片段及语音映射，保留 ESP 内原版本标识。运行目标为 Skyrim SE 与 Nether’s Follower Framework 2.8.6.0b。本目录只含项目源码、台词表和验证记录。游戏文件、NFF、真实音频及口型须另行提供。

## 离线校验

在 0.2.3 目录运行，使用 Python 3.12 标准库。请勿开启 Python 优化模式。

```powershell
python -B dialogue/verify.py --source-only
python -B dialogue/verify.py --zip dist/NiveaFollower_SE_0.2.3_NFF_EN_ZH_TEST_Full.zip
```

第一条在内存生成并回读对话记录和脚本，检查 39 条回复、5 种状态、585 个非目标条件及 307 个脚本模拟案例。第二条还会核验整合包的 ESP、SEQ、8 个 PEX 和 39 个 FUZ。已解压时可改用 `--data build/Data`。未指定来源时依次查找 build/Data 和 dist 中的完整包，都不存在时只做源码校验。

- 可加 `--mo2 <MO2根目录>`，从 StockGame/Data/Skyrim - Misc.bsa 和 mods 下唯一匹配的 NFF 读取脚本，复核 21 个调用的签名，在模拟对象上解释真实 SearchAlias 指令。目标控制器及插件的 SHA-256 见 [本地验证记录](papyrus/verified-local.json)。更换 NFF 版本需重新核对接口。
- 可加 `--baseline <0.1.7完整包路径>`，基于旧 ESP 从源码在内存重建整个插件，核对整合版 SHA-256。无需 0.2.0 或 0.2.2 安装包。
- [构建脚本](papyrus/build.py) 中的 fragment 生成 [PSC](papyrus/Source/)，再用本项目的有限语法汇编器构建 Skyrim 3.2 PEX。直接运行 `python -B dialogue/papyrus/build.py` 会重新写入该目录的 Source 和 Scripts。验证器只在内存中重建。

## 源码与验证边界

[基础台词](lines.tsv) 和 [指令短句](gates.tsv) 由 [对话分支](routes.py) 选择。[文件映射](mapping.tsv) 按 INFO 列出选项、双语文本、调用脚本、实际游戏文件名。39 条记录复用 33 个声音。验证器检查 [历史解码数据](fuz-check.tsv) 与 [XAudio2 结果](xaudio2.tsv) 的一致性，有安装包时还会检查语音和口型哈希、音频容器头。上述命令不重新播放声音。

招募按角色引用检查 NFF 成员与空槽，交由 NFF 自动选位。等待、继续、交易和解散只针对已核验的本人。脚本追踪前缀为 `[Niv022]`。离线验证不覆盖真实游戏的菜单时序、队伍变化、语音或脸部动作。
