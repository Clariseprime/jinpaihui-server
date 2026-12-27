<div align="center">

# 🎰 Jinpaihui Game Server

Backend du jeu Godot à monnaie virtuelle Jinpaihui : comptes, portefeuille, courrier, codes et console d'exploitation

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[**⬇️ Versions**](https://github.com/Clariseprime/jinpaihui-server/releases/latest)

</div>

---

## ✨ Qu'est-ce que c'est ?

Jinpaihui est un jeu entre amis à monnaie purement virtuelle (pas d'argent réel, pas de PvP). Ce serveur gère les comptes et les données entre appareils.

## 🚀 Fonctionnalités

- **Comptes** — jeton, hachage salé
- **Portefeuille** — récompenses atomiques
- **Courrier** avec récompenses
- **Codes** d'échange
- **Console ops** — localhost + PIN
- **Limitation** et sauvegardes quotidiennes

## 🧭 Architecture

```mermaid
flowchart LR
    A[Client Godot] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[admin.html] -->|local uniquement| E[ops.py]
    E --> C
```

- `app.py` — API du jeu : comptes, portefeuille, courrier, codes
- `ops.py` — service d'exploitation : localhost uniquement, PIN
- `admin.html` — page d'administration

## 📦 Exécuter

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> Édition publique : configuration de production, base et identifiants absents du repo.

## ❓ FAQ

<details>
<summary><b>Paris en argent réel ?</b></summary>

Non. Monnaie purement virtuelle entre amis, sans dépôts ni retraits, sans PvP.
</details>

<details>
<summary><b>Pourquoi le client règle ?</b></summary>

Sensation et hors-ligne d'abord ; le serveur est le registre autoritaire des comptes et actifs, récompenses atomiques.
</details>

## 🗺 Feuille de route

- [x] Comptes et portefeuille
- [x] Récompenses atomiques
- [x] Courrier et codes
- [x] Console ops et limites
- [ ] Portefeuille autoritaire serveur
- [ ] Classement
