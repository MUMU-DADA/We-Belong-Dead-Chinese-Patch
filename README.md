# We Belong Dead 简体中文补丁开发区

本目录是汉化开发工作区，不是最终发布包。翻译人员只修改 `translation/` 下的工作文件；`extracted/` 是从原始 `We Belong Dead.pck` 提取的只读基线，`tools/` 是可重复执行的提取、扫描和打包工具。

## 已确认的游戏结构

- 引擎：Godot 4.x；当前 PCK 头部标记为 Godot 4.6.2，资源包内有 554 个条目。
- 文本系统：Dialogue Manager 对话资源 + Godot `.translation` 资源；主要语言资源为 `Translations/WeBelongDead.en.translation` 和 `Translations/CharNames.en.translation`。
- PCK 内还包含 `Dialogues/WeBelongDead.dialogue` 的导入结果，以及菜单/场景二进制资源。
- 根目录没有可直接覆盖的独立文本目录，因此最终实现默认按方案 2：安装脚本备份并重建 PCK；若后续确认 Godot 外置资源包优先级可用，再切换为方案 1。
- 游戏原生存在英文/韩文语言入口；最终翻译应新增 `zh_CN` 资源、注册项目翻译列表并向主菜单增加“简体中文”，不得只改显示文本而不改 locale 映射。

## 工作流程

1. 用 `tools/extract-pck-python.ps1` 从目标游戏根目录提取基线。
2. 用 `tools/scan-text.ps1` 生成 `translation/text-inventory.json`，再用 `tools/build-workset.ps1` 生成供译者使用的 `translation/workset.jsonl`。
3. 译者只填写工作集中的 `translation` 字段，不修改 `source`、路径、键名、标签和占位符。
4. 根据翻译结果生成 Godot 中文资源和补丁 payload，运行 `tools/build-patch.ps1 -RequireComplete` 生成最终 ZIP；`tools/prepare.ps1` 可从原始 PCK 重新建立提取、扫描和工作集基线，且不会覆盖已有工作集。
5. `tools/build-release.ps1` 会把发布所需文件整理到 ZIP 根目录。玩家把 ZIP 解压到游戏根目录，双击 `安装汉化.cmd` 或 `卸载汉化.cmd`；脚本不要求填写参数。

原始 PCK、提取缓存、Python 依赖和中间报告不得进入最终 ZIP。最终 ZIP 只包含玩家需要的安装/卸载脚本、补丁 payload、许可证和简短说明。

发布前按 `RELEASE_CHECKLIST.md` 逐项确认；没有完成字体接入、语言入口和专业审校时，不要把当前准备目录或 ZIP 误当成最终可发布补丁。
