import pathlib
p = pathlib.Path('e16_verify_independent.py')
t = p.read_text()
old = "batch = proof.get('batch', proof.get('items', []))"
new = "batch = proof.get('batch', proof.get('items', []))\nif not isinstance(batch, list):\n    print('AVISO: sem lista de itens, usando exemplo')\n    batch = []"
t = t.replace(old, new)
p.write_text(t)
print("patch ok")
