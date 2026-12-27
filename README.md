<div align="center">

# 🎰 金牌会服务端

**Jinpaihui Game Server**

《金牌会》Godot 虚拟币游戏的后端：账号、钱包、邮件、兑换码与运营后台

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[![Release](https://img.shields.io/github/v/release/Clariseprime/jinpaihui-server?style=flat-square&color=2ea44f)](https://github.com/Clariseprime/jinpaihui-server/releases)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Godot](https://img.shields.io/badge/Godot_Client-478CBF?style=flat-square&logo=godotengine&logoColor=white)

[更新日志](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) · [报告问题](https://github.com/Clariseprime/jinpaihui-server/issues)

</div>

---

## ✨ 这是什么

《金牌会》是一个朋友间玩的 Godot 虚拟币游戏（纯虚拟货币，无真钱、无 PvP）。
本仓库是它的服务端：游戏本体在客户端本地结算，服务端负责账号体系与跨设备数据。

## 🚀 功能

| 功能 | 说明 |
|---|---|
| **账号系统** | 注册/登录、令牌鉴权、密码加盐哈希 |
| **钱包** | 余额同步、原子领奖（防重复领取） |
| **邮件系统** | 系统邮件、附件奖励领取 |
| **兑换码** | 运营发码、限量/限时兑换 |
| **运营后台** | 仅本机访问的 ops 服务 + PIN 锁 + 自动锁定 |
| **网关限流** | 按接口的 IP/账号双维度限流，统一 429 响应 |
| **每日备份** | SQLite 自动备份，保留 7 份 |

## 🧭 架构

```mermaid
flowchart LR
    A[Godot 客户端] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[运营后台 admin.html] -->|仅本机| E[ops.py]
    E --> C
```

- `app.py` — 游戏 API：账号、钱包、邮件、兑换码
- `ops.py` — 运营服务：仅监听本机，PIN 鉴权
- `admin.html` — 运营后台页面

## 📦 运行

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> 本仓库为公开版源码：生产配置、数据库与运营凭据不在仓库内，
> 部署时请通过环境变量与反向代理补齐 HTTPS 与限流。

## ❓ 常见问题

<details>
<summary><b>这是真钱赌博吗？</b></summary>

不是。纯虚拟货币、朋友间娱乐，无充值、无提现、无 PvP。
</details>

<details>
<summary><b>为什么结算在客户端？</b></summary>

朋友小游戏优先手感与离线可玩，服务端只做账号与资产的权威记录；领奖走原子操作防重复。
</details>

## 🗺 路线图

- [x] 账号与钱包
- [x] 原子领奖
- [x] 邮件与兑换码
- [x] 运营后台与限流
- [ ] 服务端权威钱包（第二阶段）
- [ ] 排行榜

<div align="center">

*小赌怡情，大赌伤身——所以我们只玩虚拟的。* 🎰

</div>
