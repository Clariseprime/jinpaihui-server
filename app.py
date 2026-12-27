#!/usr/bin/env python3
# 金牌会游戏服务端骨架：账号+云存档、配置下发（活动/公告）、更新包下发
# 结算在客户端本地计算，服务端只存玩家数据和下发配置/更新。
import hashlib
import math
import hmac
import json
import os
import secrets
import sqlite3
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent
# 路径可配置（隔离测试用独立临时库，绝不指向生产库）
DATA_DIR = Path(os.environ.get("JINPAIHUI_DATA_DIR", BASE / "data"))
DB_PATH = Path(os.environ.get("JINPAIHUI_DB_PATH", DATA_DIR / "jinpaihui.db"))
CONFIG_PATH = Path(os.environ.get("JINPAIHUI_CONFIG", BASE / "config.json"))
UPDATES_DIR = Path(os.environ.get("JINPAIHUI_UPDATES_DIR", BASE / "updates"))
VERSION_PATH = UPDATES_DIR / "version.json"
# 原子领奖原型 feature flag：默认关闭，未经确认不切换线上经济规则
SERVER_CLAIM_ENABLED = os.environ.get("SERVER_CLAIM_ENABLED", "0") == "1"
MAX_REWARD = 10_000_000
MAX_BALANCE = 9_007_199_254_740_991  # JS 安全整数上限

def _as_int_amount(v, maximum):
    """金额兼容：int 或数学整数的有限 float（Godot JSON 可能把 22000 序列化为 22000.0）。
    拒绝 bool、小数（不截断）、负数、NaN/Inf、超上限。返回 int 或 None。"""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v if 0 <= v <= maximum else None
    if isinstance(v, float):
        if math.isfinite(v) and v.is_integer() and 0 <= v <= maximum:
            return int(v)
        return None
    return None


