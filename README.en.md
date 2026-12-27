<div align="center">

# 🎰 Jinpaihui Game Server

**金牌会服务端**

Backend for the Godot virtual-currency game *Jinpaihui*:
accounts, wallet, mail, redeem codes and an ops console

[![Release](https://img.shields.io/github/v/release/Clariseprime/jinpaihui-server?style=flat-square&color=2ea44f)](https://github.com/Clariseprime/jinpaihui-server/releases)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)

[简体中文](README.md) · [English](README.en.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Français](README.fr.md)

</div>

---

## ✨ What is this?

*Jinpaihui* is a Godot virtual-currency game for friends (purely virtual, no real money, no PvP).
Gameplay settles locally on the client; this server handles accounts and cross-device data.

## 🚀 Features

| Feature | Description |
|---|---|
| **Accounts** | Register/login, token auth, salted password hashing |
| **Wallet** | Balance sync, atomic reward claiming |
| **Mail** | System mail with attachment rewards |
| **Redeem codes** | Limited/time-boxed campaign codes |
| **Ops console** | Localhost-only service, PIN lock, auto-lock |
| **Rate limiting** | Per-endpoint IP/account limits, unified 429 |
| **Backups** | Daily SQLite backup, 7 kept |

## 📦 Run

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> Public edition: production config, database and credentials are not in this repo.

<div align="center">

*Small stakes for fun — so we only play with virtual ones.* 🎰

</div>
