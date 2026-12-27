"""金牌会第一阶段。玩家路由挂接原服务，管理接口仅由 private.py 提供。"""
import datetime as dt
import hashlib, json, os, re, secrets, sqlite3, time
from contextlib import closing, contextmanager
from pathlib import Path
from fastapi import HTTPException, Header
from pydantic import BaseModel, Field, ConfigDict

SCHEMA = """
CREATE TABLE IF NOT EXISTS ops_users(uid INTEGER PRIMARY KEY, banned INTEGER NOT NULL DEFAULT 0, login INTEGER, seen INTEGER);
CREATE TABLE IF NOT EXISTS ops_items(kind TEXT, id TEXT, payload TEXT NOT NULL, enabled INTEGER NOT NULL, created INTEGER, PRIMARY KEY(kind,id));
CREATE TABLE IF NOT EXISTS ops_receipts(uid INTEGER,kind TEXT,id TEXT,amount INTEGER,at INTEGER,PRIMARY KEY(uid,kind,id));
CREATE INDEX IF NOT EXISTS ops_limits ON ops_receipts(kind,id);
CREATE TABLE IF NOT EXISTS ops_audit(seq INTEGER PRIMARY KEY,at INTEGER,actor TEXT,action TEXT,target TEXT,detail TEXT);
CREATE TABLE IF NOT EXISTS ops_days(day TEXT,uid INTEGER,PRIMARY KEY(day,uid));
CREATE TRIGGER IF NOT EXISTS ops_login AFTER INSERT ON tokens BEGIN
 INSERT INTO ops_users(uid,login) VALUES(NEW.user_id,NEW.created_at) ON CONFLICT(uid) DO UPDATE SET login=excluded.login;
 INSERT OR IGNORE INTO ops_days VALUES(date(NEW.created_at,'unixepoch','+8 hours'),NEW.user_id);
END;
"""
def require(ok,msg,status=422):
    if not ok:
        raise HTTPException(status, msg)

def migrate(c):
    for t, fields in dict(users='id username created_at', tokens='user_id created_at token', saves='user_id data version updated_at',claims='activity_id user_id').items():
        require(set(fields.split()) <= {r[1] for r in c.execute('pragma table_info('+t+')')},'数据库结构不兼容 '+t)
    c.executescript('BEGIN IMMEDIATE;'+SCHEMA+'COMMIT;')

@contextmanager
def tx(api):
    with closing(api.db()) as c, c:
        c.execute('BEGIN IMMEDIATE')
        yield c

def guard(c,uid):
    if c.execute('SELECT 1 FROM ops_users WHERE uid=? AND banned=1',(uid,)).fetchone():
        c.rollback()
        raise HTTPException(403,'账号已停用')

def seen(c,uid):
    guard(c,uid)
    now=int(time.time())
    c.execute('INSERT INTO ops_users(uid,seen) VALUES(?,?) ON CONFLICT(uid) DO UPDATE SET seen=excluded.seen WHERE seen<?',(uid,now,now-60))
    c.execute("INSERT OR IGNORE INTO ops_days VALUES(date(?,'unixepoch','+8 hours'),?)",(now,uid))
    c.commit()

def audit(c,actor,action,target,detail=''):
    c.execute('INSERT INTO ops_audit(at,actor,action,target,detail) VALUES(?,?,?,?,?)',(int(time.time()),actor,action,str(target),detail))

def timestamp(value):
    t=dt.datetime.fromisoformat(value.replace('Z','+00:00'))
    require(t.tzinfo is not None,'时间必须含时区')
    return int(t.timestamp())

def live(p,now):
    return timestamp(p['start'])<=now<timestamp(p['end'])

