t=open('verifier_independente.py').read()
old="        a=bytes.fromhex(sib)+bytes.fromhex(cur) if pos in ('left','esquerda') else bytes.fromhex(cur)+bytes.fromhex(sib)\n        cur=hashlib.sha256(a).hexdigest()"
new="        s=(sib+cur) if pos in ('left','esquerda') else (cur+sib)\n        cur=hashlib.sha256(s.encode()).hexdigest()"
t=t.replace(old,new)
open('verifier_independente.py','w').write(t)
print('fix2 OK')
