# 语言入口判定与实现策略

`project.binary` 已确认存在 `internationalization/locale/translations` 配置，但当前只登记：

- `res://Translations/WeBelongDead.en.translation`
- `res://Translations/CharNames.en.translation`

主菜单导出场景 `export-2eb337...-MainMenu.scn` 明确包含 `LanguageOption`，已有 `English`、`Korean` 两个选项；因此游戏原生支持语言选择。当前没有 `zh`/`zh_CN` 资源登记，中文入口尚未完成，不能继续沿用“没有语言菜单”的结论。

实现顺序：

1. 对话行保留稳定的 `translation_key`，生成 `zh_CN` 对话/角色名资源；不得把中文文本写入键名作为唯一实现，否则语言切换和后续修订会失效。
2. 在 `project.binary` 注册 `res://Translations/WeBelongDead.zh_CN.translation` 与 `CharNames.zh_CN.translation`，并在 `MainMenu.scn` 的 `LanguageOption` 增加“简体中文”。同时审阅 `main_menu.gdc` 的选项索引和 locale 映射，确保选择该项调用 `zh_CN`。
3. 在无法安全修改导出二进制脚本前，不得声称语言入口已完成；临时覆盖默认英文资源只能作为回退方案，并需在发布说明中明确。

此策略不改变资源路径、UID、脚本标识符或玩家存档格式。
