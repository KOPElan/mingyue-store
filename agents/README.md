# Agent Hub 参考模型 · Reference models

明月优先使用服务器 CLI 返回的模型。当前配置没有成功缓存且 CLI 暂时无法提供列表时，明月会读取此目录中的 `models.json`。离线时使用发布包内的快照。这份列表只用于提供候选项，不代表账号权限，也不会更改默认模型。

按 `codex`、`copilot`、`antigravity` 分组维护。每项的 `id` 是传给 CLI 的模型标识，`name` 用于展示。只有确认模型支持的思考强度时，才填写可选的 `efforts` 数组。发布前核对上游 CLI 及模型文档，勿添加账号、令牌或私有端点。

MingYue checks the host CLI first, then its last successful catalog for the same configuration. If both are unavailable, it reads `models.json` here or uses the bundled snapshot offline. These suggestions do not imply account access or override the CLI default.

Group entries by CLI. Use the CLI model identifier for `id`, a display label for `name`, and optional verified reasoning levels for `efforts`. Check upstream documentation before updating. Keep account data, tokens and private endpoints out of this file.
