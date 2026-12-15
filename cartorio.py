import hashlib, json, os, sys
from datetime import datetime, date
from pathlib import Path
from merkle import merkle_root, merkle_proof
BASE = Path("cartorio_dados")
BASE.mkdir(exist_ok=True)
(BASE/"recibos").mkdir(exist_ok=True)
(BASE/"relatorios").mkdir(exist_ok=True)
DB = BASE/"registros.json"
GENESIS = hashlib.sha256(b"XA-TRUST-CARTORIO-GENESIS").hexdigest()
def load():
    if not DB.exists():
        return []
    return json.loads(DB.read_text())
def save(regs):
    DB.write_text(json.dumps(regs, indent=2, ensure_ascii=False))
def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(8192), b""):
            h.update(b)
    return h.hexdigest()
def next_proto(regs, hoje):
    nums = [int(r["protocolo"].split("-")[-1]) for r in regs if r["protocolo"].startswith(f"XA-{hoje}")]
    return max(nums, default=0) + 1
def registrar():
    arq, tipo = sys.argv[2], sys.argv[3].upper()
    if not os.path.exists(arq):
        print("ARQUIVO NAO ENCONTRADO!")
        return
    regs = load()
    h = sha_file(arq)
    if any(r["hash"] == h for r in regs):
        print("JA REGISTRADO!")
        return
    hoje = date.today().strftime("%Y%m%d")
    proto = f"XA-{hoje}-{next_proto(regs, hoje):03d}"
    prev = regs[-1]["hash_registro"] if regs else GENESIS
    rec = {"protocolo": proto, "arquivo": arq, "tipo": tipo, "hash": h, "data": datetime.now().isoformat(), "prev_hash": prev}
    rec["hash_registro"] = hashlib.sha256((prev + h + proto).encode()).hexdigest()
    regs.append(rec)
    save(regs)
    recibo = {**rec, "merkle_proof": merkle_proof([r["hash"] for r in regs], len(regs)-1)}
    (BASE/"recibos"/f"{proto}.json").write_text(json.dumps(recibo, indent=2))
    print(f"\nREGISTRADO! {proto}\nHash: {h}\nRecibo: cartorio_dados/recibos/{proto}.json")
def verificar():
    arq = sys.argv[2]
    h = sha_file(arq)
    regs = load()
    prev = GENESIS
    for r in regs:
        exp = hashlib.sha256((prev + r["hash"] + r["protocolo"]).encode()).hexdigest()
        if exp != r.get("hash_registro"):
            print("ALERTA: CADEIA QUEBRADA EM", r["protocolo"])
            return
        prev = r["hash_registro"]
    for r in regs:
        if r["hash"] == h:
            print(f"\nVERDADEIRO! {r['protocolo']} {r['tipo']}\nCadeia OK. Ninguem mexeu.")
            return
    print("NAO ENCONTRADO!")
def painel():
    regs = load()
    hoje = date.today().strftime("%Y%m%d")
    print(f"\n=== PAINEL DO CHEFE v1.0 ===\nTotal: {len(regs)}\nHoje: {len([r for r in regs if hoje in r['protocolo']])}")
    for r in regs[-5:]:
        print(f" - {r['protocolo']} {r['tipo']} {r['arquivo']}")
def fechar():
    regs = load()
    hoje = date.today().strftime("%Y%m%d")
    hoje_regs = [r for r in regs if hoje in r["protocolo"]]
    root = merkle_root([r["hash"] for r in hoje_regs])
    rel = {"data": hoje, "total": len(hoje_regs), "merkle_root": root, "protocolos": [r["protocolo"] for r in hoje_regs], "hash_relatorio": hashlib.sha256(root.encode()).hexdigest()}
    (BASE/"relatorios"/f"relatorio-{hoje}.json").write_text(json.dumps(rel, indent=2))
    print(f"\nDIA FECHADO! v1.0\nTotal: {len(hoje_regs)}\nMerkle: {root}\nRelatorio: cartorio_dados/relatorios/relatorio-{hoje}.json")
if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "registrar":
        registrar()
    elif cmd == "verificar":
        verificar()
    elif cmd == "painel":
        painel()
    elif cmd == "fechar-dia":
        fechar()
    else:
        print("Use: registrar|verificar|painel|fechar-dia")
