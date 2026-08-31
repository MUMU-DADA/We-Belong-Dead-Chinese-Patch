# 语言入口审计

审计基线：原始 `We Belong Dead.pck`（Godot 4.6.2）。

- `project.binary` 登记了英文 `WeBelongDead.en.translation` 与 `CharNames.en.translation`。
- 导出的主菜单场景包含 `LanguageOption`，选项字符串为 `English`、`Korean`。
- 因此必须按原生多语言路径准备 `zh_CN` 资源并增加“简体中文”选项；不能再按“无语言设置”处理。
- 导出场景和 `main_menu.gdc` 是二进制资源。准备阶段已记录证据和修改边界，但未伪造一个只改显示文字、未验证 locale 映射的入口。

发布门禁：`project.binary`、主菜单选项和脚本索引映射三者必须在同一份补丁中一致；否则只能使用默认英文路径覆盖，并在发布说明中标为临时回退。
