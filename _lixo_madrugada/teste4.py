import requests
BASE = "https://api.github.com/repos/cyrillofrancisco30-lgtm/Xa-Finance-AI-"
H = {"User-Agent": "xa-finance-api-check/1.0", "Accept": "application/vnd.github+json"}
print("--- XA FINANCE API - DETALHES ---")
r = requests.get(BASE, headers=H, timeout=10)
j = r.json()
print(f"Atualizado em: {j.get('updated_at')}")
print(f"Criado em: {j.get('created_at')}")
print(f"Stars: {j.get('stargazers_count')} | Forks: {j.get('forks_count')}")
print("\n--- ULTIMOS 3 COMMITS ---")
r2 = requests.get(BASE + "/commits?per_page=3", headers=H, timeout=10)
for c in r2.json():
    print(f"- {c['commit']['message'][:60]} | {c['commit']['author']['date']}")
print("\n--- ARQUIVOS NA RAIZ ---")
r3 = requests.get(BASE + "/contents/", headers=H, timeout=10)
for f in r3.json():
    print(f"- {f['name']} ({f['type']})")
print("\nFim do teste")
