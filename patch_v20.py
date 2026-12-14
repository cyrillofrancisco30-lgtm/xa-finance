import pathlib
p = pathlib.Path("main.py")
t = p.read_text()
t = t.replace("XA FINANCE V19", "XA FINANCE V20")
t = t.replace("<title>XA V19</title>", "<title>XA V20</title>")
t = t.replace('"versao":"v19-claim"', '"versao":"v20-ponte"')
# trava estorno duplo: se já tem estorno dessa original, bloqueia
old = 'if orig["status"] != "APROVADA": self.send_json({"erro":"so da pra estornar APROVADA"},400); return'
new = '''if orig["status"] != "APROVADA": self.send_json({"erro":"so da pra estornar APROVADA"},400); return
            ja = listar()
            if any(x.get("original_id")==orig["id"] for x in ja):
                self.send_json({"erro":"ja estornada"},400); return'''
t = t.replace(old, new)
# funcao ponte V10 - Finance só pede claim, nunca gera chave
t = t.replace("def buscar(idn):", "def solicitar_claim(transaction_id, hash_tx):\n    return {\"claim_id\": f\"claim-{transaction_id}-{hash_tx[:8]}\", \"status\": \"PENDENTE_TRUST\"}\n\ndef buscar(idn):")
p.write_text(t)
print("V20 aplicada - estorno duplo travado + ponte V10")
