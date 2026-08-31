# 翻译工作集字段

`workset.jsonl` 每行一个 JSON 对象：

- `id`：稳定的工作项 ID。
- `source_file`：原资源路径，仅用于定位上下文。
- `kind`：`dialogue`、`translation`、`menu` 或 `other_visible`。
- `field`：资源字段名（如 `text`、`character`、`title`）；翻译候选清单可能没有此字段。
- `key`：原始键或可追溯定位信息。
- `source`：原文，只读。
- `context`：同一资源附近的原文片段，只读。
- `translation`：译者填写的简体中文，初始为空。
- `notes`：译注、人物口吻或梗说明。
- `status`：`todo`、`review`、`done`。

不要删除条目或重排文件；脚本使用 `id` 合并翻译并检查遗漏。
