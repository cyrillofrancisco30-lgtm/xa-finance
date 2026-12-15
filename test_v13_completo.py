from ponte_v10 import *
import copy
txs=[
 {"id":1,"valor":500,"descricao":"a","status":"APROVADA","hora":"2026-12-11T01:48:24"},
 {"id":2,"valor":300,"descricao":"b","status":"APROVADA","hora":"2026-12-11T01:49:00"},
 {"id":3,"valor":700,"descricao":"c","status":"APROVADA","hora":"2026-12-11T01:50:00"},
 {"id":4,"valor":100,"descricao":"d","status":"APROVADA","hora":"2026-12-11T01:51:00"},
]
r1=merkle_root(txs)["root"]
r2=merkle_root(txs)["root"]
print("T1", "PASS" if r1==r2 else "FAIL")
t2=copy.deepcopy(txs)
t2[0]["id"]=99
rt=merkle_root(t2)["root"]
print("T2", "PASS" if rt!=r1 else "FAIL")
