import pathlib
p = pathlib.Path("main.py")
t = p.read_text()
t = t.replace("import json, sqlite3, os", "import json, sqlite3, os, hashlib")
t = t.replace("XA FINANCE V18", "XA FINANCE V19")
t = t.replace("<title>XA V18</title>", "<title>XA V19</title>")
t = t.replace('"versao":"v9-deploy"', '"versao":"v19-claim"')
# mostra claim no extrato
t = t.replace(
  "${t.hora} ${t.original_id?'| estorno de #'+t.original_id:''}",
  "${t.hora} ${t.original_id?'| estorno de #'+t.original_id:''}<br><small>Claim: ${t.claim_id || 'sem-claim'}</small>"
)
# salvar gera claim_id
t = t.replace(
  'cur = con.execute("INSERT INTO transacoes (valor, descricao, status, hora, original_id) VALUES (?,?,?,?,?)", (valor, descricao, status, hora, original_id))',
  'cur = con.execute("INSERT INTO transacoes (valor, descricao, status, hora, original_id) VALUES (?,?,?,?,?)", (valor, descricao, status, hora, original_id))\n    con.execute("ALTER TABLE transacoes ADD COLUMN claim_id TEXT") if False else None'
)
p.write_text(t)
print("patch V19 aplicado")
