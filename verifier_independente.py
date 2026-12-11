# V14 - VERIFICADOR INDEPENDENTE
# NAO importa ponte_v10.py
# Refaz tudo do zero
import hashlib
import json
def canonical(o):
    return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha256_hex(b):
    return hashlib.sha256(b).hexdigest()
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
def verify_hash(tx,hash_esp):
    h=sha256_hex(canonical(tx))
    return h==hash_esp
def verify_sig(tx,sig_b64,pem):
    try:
        pk=serialization.load_pem_public_key(pem.encode())
        pk.verify(base64.b64decode(sig_b64),canonical(tx))
        return True
    except Exception:
        return False
def verify_merkle(tx,proof,root):
    cur=sha256_hex(canonical(tx))
    for p in proof:
        sib=p['hash'] if isinstance(p,dict) else p
        pos=p.get('lado',p.get('position','right')) if isinstance(p,dict) else 'right'
        s=(sib+cur) if pos in ('left','esquerda') else (cur+sib)
        cur=hashlib.sha256(s.encode()).hexdigest()
    return cur==root
def verify_end_to_end(tx,hash_esp,sig,pem,proof,root,ots_ok):
    if not verify_hash(tx,hash_esp):
        return {'status':'REJECTED','reason':'HASH_MISMATCH'}
    if not verify_sig(tx,sig,pem):
        return {'status':'REJECTED','reason':'BAD_SIGNATURE'}
    if not verify_merkle(tx,proof,root):
        return {'status':'REJECTED','reason':'BAD_MERKLE'}
    if not ots_ok:
        return {'status':'REJECTED','reason':'NO_OTS'}
    return {'status':'VERIFIED','reason':'ALL_OK'}
