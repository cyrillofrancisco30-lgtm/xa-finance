import json, sqlite3, os, hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

DB = "transacoes.db"
CHAVE = os.environ.get("XA_KEY", "xa-123")
PORT = int(os.environ.get("PORT", 8000))

def init_db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS transacoes (id INTEGER PRIMARY KEY AUTOINCREMENT, valor REAL, descricao TEXT, status TEXT, hora TEXT, original_id INTEGER, claim_id TEXT)")
    try:
        con.execute("ALTER TABLE transacoes ADD COLUMN claim_id TEXT")
    except: pass
    con.commit(); con.close()

def salvar(valor, descricao, status, hora, original_id=None):
    con = sqlite3.connect(DB)
    cur = con.execute("INSERT INTO transacoes (valor, descricao, status, hora, original_id) VALUES (?,?,?,?,?)", (valor, descricao, status, hora, original_id))
    con.execute("ALTER TABLE transacoes ADD COLUMN claim_id TEXT") if False else None
    con.commit(); idn = cur.lastrowid
    claim = hashlib.sha256(f"{idn}-{valor}-{descricao}-{hora}".encode()).hexdigest()[:12]
    con.execute("UPDATE transacoes SET claim_id=? WHERE id=?", (claim, idn))
    con.commit(); con.close(); return idn

def listar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM transacoes ORDER BY id DESC").fetchall()
    con.close()
    return [dict(r) for r in rows]

def solicitar_claim(transaction_id, hash_tx):
    return {"claim_id": f"claim-{transaction_id}-{hash_tx[:8]}", "status": "PENDENTE_TRUST"}

def buscar(idn):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    r = con.execute("SELECT * FROM transacoes WHERE id=?", (idn,)).fetchone()
    con.close()
    return dict(r) if r else None

init_db()

HTML = """<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>XA V20</title><style>body{font-family:sans-serif;max-width:600px;margin:20px auto;padding:10px}input,button{padding:10px;margin:5px 0;width:100%}button{background:#111;color:#fff;border:0;border-radius:8px}.card{border:1px solid #ddd;padding:10px;margin:8px 0;border-radius:10px}.neg{color:red}.ok{color:green}.box{background:#f5f5f5;padding:12px;border-radius:10px}</style></head><body><h1>XA FINANCE V20</h1><div class='box'><b>Bruto aprovado:</b> <span id='bruto'></span><br><b>Estornado:</b> <span id='est'></span><br><b>Saldo liquido:</b> <span id='liq'></span></div><input id='v' type='number' placeholder='Valor'><input id='d' placeholder='Descricao'><button onclick='enviar()'>Enviar</button><h2>Extrato</h2><div id='lista'></div><script>
const K='xa-123';
async function carregar(){let r=await fetch('/transacoes',{headers:{'X-API-KEY':K}});let j=await r.json();document.getElementById('bruto').innerText='R$ '+j.total_bruto_aprovado;document.getElementById('est').innerText='R$ '+j.total_estornado;document.getElementById('liq').innerText='R$ '+j.saldo_liquido;document.getElementById('lista').innerHTML=j.transacoes.map(t=>`<div class='card'><b>#${t.id}</b> ${t.descricao} - R$ ${t.valor} - <span class='${t.status=='APROVADA'?'ok':'neg'}'>${t.status}</span><br><small>${t.hora} ${t.original_id?'| estorno de #'+t.original_id:''}<br><small>Claim: ${t.claim_id || 'sem-claim'}</small></small><br>${t.status=='APROVADA'?`<button onclick='estornar(${t.id})'>Estornar</button>`:''}</div>`).join('');}
async function enviar(){let v=parseFloat(document.getElementById('v').value);let d=document.getElementById('d').value;await fetch('/transacao',{method:'POST',headers:{'Content-Type':'application/json','X-API-KEY':K},body:JSON.stringify({valor:v,descricao:d})});carregar();}
async function estornar(id){await fetch('/estorno',{method:'POST',headers:{'Content-Type':'application/json','X-API-KEY':K},body:JSON.stringify({id:id})});carregar();}
carregar();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def auth(self):
        if self.headers.get("X-API-KEY") == CHAVE:
            return True
        import base64
        a = self.headers.get("Authorization","")
        if a.startswith("Basic "):
            try:
                u = base64.b64decode(a[6:]).decode()
                if ":" in u and u.split(":",1)[1] == CHAVE:
                    return True
            except: pass
        return False
    def pede_senha(self):
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="XA-FINANCE"')
        self.end_headers()
        self.wfile.write(b"Senha necessaria")
    def do_GET(self):
        if not self.auth(): self.pede_senha(); return
        p = urlparse(self.path).path
        if p == "/":
            b = HTML.encode(); self.send_response(200); self.send_header("Content-Type","text/html"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
        elif p == "/health": self.send_json({"status":"ok","versao":"v20-ponte"})
        elif p == "/transacoes":
            if not self.auth(): self.send_json({"erro":"NAO AUTORIZADO"},401); return
            txs = listar()
            bruto = sum(t["valor"] for t in txs if t["status"]=="APROVADA")
            est = sum(abs(t["valor"]) for t in txs if t["status"]=="ESTORNADA")
            liquido = bruto - est
            self.send_json({"total": len(txs), "total_bruto_aprovado": bruto, "total_estornado": est, "saldo_liquido": liquido, "total_aprovado": bruto, "transacoes": txs})
        else: self.send_json({"erro":"nao encontrado"},404)
    def do_POST(self):
        from datetime import datetime
        p = urlparse(self.path).path
        if p not in ("/transacao","/estorno"): self.send_json({"erro":"nao encontrado"},404); return
        if not self.auth(): self.send_json({"erro":"NAO AUTORIZADO"},401); return
        try: dado = json.loads(self.rfile.read(int(self.headers.get("Content-Length",0) or 0)).decode() or "{}")
        except: dado = {}
        hora = datetime.now().isoformat(timespec="seconds")
        if p == "/transacao":
            valor = dado.get("valor",0); desc = dado.get("descricao","")
            status = "APROVADA" if valor <= 1000 else "NEGADA"
            idn = salvar(valor, desc, status, hora)
            self.send_json({"id":idn,"status":status,"valor":valor,"descricao":desc,"hora":hora}, 200 if status=="APROVADA" else 400)
        else:
            orig = buscar(dado.get("id",0))
            if not orig: self.send_json({"erro":"transacao nao encontrada"},404); return
            if orig["status"] != "APROVADA": self.send_json({"erro":"so da pra estornar APROVADA"},400); return
            ja = listar()
            if any(x.get("original_id")==orig["id"] for x in ja):
                self.send_json({"erro":"ja estornada"},400); return
            idn = salvar(-orig["valor"], f"ESTORNO de #{orig['id']} - {orig['descricao']}", "ESTORNADA", hora, orig["id"])
            self.send_json({"id":idn,"status":"ESTORNADA","original_id":orig["id"],"valor":-orig["valor"]},200)

print(f"XA V18 na porta {PORT}")
HTTPServer(("0.0.0.0", PORT), H).serve_forever()
