<div align="center">

# 🎰 Jinpaihui Game Server

Backend des Godot-Spiels mit virtueller Währung Jinpaihui: Konten, Wallet, Mail, Codes und Ops-Konsole

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[**⬇️ Releases**](https://github.com/Clariseprime/jinpaihui-server/releases/latest)

</div>

---

## ✨ Was ist das?

Jinpaihui ist ein Spiel unter Freunden mit rein virtueller Währung (kein echtes Geld, kein PvP). Dieser Server verwaltet Konten und geräteübergreifende Daten.

## 🚀 Funktionen

- **Konten** — Token, gesalzener Hash
- **Wallet** — atomare Belohnungen
- **Mail** mit Belohnungen
- **Einlösecodes**
- **Ops-Konsole** — Localhost + PIN
- **Rate-Limit** und tägliche Backups

## 🧭 Architektur

```mermaid
flowchart LR
    A[Godot-Client] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[admin.html] -->|nur lokal| E[ops.py]
    E --> C
```

- `app.py` — Spiel-API: Konten, Wallet, Mail, Codes
- `ops.py` — Ops-Service: nur Localhost, PIN
- `admin.html` — Admin-Seite

## 📦 Ausführen

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> Öffentliche Ausgabe: Produktionskonfiguration, Datenbank und Zugangsdaten sind nicht im Repo.

## ❓ FAQ

<details>
<summary><b>Ist das Glücksspiel um echtes Geld?</b></summary>

Nein. Rein virtuelle Währung unter Freunden, keine Ein- oder Auszahlungen, kein PvP.
</details>

<details>
<summary><b>Warum rechnet der Client ab?</b></summary>

Spielgefühl und Offline zuerst; der Server ist das maßgebliche Register für Konten und Assets, Belohnungen atomar.
</details>

## 🗺 Roadmap

- [x] Konten und Wallet
- [x] Atomare Belohnungen
- [x] Mail und Codes
- [x] Ops-Konsole und Limits
- [ ] Maßgebliche Server-Wallet
- [ ] Rangliste
