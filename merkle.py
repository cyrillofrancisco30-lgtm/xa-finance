import hashlib
def merkle_root(hashes):
    if not hashes:
        return hashlib.sha256(b"").hexdigest()
    cur = hashes[:]
    while len(cur) > 1:
        nxt = []
        for i in range(0, len(cur), 2):
            a = cur[i]
            b = cur[i+1] if i+1 < len(cur) else a
            nxt.append(hashlib.sha256((a+b).encode()).hexdigest())
        cur = nxt
    return cur[0]
def merkle_proof(hashes, idx):
    proof = []
    cur = hashes[:]
    i = idx
    while len(cur) > 1:
        nxt = []
        for j in range(0, len(cur), 2):
            a = cur[j]
            b = cur[j+1] if j+1 < len(cur) else a
            nxt.append(hashlib.sha256((a+b).encode()).hexdigest())
            if j == i or j+1 == i:
                proof.append(b if j == i else a)
        i //= 2
        cur = nxt
    return proof
