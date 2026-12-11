# PONTE V10 - Finance -> Trust (sem misturar)
import sqlite3, hashlib, json, datetime

DB = "transacoes.db"

def solicitar_claim(transacao_id):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM transacoes WHERE id=?", (transacao_id,)).fetchone()
    if not row:
        print(f"Transacao {transacao_id} nao encontrada")
        return None
    # Hash da transacao = evidencia
    payload = f"{row['id']}|{row['valor']}|{row['descricao']}|{row['status']}|{row['hora']}"
    h = hashlib.sha256(payload.encode()).hexdigest()
    claim_id = f"XA-{row['id']}-{h[:12].upper()}"
    proof_url = f"xa-trust-verifier/verify:{claim_id}"
    selo_qr = f"selo_{claim_id}.svg"
    con.execute("UPDATE transacoes SET claim_id=?, selo_qr=?, proof_url=? WHERE id=?",
                (claim_id, selo_qr, proof_url, transacao_id))
    con.commit()
    con.close()
    print(f"OK claim criado: {claim_id}")
    print(f"Hash: {h}")
    return claim_id

if __name__ == "__main__":
    import sys
    tid = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    solicitar_claim(tid)

def verificar_claim(transacao_id):
    """Verifica independentemente: IDENTITY + INTEGRITY"""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM transacoes WHERE id=?", (transacao_id,)).fetchone()
    con.close()

    # 1. IDENTITY - Existe transação? Existe claim?
    if not row:
        return {"status": "INVALID", "motivo": "Transacao nao encontrada", "id": transacao_id}
    if not row["claim_id"]:
        return {"status": "INVALID", "motivo": "Sem claim vinculado - transacao nao homologada", "id": transacao_id}

    # 2. INTEGRITY - Recalcula hash e compara com claim_id
    payload = f"{row['id']}|{row['valor']}|{row['descricao']}|{row['status']}|{row['hora']}"
    h = hashlib.sha256(payload.encode()).hexdigest()
    esperado = f"XA-{row['id']}-{h[:12].upper()}"

    if esperado != row["claim_id"]:
        return {
            "status": "INVALID",
            "motivo": "ADULTERADO - hash nao confere, transacao foi alterada apos claim",
            "id": transacao_id,
            "claim_salvo": row["claim_id"],
            "claim_esperado": esperado
        }

    # 3. SEMANTIC - Não é o Trust que decide valor, só integridade
    # Valor 500 pode ser semanticamente errado, mas integridade OK
    return {
        "status": "VERIFIED",
        "motivo": "Integridade OK - hash confere",
        "id": transacao_id,
        "claim_id": row["claim_id"],
        "hash": h,
        "nota": "VERIFIED = integridade, NAO = verdade semantica do valor"
    }
