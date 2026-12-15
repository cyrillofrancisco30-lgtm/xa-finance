import json, hashlib, urllib.request, os
from http.server import BaseHTTPRequestHandler, HTTPServer
XA_URL = "http://localhost:8000"
XA_KEY = os.environ.get("XA_KEY", "xa-123")
def calc(t):
    v = t['valor']
    vals = [str(v)]
    try:
        if float(v) == int(float(v)):
            vals.append(str(int(float(v))))
    except:
        pass
    vals.append(f"{float(v):.2f}")
    for vv in vals:
        s = f"{t['id']}-{vv}-{t['descricao']}-{t['hora']}"
        h = hashlib.sha256(s.encode()).hexdigest()[:12]
        if h == t.get('claim_id'):
            return h
    s = f"{t['id']}-{t['valor']}-{t['descricao']}-{t['hora']}"
    return hashlib.sha256(s.encode()).hexdigest()[:12]
def get_tx():
    req = urllib.request.Request(XA_URL + "/transacoes", headers={"X-API-KEY": XA_KEY})
    return json.loads(urllib.request.urlopen(req, timeout=5).read())
class H(BaseHTTPRequestHandler):
    def log_message(self,*a):
        pass
    def do_GET(self):
        try:
            j = get_tx()
        except Exception as e:
            b = f"<h1>XA nao conectado</h1><p>{e}</p>".encode()
            self.send_response(200)
            self.send_header("Content-Type","text/html")
            self.send_header("Content-Length",str(len(b)))
            self.end_headers()
            self.wfile.write(b)
            return
        ok=0
        bad=0
        cards=""
        for t in j["transacoes"]:
            v = calc(t) == t.get("claim_id")
            if v:
                ok+=1
            else:
                bad+=1
            st = "VERIFICADO" if v else "FALSIFICADO"
            c1 = "<div style='border:1px solid #ddd;padding:10px;margin:8px 0'>"
            c2 = f"<b>#{t['id']}</b> {t['descricao']} - R$ {t['valor']} - <b>{st}</b><br>"
            c3 = f"<small>{t['hora']} | claim: {t.get('claim_id')} | calc: {calc(t)}</small></div>"
            cards += c1 + c2 + c3
        p1 = "<html><head><meta charset='utf-8'>"
        p1 += "<meta name='viewport' content='width=device-width'>"
        p1 += "<title>ALPHA x XA</title></head>"
        p1 += "<body style='font-family:sans-serif;max-width:600px;margin:20px auto;padding:10px'>"
        p1 += "<h1>ALPHA OMEGA x XA-TRUST-VERIFIER</h1>"
        p2 = "<div style='background:#f5f5f5;padding:12px'>"
        p2 += f"<b>Bruto:</b> {j['total_bruto_aprovado']}<br>"
        p2 += f"<b>Estornado:</b> {j['total_estornado']}<br>"
        p2 += f"<b>Liquido:</b> {j['saldo_liquido']}<br>"
        p2 += f"<b>Verificados:</b> {ok} | <b>Divergentes:</b> {bad}</div>"
        p2 += "<h2>Extrato Verificado</h2>"
        out = p1 + p2 + cards + "<br><a href='/'>Atualizar</a></body></html>"
        b = out.encode()
        self.send_response(200)
        self.send_header("Content-Type","text/html")
        self.send_header("Content-Length",str(len(b)))
        self.end_headers()
        self.wfile.write(b)
print("ALPHA SIMPLES na porta 8501")
HTTPServer(("0.0.0.0",8501),H).serve_forever()
