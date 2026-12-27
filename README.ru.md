<div align="center">

# 🎰 Jinpaihui Game Server

Бэкенд Godot-игры на виртуальную валюту Jinpaihui: аккаунты, кошелёк, почта, коды и консоль оператора

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[**⬇️ Релизы**](https://github.com/Clariseprime/jinpaihui-server/releases/latest)

</div>

---

## ✨ Что это?

Jinpaihui — игра для друзей на чисто виртуальную валюту (без реальных денег и PvP). Этот сервер отвечает за аккаунты и данные между устройствами.

## 🚀 Возможности

- **Аккаунты** — токен, хэш с солью
- **Кошелёк** — атомарные награды
- **Почта** с наградами
- **Коды** погашения
- **Ops-консоль** — localhost + PIN
- **Лимиты** и ежедневные бэкапы

## 🧭 Архитектура

```mermaid
flowchart LR
    A[Клиент Godot] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[admin.html] -->|только локально| E[ops.py]
    E --> C
```

- `app.py` — API игры: аккаунты, кошелёк, почта, коды
- `ops.py` — операционный сервис: только localhost, PIN
- `admin.html` — страница админки

## 📦 Запуск

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> Публичная версия: продакшн-конфиг, база и учётные данные не в репозитории.

## ❓ Вопросы

<details>
<summary><b>Это ставки на реальные деньги?</b></summary>

Нет. Чисто виртуальная валюта между друзьями, без вводов и выводов, без PvP.
</details>

<details>
<summary><b>Почему расчёт на клиенте?</b></summary>

Приоритет — ощущения и оффлайн; сервер — авторитетный реестр аккаунтов и активов, награды атомарны.
</details>

## 🗺 Планы

- [x] Аккаунты и кошелёк
- [x] Атомарные награды
- [x] Почта и коды
- [x] Ops-консоль и лимиты
- [ ] Авторитетный кошелёк на сервере
- [ ] Таблица лидеров
