# D1 对话插件静态回读

需要 .NET 8 和 Mutagen.Bethesda.Skyrim 0.49.0。项目不加载游戏和任务脚本，运行时不读取语音文件或 PEX。以下命令从 0.2.6 目录执行。第一条使用已有的完整 NuGet 缓存。

```powershell
dotnet restore qa/check/Check.csproj --source "$HOME\.nuget\packages"
dotnet run -c Release --no-restore --project qa/check/Check.csproj
```

默认读 build/Data/NiveaFollower.esp。第二条命令末尾可加 `-- <ESP路径>` 指向其他文件。源表使用工程 data 下的 slots.tsv 和 Nivea_Daily_01.tsv。失败时程序返回非零退出码，成功输出见 [mutagen.txt](mutagen.txt)。

- Mutagen 对本地引用、声明的母版范围、任务启动标志、控制器与玩家别名、全局变量、分支和 INFO 的 VMAD、中文台词与选项进行检查。借助类型化条件数据，检查玩家和角色双侧安全条件、队友与派系、等待状态、距离及话题开关。未加载 Skyrim.esm 校验所有外部引用的对象内容。
- Legacy.cs 中的摘要来自 0.2.4 完整包的原始 ESP。校验时按原始 FormID 排序，核对 87 条非文件头记录的类型、ID、标志及字段。豁免两处话题计数、两处旧回复前驱、两条环境短评新增的 VMAD 和末尾 3 个条件。这些调整由结构化检查另外覆盖。
- 此工具用于当前 174 条 D1 测试集。若有意调整接入行、脚本端点、全局变量或状态条件，应同步审查校验用例。通过仅说明文件结构和条件与预期相符，未验证实际触发、存档恢复及口型。
