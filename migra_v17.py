import sqlite3
c=sqlite3.connect('transacoes.db')
cols=[r[1] for r in c.execute("PRAGMA table_info(transacoes)")]
print('antes',cols)
for col in ['claim_id','selo_qr','proof_url']:
    if col not in cols:
        c.execute(f'ALTER TABLE transacoes ADD COLUMN {col} TEXT')
        print('add',col)
c.commit()
cols2=[r[1] for r in c.execute("PRAGMA table_info(transacoes)")]
print('depois',cols2)
