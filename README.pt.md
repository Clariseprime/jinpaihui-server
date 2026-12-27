<div align="center">

# 🎰 Jinpaihui Game Server

Backend do jogo Godot de moeda virtual Jinpaihui: contas, carteira, e-mail, códigos e console de operações

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[**⬇️ Versões**](https://github.com/Clariseprime/jinpaihui-server/releases/latest)

</div>

---

## ✨ O que é isto?

Jinpaihui é um jogo entre amigos com moeda puramente virtual (sem dinheiro real, sem PvP). Este servidor cuida de contas e dados entre dispositivos.

## 🚀 Recursos

- **Contas** — token, hash com sal
- **Carteira** — resgates atômicos
- **E-mail** com recompensas
- **Códigos** de resgate
- **Console ops** — localhost + PIN
- **Limite de taxa** e backups diários

## 🧭 Arquitetura

```mermaid
flowchart LR
    A[Cliente Godot] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[admin.html] -->|só local| E[ops.py]
    E --> C
```

- `app.py` — API do jogo: contas, carteira, e-mail, códigos
- `ops.py` — serviço de operações: só localhost, PIN
- `admin.html` — página de administração

## 📦 Executar

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> Edição pública: configuração de produção, banco e credenciais não estão no repo.

## ❓ Perguntas frequentes

<details>
<summary><b>É aposta com dinheiro real?</b></summary>

Não. Moeda puramente virtual entre amigos, sem depósitos nem saques, sem PvP.
</details>

<details>
<summary><b>Por que o cliente liquida?</b></summary>

Prioridade à sensação e ao offline; o servidor é o registro autoritativo de contas e ativos, com resgates atômicos.
</details>

## 🗺 Roteiro

- [x] Contas e carteira
- [x] Resgates atômicos
- [x] E-mail e códigos
- [x] Console ops e limites
- [ ] Carteira autoritativa no servidor
- [ ] Ranking
