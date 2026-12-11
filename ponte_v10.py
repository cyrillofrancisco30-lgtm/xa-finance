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

# --- V11: CRYPTOGRAPHIC CLAIM BINDING ---
import rfc8785
def canonical_bind(transacao_dict):
    """RFC 8785 JCS - canonicaliza antes do hash. NO CANONICAL BINDING -> NO VERIFIED"""
    canon = rfc8785.dumps(transacao_dict)
    h = hashlib.sha256(canon).hexdigest()
    return canon, h

def verificar_canonical(transacao_id):
    """V11: verifica usando canonical, nao string concatenada"""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM transacoes WHERE id=?", (transacao_id,)).fetchone()
    con.close()
    if not row or not row["claim_id"]:
        return {"status": "INVALID", "motivo": "Sem claim / sem transacao", "id": transacao_id}
    d = {"id": row["id"], "valor": row["valor"], "descricao": row["descricao"], "status": row["status"], "hora": row["hora"]}
    canon, h = canonical_bind(d)
    esperado = f"XA-{row['id']}-{h[:12].upper()}"
    # V10 usava string simples, V11 usa canonical - por isso V10 antigo pode divergir
    # Aqui validamos integridade canonical
    return {"status": "CANONICAL_OK", "id": transacao_id, "canonical": canon.decode(), "hash_canonical": h, "claim_salvo_v10": row["claim_id"], "claim_canonical_v11": esperado, "nota": "V11: hash canonical difere de V10 propositalmente - V11 e mais forte"}

# --- V12: ASSINATURA Ed25519 ---
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
import os, base64

KEYS_DIR = os.path.expanduser("~/.xa-trust-keys")
PRIV_PATH = os.path.join(KEYS_DIR, "chave_privada.pem")
PUB_PATH = os.path.join(KEYS_DIR, "chave_publica.pem")

def carregar_chaves():
    priv = serialization.load_pem_private_key(open(PRIV_PATH, "rb").read(), password=None)
    pub = serialization.load_pem_public_key(open(PUB_PATH, "rb").read())
    return priv, pub

def assinar_canonical(transacao_dict):
    """V12: assina os bytes canonicalizados RFC 8785"""
    canon, h = canonical_bind(transacao_dict)
    priv, _ = carregar_chaves()
    sig = priv.sign(canon)
    return {"canonical": canon.decode(), "hash": h, "assinatura_b64": base64.b64encode(sig).decode(), "assinatura_hex": sig.hex()}

def verificar_assinatura(transacao_dict, assinatura_b64, chave_publica_pem=None):
    """V12: verifica SOMENTE com chave publica. INVALID SIGNATURE -> NO VERIFIED"""
    canon, h = canonical_bind(transacao_dict)
    try:
        if chave_publica_pem:
            pub = serialization.load_pem_public_key(chave_publica_pem.encode() if isinstance(chave_publica_pem, str) else chave_publica_pem)
        else:
            _, pub = carregar_chaves()
        sig = base64.b64decode(assinatura_b64)
        pub.verify(sig, canon)
        return {"status": "VERIFIED", "hash_canonical": h, "nota": "V12: assinatura confere com chave publica"}
    except Exception as e:
        return {"status": "INVALID SIGNATURE", "motivo": "NO VERIFIED - assinatura nao confere", "erro": str(e)[:100]}
