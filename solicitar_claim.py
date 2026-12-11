import sqlite3, hashlib, json, time
def solicitar_claim(transaction_id):
    c=sqlite3.connect('transacoes.db')
    r=c.execute("SELECT id,valor,descricao,status FROM transacoes WHERE id=?", (transaction_id,)).fetchone()
    if not r:
        print('NAO ACHADA', transaction_id); return None
    payload=json.dumps({"id":r[0],"valor":r[1],"descricao":r[2],"status":r[3]}, sort_keys=True).encode()
    tx_hash=hashlib.sha256(payload).hexdigest()
    claim_id=f"claim-{transaction_id}-{tx_hash[:8]}"
    c.execute("UPDATE transacoes SET claim_id=? WHERE id=?", (claim_id, transaction_id))
    c.commit()
    print(f"OK tx={transaction_id} claim={claim_id} hash={tx_hash[:16]}...")
    return claim_id
if __name__=='__main__':
    import sys
    solicitar_claim(int(sys.argv[1]) if len(sys.argv)>1 else 1)