app = FastAPI(title="金牌会服务端")
# CORS 放开：Godot 客户端直连
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def db() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.execute("PRAGMA busy_timeout=5000")  # 锁等待5s < 客户端8s超时
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               username TEXT UNIQUE NOT NULL,
               password_hash TEXT NOT NULL,
               salt TEXT NOT NULL,
               created_at INTEGER NOT NULL
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS tokens (
               token TEXT PRIMARY KEY,
               user_id INTEGER NOT NULL,
               created_at INTEGER NOT NULL
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS saves (
               user_id INTEGER PRIMARY KEY,
               data TEXT NOT NULL DEFAULT '{}',
               version INTEGER NOT NULL DEFAULT 0,
               updated_at INTEGER NOT NULL DEFAULT 0
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS claims (
               user_id INTEGER NOT NULL,
               activity_id TEXT NOT NULL,
               reward_coins INTEGER NOT NULL,
               claimed_at INTEGER NOT NULL,
               PRIMARY KEY (user_id, activity_id)
           )"""
    )
    conn.commit()
    return conn


def hash_password(password: str, salt: str) -> str:
    # pbkdf2 哈希存密码，不存明文
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 200_000
    ).hex()


def issue_token(conn: sqlite3.Connection, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO tokens (token, user_id, created_at) VALUES (?, ?, ?)",
        (token, user_id, int(time.time())),
    )
    conn.commit()
    return token


def current_user(authorization: str | None) -> sqlite3.Row:
    # 从 Authorization: Bearer <token> 解析当前用户
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="缺少登录 token")
    token = authorization[len("Bearer "):].strip()
    conn = db()
    row = conn.execute(
        "SELECT u.* FROM tokens t JOIN users u ON u.id = t.user_id WHERE t.token = ?",
        (token,),
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=401, detail="token 无效")
    return row


class AuthIn(BaseModel):
    username: str
    password: str


class SaveIn(BaseModel):
    data: dict
    version: int


MAX_BODY = 5 * 1024 * 1024  # 请求体上限5MB（与反代模板一致）


@app.middleware("http")
async def limit_body(request: Request, call_next):
    cl = request.headers.get("content-length")
    if cl and cl.isdigit() and int(cl) > MAX_BODY:
        await request.body()  # 排空请求体再回413，避免连接重置（生产由反代硬限） 
        return JSONResponse(status_code=413,
                            content={"detail": "请求体过大", "code": "body_too_large"})
    return await call_next(request)


def normalize_username(name: str) -> str:
    # 规范化规则：去首尾空白 + Unicode NFC；大小写敏感（保留既有行为，避免存量账号碰撞）
    return unicodedata.normalize("NFC", name).strip()


@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/register")
def register(body: AuthIn):
    username = normalize_username(body.username)
    if not username or len(body.password) < 6:
        raise HTTPException(status_code=400, detail="用户名不能为空，密码至少 6 位")
    salt = secrets.token_hex(16)
    conn = db()
    try:
        cur = conn.execute(
            "INSERT INTO users (username, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
            (username, hash_password(body.password, salt), salt, int(time.time())),
        )
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="用户名已被注册")
    user_id = cur.lastrowid
    conn.execute(
        "INSERT INTO saves (user_id, data, version, updated_at) VALUES (?, '{}', 0, 0)",
        (user_id,),
    )
    conn.commit()
    token = issue_token(conn, user_id)
    conn.close()
    # 兼容新增字段：稳定不可变 user_id + 规范用户名（旧客户端忽略即可）
    return {"token": token, "user_id": user_id, "username": username}


@app.post("/api/login")
def login(body: AuthIn):
    conn = db()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (normalize_username(body.username),)
    ).fetchone()
    if row is None or not hmac.compare_digest(
        hash_password(body.password, row["salt"]), row["password_hash"]
    ):
        conn.close()
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = issue_token(conn, row["id"])
    conn.close()
    return {"token": token, "user_id": row["id"], "username": row["username"]}


@app.post("/api/logout")
def logout(authorization: str | None = Header(default=None)):
    # 可选接口（默认启用，旧客户端不调用不受影响）：撤销当前令牌，
    # 其他设备令牌不受影响。令牌当前无过期时间，撤销即失效；
    # 重复退出（同一令牌再调）返回 401。
    user = current_user(authorization)  # 无效/已撤销 -> 401
    token = authorization[len("Bearer "):].strip()
    conn = db()
    conn.execute("DELETE FROM tokens WHERE token = ?", (token,))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.get("/api/save")
def get_save(authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    conn = db()
    row = conn.execute(
        "SELECT data, version, updated_at FROM saves WHERE user_id = ?", (user["id"],)
    ).fetchone()
    conn.close()
    if row is None:
        return {"data": {}, "updated_at": 0, "version": 0}
    return {
        "data": json.loads(row["data"]),
        "updated_at": row["updated_at"],
        "version": row["version"],
    }


@app.put("/api/save")
def put_save(body: SaveIn, authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    conn = db()
    conn.execute("BEGIN IMMEDIATE")  # 与 claim 同一写锁，防 PUT/claim 并发双写
    row = conn.execute(
        "SELECT version FROM saves WHERE user_id = ?", (user["id"],)
    ).fetchone()
    server_version = row["version"] if row else 0
    # 乐观锁：客户端 version 与服务器不一致 -> 409，带回服务器当前 version
    if body.version != server_version:
        conn.rollback()
        conn.close()
        return JSONResponse(
            status_code=409,
            content={"detail": "存档版本冲突", "version": server_version},
        )
    if SERVER_CLAIM_ENABLED:
        # 凭证保持：旧客户端 PUT 整档不得抹掉服务端 claims 凭证
        ids = [r[0] for r in conn.execute(
            "SELECT activity_id FROM claims WHERE user_id = ?", (user["id"],))]
        if ids:
            claimed = body.data.get("claimed")
            merged = list(claimed) if isinstance(claimed, list) else []
            for i in ids:
                if i not in merged:
                    merged.append(i)
            body.data["claimed"] = merged
    new_version = server_version + 1
    now = int(time.time())
    conn.execute(
        """INSERT INTO saves (user_id, data, version, updated_at) VALUES (?, ?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET data=excluded.data,
               version=excluded.version, updated_at=excluded.updated_at""",
        (user["id"], json.dumps(body.data, ensure_ascii=False), new_version, now),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "version": new_version, "updated_at": now}


@app.get("/api/config")
def get_config():
    # 活动/公告配置：每次读文件，改 config.json 即生效，不用重启
    cfg = (json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
           if CONFIG_PATH.exists() else {"activities": [], "announcements": []})
    cfg.setdefault("capabilities", {})["server_claim"] = SERVER_CLAIM_ENABLED
    return JSONResponse(cfg)


@app.get("/api/version")
def get_version():
    # 更新清单：读 updates/version.json
    if VERSION_PATH.exists():
        return JSONResponse(json.loads(VERSION_PATH.read_text(encoding="utf-8")))
    return {"latest_version": "0.0.0", "download_url": "", "sha256": "", "notes": ""}


@app.get("/updates/{filename}")
def download_update(filename: str):
    # 静态下发更新包，只允许 updates 目录内的普通文件
    safe = Path(filename).name
    target = UPDATES_DIR / safe
    if not target.is_file():
        raise HTTPException(status_code=404, detail="更新包不存在")
    return FileResponse(target, filename=safe)


class ClaimIn(BaseModel):
    activity_id: str
    version: int


def _err(status, code, detail, **extra):
    return JSONResponse(status_code=status,
                        content={"detail": detail, "code": code, **extra})


@app.post("/api/claim")
def claim(body: ClaimIn, authorization: str | None = Header(default=None)):
    if not SERVER_CLAIM_ENABLED:
        return _err(403, "server_claim_disabled", "服务端领奖未启用")
    user = current_user(authorization)  # 401
    # 服务端配置定金额/币种/有效期，客户端不得指定
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        acts = {a["id"]: a for a in cfg.get("activities", [])}
    except Exception:
        return _err(500, "config_error", "活动配置异常")
    act = acts.get(body.activity_id)
    if act is None:
        return _err(404, "activity_not_found", "未知活动")
    reward = act.get("reward")
    coins_raw = reward.get("coins", reward.get("balance")) if isinstance(reward, dict) else reward
    coins = _as_int_amount(coins_raw, MAX_REWARD)
    if coins is None or coins < 1:
        return _err(500, "config_error", "活动奖励配置异常")
    try:
        start = datetime.fromisoformat(act["start"])
        end = datetime.fromisoformat(act["end"])
    except Exception:
        return _err(500, "config_error", "活动时间配置异常")
    now_dt = datetime.now(timezone.utc)
    conn = db()
    try:
        conn.execute("BEGIN IMMEDIATE")  # 同一写事务
        row = conn.execute(
            "SELECT data, version FROM saves WHERE user_id = ?", (user["id"],)
        ).fetchone()
        data = json.loads(row["data"]) if row else {}
        cur_ver = row["version"] if row else 0
        prev = conn.execute(
            "SELECT reward_coins, claimed_at FROM claims WHERE user_id=? AND activity_id=?",
            (user["id"], body.activity_id)).fetchone()
        if prev is not None:
            conn.rollback()
            return {"ok": True, "already_claimed": True,
                    "activity_id": body.activity_id,
                    "reward": {"coins": prev["reward_coins"]},
                    "balance": (_as_int_amount(data.get("balance", 0), MAX_BALANCE) if _as_int_amount(data.get("balance", 0), MAX_BALANCE) is not None else data.get("balance", 0)), "version": cur_ver}
        # 旧 claimed 迁移：存档里已有该活动 ID 视为已领取，补凭证不补发
        claimed_list = data.get("claimed") if isinstance(data.get("claimed"), list) else []
        if body.activity_id in claimed_list:
            conn.execute(
                "INSERT OR IGNORE INTO claims VALUES (?,?,?,?)",
                (user["id"], body.activity_id, coins, int(time.time())))
            conn.commit()
            return {"ok": True, "already_claimed": True, "legacy": True,
                    "activity_id": body.activity_id, "reward": {"coins": coins},
                    "balance": (_as_int_amount(data.get("balance", 0), MAX_BALANCE) if _as_int_amount(data.get("balance", 0), MAX_BALANCE) is not None else data.get("balance", 0)), "version": cur_ver}
        # 空档边界：未初始化存档（data为空或缺balance整档字段）拒绝领取，
        # 禁止生成只有balance/claimed的残缺快照。客户端应先PUT整档再重试。
        if not data or "balance" not in data:
            conn.rollback()
            return _err(409, "save_not_initialized",
                        "存档未初始化，请先上传完整存档再领取", version=cur_ver)
        if body.version != cur_ver:
            conn.rollback()
            return _err(409, "version_conflict", "存档版本冲突", version=cur_ver)
        if now_dt < start:
            conn.rollback()
            return _err(422, "activity_not_started", "活动未开始", version=cur_ver)
        if now_dt >= end:
            conn.rollback()
            return _err(422, "activity_ended", "活动已结束", version=cur_ver)
        balance = _as_int_amount(data.get("balance", 0), MAX_BALANCE)
        if balance is None:
            conn.rollback()
            return _err(422, "invalid_balance", "存档余额异常", version=cur_ver)
        if balance + coins > MAX_BALANCE:
            conn.rollback()
            return _err(422, "balance_overflow", "余额越界", version=cur_ver)
        now = int(time.time())
        conn.execute("INSERT INTO claims VALUES (?,?,?,?)",
                     (user["id"], body.activity_id, coins, now))
        if os.environ.get("CLAIM_FAIL_POINT") == "after_claim_insert":
            raise RuntimeError("injected failure")
        data["balance"] = balance + coins
        data["claimed"] = claimed_list + [body.activity_id]
        new_ver = cur_ver + 1
        conn.execute(
            """INSERT INTO saves (user_id, data, version, updated_at) VALUES (?,?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET data=excluded.data,
                   version=excluded.version, updated_at=excluded.updated_at""",
            (user["id"], json.dumps(data, ensure_ascii=False), new_ver, now))
        conn.commit()
        return {"ok": True, "already_claimed": False,
                "activity_id": body.activity_id, "reward": {"coins": coins},
                "balance": data["balance"], "version": new_ver, "updated_at": now}
    except HTTPException:
        conn.rollback(); raise
    except Exception:
        conn.rollback()
        return _err(500, "claim_failed", "领取失败，已回滚")
    finally:
        conn.close()
