from ponte_v10 import merkle_root, merkle_proof, assinar_canonical, carregar_chaves
from verifier_independente import verify_end_to_end
from cryptography.hazmat.primitives import serialization
txs=[{'id':1,'valor':500},{'id':2,'valor':300}]
tx=txs[0]
root=merkle_root(txs)['root']
pr=merkle_proof(txs,0)['proof']
s=assinar_canonical(tx)
_,pub=carregar_chaves()
pem=pub.public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo).decode()
print('T1',verify_end_to_end(tx,s['hash'],s['assinatura_b64'],pem,pr,root,True))
tx2=dict(tx);tx2['valor']=999
print('T2',verify_end_to_end(tx2,s['hash'],s['assinatura_b64'],pem,pr,root,True))
print('T3',verify_end_to_end(tx,s['hash'],s['assinatura_b64'][:-4]+'AAAA',pem,pr,root,True))
pr_bad=[{'hash':'00'*32,'lado':'right'}]
print('T4',verify_end_to_end(tx,s['hash'],s['assinatura_b64'],pem,pr_bad,root,True))
print('T5',verify_end_to_end(tx,s['hash'],s['assinatura_b64'],pem,pr,root,False))
