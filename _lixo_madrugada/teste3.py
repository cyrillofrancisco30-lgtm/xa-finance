import os
import requests

URL = "https://api.github.com/repos/cyrillofrancisco30-lgtm/Xa-Finance-AI-"
TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {
    "User-Agent": "xa-finance-api-check/1.0",
    "Accept": "application/vnd.github+json",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

print("--- TESTE XA FINANCE API ---")
try:
    r = requests.get(URL, headers=HEADERS, timeout=10)
    print(f"Status: {r.status_code}")
    print(f"RateLimit-Remaining: {r.headers.get('X-RateLimit-Remaining')}")
    j = r.json()

    if r.ok:
        print(f"Nome: {j.get('full_name')}")
        print(f"Descricao: {j.get('description')}")
        print(f"Privado: {j.get('private')}")
        print(f"Branch: {j.get('default_branch')}")
        print("API RESPONDEU OK!")
    else:
        print(f"Resposta nao-OK da API: {j.get('message')}")
except Exception as e:
    print(f"ERRO: {e}")

print("Fim do teste")
