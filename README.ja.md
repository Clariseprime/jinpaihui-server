<div align="center">

# 🎰 Jinpaihui Game Server

Godot バーチャル通貨ゲーム Jinpaihui のバックエンド：アカウント、ウォレット、メール、コード、運営コンソール

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[**⬇️ リリース**](https://github.com/Clariseprime/jinpaihui-server/releases/latest)

</div>

---

## ✨ これは何？

Jinpaihui は純粋なバーチャル通貨の友達同士のゲーム（リアルマネーなし、PvPなし）。このサーバーがアカウントとデバイス間データを管理します。

## 🚀 機能

- **アカウント** — トークン、ソルト付きハッシュ
- **ウォレット** — アトミックな報酬受取
- **メール**報酬
- **交換コード**
- **運営コンソール** — localhost + PIN
- **レート制限**と日次バックアップ

## 🧭 アーキテクチャ

```mermaid
flowchart LR
    A[Godot クライアント] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[admin.html] -->|ローカルのみ| E[ops.py]
    E --> C
```

- `app.py` — ゲームAPI：アカウント、ウォレット、メール、コード
- `ops.py` — 運営サービス：localhost のみ、PIN
- `admin.html` — 管理ページ

## 📦 実行

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> 公開版：本番設定・データベース・認証情報はリポジトリにありません。

## ❓ よくある質問

<details>
<summary><b>リアルマネーの賭博ですか？</b></summary>

違います。友達同士の純バーチャル通貨で、入出金なし、PvPなしです。
</details>

<details>
<summary><b>なぜクライアント精算？</b></summary>

手触りとオフライン優先。サーバーはアカウントと資産の権威ある記録で、報酬受取はアトミックです。
</details>

## 🗺 ロードマップ

- [x] アカウントとウォレット
- [x] アトミック報酬
- [x] メールとコード
- [x] 運営コンソールと制限
- [ ] サーバー権威ウォレット
- [ ] ランキング