def merged(path,db):
    cfg=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    now=time.time()
    with closing(db()) as c:
        for k in ('activities','announcements'):
            rows=c.execute('SELECT id,payload,enabled FROM ops_items WHERE kind=? ORDER BY created DESC',(k,)).fetchall()
            ids={r[0] for r in rows}
            original=[x for x in cfg.get(k,[]) if x.get('id') not in ids]
            cfg[k]=[p for _,raw,on in rows if on and live(p:=json.loads(raw),now)]+original
    return cfg

class Take(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    id:str=Field(min_length=1,max_length=64)
    version:int=Field(ge=0)

def install(api):
    with closing(api.db()) as c:
        migrate(c)
    @api.app.get('/api/mail')
    def inbox(authorization:str|None=Header(default=None)):
        uid=api.current_user(authorization)['id']
        with closing(api.db()) as c:
            rows=c.execute("""SELECT i.payload,r.uid FROM ops_items i LEFT JOIN ops_receipts r
            ON r.uid=? AND r.kind=i.kind AND r.id=i.id WHERE i.kind='mail' AND i.enabled=1 ORDER BY i.created DESC""",(uid,))
            return {'items':[dict(p,claimed=r[1] is not None) for r in rows if (p:=json.loads(r[0]))['uid'] in (0,uid) and live(p,time.time())]}

    def take(kind,body,auth):
        uid=api.current_user(auth)['id']
        key=body.id.upper() if kind=='code' else body.id
        with tx(api) as c:
            guard(c,uid)
            now=int(time.time())
            row=c.execute('SELECT data,version FROM saves WHERE user_id=?',(uid,)).fetchone()
            data,ver=(json.loads(row[0]),row[1]) if row else ({},0)
            if c.execute('SELECT 1 FROM ops_receipts WHERE uid=? AND kind=? AND id=?',(uid,kind,key)).fetchone():
                return dict(ok=True,already_claimed=True,version=ver,balance=data.get('balance'))
            r=c.execute('SELECT payload FROM ops_items WHERE kind=? AND id=? AND enabled=1',(kind,key)).fetchone()
            require(r,'无效或未开放',404)
            p=json.loads(r[0])
            require(p['uid'] in (0,uid) and live(p,now),'无效或未开放',404)
            if ver!=body.version or 'balance' not in data:
                return api.JSONResponse({'version':ver,'code':'version_conflict' if 'balance' in data else 'save_not_initialized'},status_code=409)
            count=c.execute('SELECT count(*) FROM ops_receipts WHERE kind=? AND id=?',(kind,key)).fetchone()[0]
            require(not p['limit'] or count<p['limit'],'已领完',409)
            n=p['coins']
            old=api._as_int_amount(data.get('balance'),api.MAX_BALANCE)
            require(old is not None and old+n<=api.MAX_BALANCE,'余额异常')
            data['balance']=old+n
            c.execute('INSERT INTO ops_receipts VALUES(?,?,?,?,?)',(uid,kind,key,n,now))
            c.execute('UPDATE saves SET data=?,version=?,updated_at=? WHERE user_id=?',(json.dumps(data,ensure_ascii=False),ver+1,now,uid))
            audit(c,str(uid),'领取 '+kind,key,str(n))
            return dict(ok=True,already_claimed=False,version=ver+1,balance=old+n,reward={'coins':n})

    @api.app.post('/api/mail/claim')
    def mail(body:Take,authorization:str|None=Header(default=None)):
        return take('mail',body,authorization)
    @api.app.post('/api/redeem')
    def redeem(body:Take,authorization:str|None=Header(default=None)):
        return take('code',body,authorization)

def backup(api,folder):
    folder=Path(folder)
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    dest=folder/(time.strftime('jph-%Y%m%d-%H%M%S-')+secrets.token_hex(4)+'.db')
    os.close(os.open(dest,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
    with closing(api.db()) as src,closing(sqlite3.connect(dest)) as out:
        src.backup(out,pages=256)
        require(out.execute('PRAGMA integrity_check').fetchone()[0]=='ok','备份校验失败',500)
    return dest.name
