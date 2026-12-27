#!/usr/bin/env python3
"""Lumara online server: static game + SQLite database API + assets."""
import json, os, sqlite3, time, uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(ROOT, "database", "lumara.sqlite3")
os.chdir(ROOT)

def db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS players (
      id TEXT PRIMARY KEY, name TEXT, gender TEXT, job TEXT DEFAULT 'Novice',
      level INTEGER DEFAULT 1, title TEXT, created_at INTEGER, updated_at INTEGER
    );
    CREATE TABLE IF NOT EXISTS saves (
      player_id TEXT PRIMARY KEY, data TEXT, updated_at INTEGER
    );
    CREATE TABLE IF NOT EXISTS achievements (
      player_id TEXT, achievement_id TEXT, title_id TEXT, unlocked_at INTEGER,
      PRIMARY KEY(player_id, achievement_id)
    );
    CREATE TABLE IF NOT EXISTS inventory (
      player_id TEXT, item_id TEXT, qty INTEGER DEFAULT 1,
      PRIMARY KEY(player_id, item_id)
    );
    CREATE TABLE IF NOT EXISTS gacha_log (
      id TEXT PRIMARY KEY, player_id TEXT, pool TEXT, result TEXT, created_at INTEGER
    );
    """)
    conn.commit(); conn.close()

def load_json(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)

class Handler(SimpleHTTPRequestHandler):
    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PUT,OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length: return {}
        try: return json.loads(self.rfile.read(length).decode() or "{}")
        except Exception: return {}

    def do_OPTIONS(self): self.send_json({"ok": True})

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json({"ok": True, "game": "Lumara", "database": "sqlite", "time": int(time.time())})
        if path == "/api/assets":
            return self.send_json({"assets": load_json("assets/manifest.json")})
        if path.startswith("/api/database/"):
            name = path.rsplit("/", 1)[-1]
            allowed = {"items","pets","buffs","debuffs","monsters","jobs","titles"}
            if name not in allowed: return self.send_json({"error": "database not found"}, 404)
            return self.send_json({name: load_json(f"database/{name}.json")})
        if path == "/api/players":
            conn = db(); rows = [dict(r) for r in conn.execute("SELECT * FROM players ORDER BY updated_at DESC LIMIT 100")]; conn.close()
            return self.send_json({"players": rows})
        if path.startswith("/api/players/") and path.endswith("/save"):
            player_id = path.split("/")[3]
            conn = db(); row = conn.execute("SELECT data, updated_at FROM saves WHERE player_id=?", (player_id,)).fetchone(); conn.close()
            if not row: return self.send_json({"save": None})
            return self.send_json({"save": json.loads(row["data"]), "updated_at": row["updated_at"]})
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        data = self.read_json(); now = int(time.time())
        if path == "/api/players":
            player_id = data.get("id") or str(uuid.uuid4())
            conn = db()
            conn.execute("INSERT INTO players(id,name,gender,job,level,title,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name, gender=excluded.gender, job=excluded.job, level=excluded.level, title=excluded.title, updated_at=excluded.updated_at",
                         (player_id, data.get("name","Aurel"), data.get("gender"), data.get("job","Novice"), int(data.get("level",1)), data.get("title"), now, now))
            conn.commit(); conn.close()
            return self.send_json({"ok": True, "player_id": player_id})
        if path.startswith("/api/players/") and path.endswith("/save"):
            player_id = path.split("/")[3]
            conn = db()
            conn.execute("INSERT INTO saves(player_id,data,updated_at) VALUES(?,?,?) ON CONFLICT(player_id) DO UPDATE SET data=excluded.data, updated_at=excluded.updated_at",
                         (player_id, json.dumps(data, ensure_ascii=False), now))
            conn.commit(); conn.close()
            return self.send_json({"ok": True, "saved_at": now})
        if path == "/api/gacha":
            log_id = str(uuid.uuid4())
            conn = db(); conn.execute("INSERT INTO gacha_log VALUES(?,?,?,?,?)", (log_id, data.get("player_id"), data.get("pool"), json.dumps(data.get("result"), ensure_ascii=False), now)); conn.commit(); conn.close()
            return self.send_json({"ok": True, "id": log_id})
        return self.send_json({"error": "not found"}, 404)

    do_PUT = do_POST

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "8000"))
    print(f"Lumara online at http://0.0.0.0:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
