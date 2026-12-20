# MingYue Official App Store

Official Docker Compose app store for **[MingYue](https://github.com/KOPElan/mingyue)** — fully compatible with the **CasaOS AppStore** format (`Apps/<AppName>/docker-compose.yml` + `x-casaos`).

**[English](#how-to-add-an-app) | [中文说明](#如何添加新应用)**

## Directory Layout

```text
mingyue-store/
├── README.md
└── Apps/
    ├── Jellyfin/
    │   └── docker-compose.yml
    ├── qBittorrent/
    │   └── docker-compose.yml
    └── ...
```

## Included Starter Apps

| App | Category | Default Port |
| :--- | :--- | :--- |
| Jellyfin | Media | `8096` |
| qBittorrent | Downloader | `8080` |
| Navidrome | Media | `4533` |
| Alist | Cloud | `5244` |
| Vaultwarden | Security | `8000` |
| Uptime Kuma | Utilities | `3001` |
| Gitea | Developer | `3000` |
| Home Assistant | Home Automation | `8123` |
| Nginx Proxy Manager | Network | `81` |
| Portainer | Developer | `9000` |

## How to Add an App

1. Create a folder under `Apps/<AppName>/`.
2. Add `docker-compose.yml` with standard Compose services plus the `x-casaos` metadata block (`title`, `tagline`, `description`, `category`, `icon`, `port_map`, `scheme`, `index`, `architectures`).
3. Optional: include `icon.svg` / `icon.png` and `screenshot-1.png` in the same folder — MingYue automatically extracts and serves them locally.
4. Use `$AppID`, `$PUID`, `$PGID`, `$TZ`, and `/DATA/AppData/$AppID` placeholders so users can customize stack names and storage directories cleanly.

## 如何添加新应用

1. 在 `Apps/` 下新建目录 `Apps/<应用名>/`。
2. 添加 `docker-compose.yml`，包含标准 Compose 服务配置与 `x-casaos` 元数据块（支持 `en_us` / `zh_cn` 双语标题、简介、分类、图标、默认端口）。
3. 可选：在同目录放入 `icon.svg` / `icon.png` 与 `screenshot-1.png`，MingYue 同步时会自动提取并本地托管。
4. 推荐在卷挂载与环境变量中使用 `$AppID`、`$PUID`、`$PGID`、`$TZ` 与 `/DATA/AppData/$AppID` 占位符，方便用户在网页端自定义部署路径与栈名。
