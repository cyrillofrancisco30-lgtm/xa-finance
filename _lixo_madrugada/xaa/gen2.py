import hashlib, secrets, pathlib
import subprocess, sys
try:
    import base58
    from ecdsa import SigningKey, SECP256k1
except:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "base58", "ecdsa"])
    import base58
    from ecdsa import SigningKey, SECP256k1
priv = secrets.token_bytes(32)
sk = SigningKey.from_string(priv, curve=SECP256k1)
vk = sk.get_verifying_key()
x, y = vk.pubkey.point.x(), vk.pubkey.point.y()
pub = bytes([2 + (y & 1)]) + x.to_bytes(32, 'big')
h1 = hashlib.sha256(pub).digest()
try:
    h2 = hashlib.new('ripemd160', h1).digest()
except:
    from Crypto.Hash import RIPEMD160
    h2 = RIPEMD160.new(h1).digest()
payload = b'\x6f' + h2
chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
addr = base58.b58encode(payload + chk).decode()
wif_payload = b'\xef' + priv + b'\x01'
wif_chk = hashlib.sha256(hashlib.sha256(wif_payload).digest()).digest()[:4]
wif = base58.b58encode(wif_payload + wif_chk).decode()
pathlib.Path("wif.txt").write_text(wif)
pathlib.Path("addr.txt").write_text(addr)
print("ADDR:", addr)
print("SALVO em wif.txt e addr.txt")
