import pathlib
p = pathlib.Path("main.py")
t = p.read_text()
# 1. init_db cria coluna claim_id se não existir
t = t.replace(
  'con.execute("CREATE TABLE IF NOT EXISTS transacoes (id INTEGER PRIMARY KEY AUTOINCREMENT, valor REAL, descricao TEXT, status TEXT, hora TEXT, original_id INTEGER)")',
  'con.execute("CREATE TABLE IF NOT EXISTS transacoes (id INTEGER PRIMARY KEY AUTOINCREMENT, valor REAL, descricao TEXT, status TEXT, hora TEXT, original_id INTEGER, claim_id TEXT)")\n    try:\n        con.execute("ALTER TABLE transacoes ADD COLUMN claim_id TEXT")\n    except: pass'
)
# 2. salvar gera claim = hash
old = 'con.commit(); idn = cur.lastrowid; con.close(); return idn'
new = 'con.commit(); idn = cur.lastrowid\n    claim = hashlib.sha256(f"{idn}-{valor}-{descricao}-{hora}".encode()).hexdigest()[:12]\n    con.execute("UPDATE transacoes SET claim_id=? WHERE id=?", (claim, idn))\n    con.commit(); con.close(); return idn'
t = t.replace(old, new)
p.write_text(t)
print("fix claim aplicado")
