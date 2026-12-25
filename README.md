# MingYue Official App Store

**[中文说明](#中文说明) | [English](#english)**

---

## 中文说明

### 介绍

这是 **[MingYue](https://github.com/KOPElan/mingyue)** 的官方 Docker Compose 应用商店，采用明月原生 **App Store Spec v1** 规范（`index.json` + `apps/<slug>/app.json` + 纯净 `docker-compose.yml`）。

> MingYue 商店引擎同时保持对第三方 **CasaOS AppStore** 仓库（`Apps/<AppName>/docker-compose.yml` + `x-casaos`）的向后兼容。

#### 目录结构

```text
mingyue-store/
├── index.json                         # 商店总索引（自动生成，请勿手动修改）
├── .github/workflows/build-index.yml  # 推送 apps/** 后自动校验并重建 index.json
├── README.md
└── apps/
    └── <slug>/
        ├── app.json                   # 明月原生应用清单（标题/简介/分类/端口/图标/截图/架构）
        ├── docker-compose.yml         # 纯净标准 Docker Compose（无第三方冗余字段）
        ├── icon.svg / icon.png        # 可选本地图标（远程同步时优先于 app.json 的 icon URL）
        └── screenshots/               # 可选本地预览截图目录（远程同步时自动提取）
```

### 第三方提交应用要求

欢迎提交新的应用或改进现有模板。只需在 `apps/<slug>/` 下添加应用目录并提交 PR：

1. **目录命名（`slug`）**
   - 仅允许字母、数字、`.`、`_`、`-`，以字母或数字开头，长度不超过 128 字符，建议使用全小写短横线（如 `uptime-kuma`）。
   - 必须包含 `app.json` 和 `docker-compose.yml` 两个文件。

2. **编写 `app.json`**
   - 最小示例：
     ```json
     {
       "id": "alist",
       "name": {
         "en_us": "AList",
         "zh_cn": "AList 网盘聚合"
       },
       "tagline": {
         "en_us": "File list program supporting multiple storages",
         "zh_cn": "支持多网盘挂载与 WebDAV 的聚合文件列表"
       },
       "description": {
         "en_us": "AList supports mounting local storage, S3, Google Drive, OneDrive, and many cloud drives.",
         "zh_cn": "聚合管理本地存储与各大主流网盘，提供统一浏览、在线预览与 WebDAV 挂载能力。"
       },
       "category": "cloud",
       "version": "latest",
       "developer": "AList",
       "author": "YourName",
       "icon": "https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg/alist.svg",
       "architectures": ["amd64", "arm64"],
       "scheme": "http",
       "port": "5244",
       "index_path": "/"
     }
     ```
   - **推荐通过 MingYue 面板「本地私有商店」可视化配置生成应用**，可自动使用官方分类码与标准格式。
   - 若手动编写 `app.json`，`category` **必须**使用下方官方分类码表中的值（CI 会自动校验）：

     | 分类码 (`id`) | 中文 (zh_cn) | English (en_us) |
     | :--- | :--- | :--- |
     | `media` | 影音媒体 | Media |
     | `photos` | 相册图库 | Photos |
     | `cloud` | 云存储 | Cloud |
     | `downloader` | 下载工具 | Downloader |
     | `home-automation` | 智能家居 | Home Automation |
     | `developer` | 开发工具 | Developer |
     | `network` | 网络工具 | Network |
     | `security` | 安全隐私 | Security |
     | `monitoring` | 监控运维 | Monitoring |
     | `productivity` | 效率办公 | Productivity |
     | `ai` | 人工智能 | AI |
     | `utilities` | 实用工具 | Utilities |
     | `other` | 其他 | Other |

   - 可选字段：`thumbnail`（缩略图 URL）、`screenshots`（截图 URL 数组）、`tips`（安装提示说明）、`fields`（用户可配置变量声明，见下方）。
   - 本地资源：远程商店同步时会自动识别同目录下的 `icon.svg` / `icon.png` / `thumbnail.*` 以及 `screenshots/` 下的图片文件。

3. **编写 `docker-compose.yml` 与用户可配置项（`fields`）**
   - 保持为标准、纯净的 Docker Compose 配置，不要混入 `x-casaos` 等第三方私有字段。
   - 推荐使用 `restart: unless-stopped`，并避免绑定不必要的特权模式。
   - **内置环境变量**（MingYue 部署时自动注入，无需在 `fields` 中声明）：`$AppID`（及 `/DATA/AppData/$AppID`）、`$APP_ID`、`$PUID`、`$PGID`、`$TZ`、`$UMASK`（均支持 `${VAR}` 写法）。
   - **变量契约**：只在 YAML 值中写 `$NAME` 或 `${NAME}`，按 `[A-Za-z_][A-Za-z0-9_]*` 区分大小写。键和 YAML 注释不参与替换，带引号的 `#` 和块标量里的文字属于值。`$$` 原样交给 Compose，例如 `$$HOSTNAME`。
   - `:-`、`-`、`:?`、`?`、`:+`、`+` 及嵌套操作数中的非内置变量也必须声明，例如 `${PORT:-8080}` 和 `${PORT:?required}` 都需要 `fields.key = PORT`。安装时内置值优先，其他字段先取去掉首尾空白的输入，空值回退到 `fields.default`，再应用运算符。带冒号的运算符同时检查未设置和空串。输入值中的 `$` 按字面量处理。
   - 未满足的 `:?` / `?` 表达式保留给 Compose，可能读取部署环境中的同名变量。要求向导和 API 在部署前拦截空值时，请设 `required: true`。这项检查早于模板中的默认值。
   - **用户可配置变量**（如媒体目录、音乐目录、下载目录、密码等）：在 `docker-compose.yml` 中使用标准 `${VAR}` 占位符，并在 `app.json` 的 `fields` 数组中声明元数据，安装向导会自动渲染对应表单（CI 会校验所有非内置 `${VAR}` 都已声明）：
     ```json
     "fields": [
       {
         "key": "MEDIA_DIR",
         "type": "path",
         "label": { "en_us": "Media Directory", "zh_cn": "媒体目录", "zh_tw": "媒體目錄" },
         "description": { "en_us": "Host folder for movies and shows", "zh_cn": "宿主机存放电影、剧集、音乐的目录" },
         "default": "/srv/media",
         "placeholder": "/mnt/data/media",
         "required": true
       }
     ]
     ```
     支持的 `type`：`path`（目录路径）、`text`（文本）、`password`（密码）、`number`（数字）。

4. **不要手动修改 `index.json`**
   - PR 只需改动 `apps/` 目录。合并到 `main` 分支后，GitHub Actions（`.github/workflows/build-index.yml`）会自动校验 `docker-compose.yml` 是否存在并重新生成提交 `index.json`。

### 自建私有 App Store 说明

`apps/<slug>/` 是唯一需要维护的数据源，不需要额外安装独立的索引生成工具。根据使用场景可选择以下方式：

#### 方式一：Fork / 推送到自己的 GitHub 仓库（远程商店）

1. Fork 本仓库，或将本仓库克隆并推送到你自己的 GitHub 仓库。
2. 在仓库的 **Settings → Actions → General → Workflow permissions** 中开启 **Read and write permissions**，这样推送 `apps/**` 到 `main` 后，自带的 `build-index.yml` 会自动重建并提交 `index.json`。
3. 按需增删 `apps/<slug>/` 下的应用模板。
4. 在 MingYue 面板中添加商店源，适配器选择 **MingYue Native**，填入你的 GitHub 仓库地址和分支（默认 `main`）即可同步。

> 若需要自定义 `index.json` 中的商店显示名称（`store_name`），修改 `.github/workflows/build-index.yml` 中的 `"MingYue Official Store"` 即可。

#### 方式二：拉取到本地，导入 MingYue（本地私有商店 / 内网 / 其他 Git 托管）

1. 将本仓库拉取到本地（或按相同 `apps/<slug>/` 结构新建目录）：
   ```bash
   git clone https://github.com/KOPElan/mingyue-store.git my-store
   ```
2. 直接在 `apps/<slug>/` 下维护你的 `app.json` 与 `docker-compose.yml`。
3. 在 MingYue 中将该目录作为**本地私有商店**导入（或通过 MingYue 的私有商店 Git Clone 功能拉取自建 Gitea / GitLab 等仓库）：
   - **无需手动生成 `index.json`**：MingYue 导入时会自动校验目录，如果缺少 `index.json` 会自动根据 `apps/*/app.json` 生成；加载应用时也直接读取 `apps/*/app.json`，在保存、删除或推送变更时会自动重建索引。
   - **关于图标与截图**：目前本地私有商店仅使用 `app.json` 中配置的远程图片 URL，暂不会自动扫描加载本地 `icon.*` / `screenshots/` 文件。

> **提示**：MingYue 的「远程商店源」同步目前支持 GitHub 仓库地址和 `https://*.tar.gz` 归档；如果你把私有商店托管在 Gitea、GitLab 等非 GitHub 平台，请使用 MingYue 的「本地私有商店」Git Clone / Pull 功能接入。

---

## English

### Overview

Official Docker Compose app store for **[MingYue](https://github.com/KOPElan/mingyue)** using MingYue's native **App Store Spec v1** (`index.json` + `apps/<slug>/app.json` + pure `docker-compose.yml`).

> MingYue's store engine also stays backwards-compatible with third-party **CasaOS AppStore** repositories (`Apps/<AppName>/docker-compose.yml` + `x-casaos`).

#### Directory Layout

```text
mingyue-store/
├── index.json                         # Total index (auto-generated; do not edit manually)
├── .github/workflows/build-index.yml  # Validates apps & rebuilds index.json on push
├── README.md
└── apps/
    └── <slug>/
        ├── app.json                   # MingYue native app manifest
        ├── docker-compose.yml         # Pure standard Docker Compose (no vendor bloat)
        ├── icon.svg / icon.png        # Optional local icon (overrides app.json URL on remote sync)
        └── screenshots/               # Optional local screenshots (auto-extracted on remote sync)
```

### Submitting an App (Third-Party Contributors)

Add a directory under `apps/<slug>/` and open a Pull Request:

1. **Directory name (`slug`)**: Must match `^[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}$` (lowercase kebab-case recommended, e.g. `uptime-kuma`). Must contain both `app.json` and `docker-compose.yml`.
2. **`app.json`**: Fill in `id`, localized `name` / `tagline` / `description` (`en_us` and `zh_cn`), `category`, `version`, `developer`, `author`, `icon`, `architectures`, `scheme` (`http` / `https`), `port`, and `index_path`. Optional fields: `thumbnail`, `screenshots`, `tips`.
3. **`docker-compose.yml`**: Keep it pure, standard Docker Compose without vendor-specific blocks like `x-casaos`. Common placeholders (`$AppID` / `/DATA/AppData/$AppID`, `$APP_ID`, `$PUID`, `$PGID`, `$UMASK`, `$TZ`, and `${...}` forms) are automatically substituted during deployment. Declare other names in `app.json` under `fields`, even inside `${PORT:-8080}`, `${PORT:?required}` or nested operands. Only YAML values are scanned. Use `$$` to escape a dollar sign. Set `required: true` to reject missing input before Compose can consult its environment.
4. **Do not edit `index.json` manually**: Only modify files under `apps/`. After merging to `main`, `.github/workflows/build-index.yml` automatically validates `docker-compose.yml` exists and rebuilds `index.json`.

### Self-Hosting a Private App Store

`apps/<slug>/` is the single source of truth — no separate index generator tool is required.

#### Option 1: Fork or push to your own GitHub repo (Remote Store)

1. Fork this repository or push it to your own GitHub repository.
2. Enable **Read and write permissions** under **Settings → Actions → General → Workflow permissions** so `.github/workflows/build-index.yml` can automatically commit `index.json` when you push to `apps/**`.
3. Customize `store_name` in `.github/workflows/build-index.yml` if desired.
4. Add your GitHub repo URL in MingYue as a **MingYue Native** store source.

#### Option 2: Clone locally and import into MingYue (Local Private Store / Air-gapped / Other Git Hosts)

1. Clone this repository locally (or create a directory with the same `apps/<slug>/` layout):
   ```bash
   git clone https://github.com/KOPElan/mingyue-store.git my-store
   ```
2. Add or edit `apps/<slug>/app.json` and `docker-compose.yml`.
3. Import the directory as a **Local Private Store** in MingYue (or use MingYue's Git Clone feature for self-hosted Gitea/GitLab repos):
   - **No manual indexing needed**: MingYue automatically generates `index.json` if it is missing on import, reads `apps/*/app.json` directly, and rebuilds `index.json` on save/delete/publish.
   - **Icons & screenshots**: Local private stores currently use remote URLs defined in `app.json` rather than local `icon.*` / `screenshots/` files.

> **Note**: Remote store URL sync in MingYue currently supports GitHub URLs and `https://*.tar.gz` archives. For private stores hosted on Gitea, GitLab, or other Git platforms, use MingYue's **Local Private Store** Git Clone / Pull workflow.
