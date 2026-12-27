<div align="center">

# 🎰 Jinpaihui Game Server

Backend del juego Godot de moneda virtual Jinpaihui: cuentas, billetera, correo, códigos y consola de operaciones

[简体中文](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.md#readme) · [English](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.en.md#readme) · [Español](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.es.md#readme) · [Português](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.pt.md#readme) · [Русский](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ru.md#readme) · [Deutsch](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.de.md#readme) · [日本語](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.ja.md#readme) · [Français](https://github.com/Clariseprime/jinpaihui-server/blob/main/README.fr.md#readme)

[**⬇️ Versiones**](https://github.com/Clariseprime/jinpaihui-server/releases/latest)

</div>

---

## ✨ ¿Qué es esto?

Jinpaihui es un juego entre amigos con moneda puramente virtual (sin dinero real, sin PvP). Este servidor gestiona cuentas y datos entre dispositivos.

## 🚀 Funciones

- **Cuentas** — token, hash con sal
- **Billetera** — reclamos atómicos
- **Correo** con recompensas
- **Códigos** de canje
- **Consola ops** — localhost + PIN
- **Límite de tasa** y copias diarias

## 🧭 Arquitectura

```mermaid
flowchart LR
    A[Cliente Godot] -->|HTTPS API| B[app.py<br/>FastAPI]
    B --> C[(SQLite)]
    D[admin.html] -->|solo local| E[ops.py]
    E --> C
```

- `app.py` — API del juego: cuentas, billetera, correo, códigos
- `ops.py` — servicio de operaciones: solo localhost, PIN
- `admin.html` — página de administración

## 📦 Ejecutar

```bash
pip install fastapi uvicorn
uvicorn app:app --host 127.0.0.1 --port 8000
```

> Edición pública: configuración de producción, base de datos y credenciales no están en el repo.

## ❓ Preguntas frecuentes

<details>
<summary><b>¿Es apuestas con dinero real?</b></summary>

No. Moneda puramente virtual entre amigos, sin depósitos ni retiros, sin PvP.
</details>

<details>
<summary><b>¿Por qué el cliente liquida?</b></summary>

Prioridad a la sensación y al juego offline; el servidor es el registro autoritativo de cuentas y activos, con reclamos atómicos.
</details>

## 🗺 Hoja de ruta

- [x] Cuentas y billetera
- [x] Reclamos atómicos
- [x] Correo y códigos
- [x] Consola ops y límites
- [ ] Billetera autoritativa en servidor
- [ ] Clasificación
