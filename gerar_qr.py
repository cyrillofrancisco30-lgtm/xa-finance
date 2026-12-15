import hashlib, os, qrcode
REPO = "https://github.com/cyrillofrancisco30-lgtm/xa-trust-verifier"
for nome in os.listdir("."):
    if not nome.endswith((".md", ".txt")):
        continue
    if nome.startswith("CARTORIO"):
        continue
    with open(nome, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    texto = f"{REPO}\nArquivo: {nome}\nSHA-256: {h}\nVerificar: opentimestamps.org"
    img = qrcode.make(texto)
    saida = nome + ".qr.png"
    img.save(saida)
    print(f"QR gerado: {saida} - {h[:12]}")
print("FIM - todos QR gerados")
