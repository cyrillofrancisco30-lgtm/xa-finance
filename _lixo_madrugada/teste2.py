import requests
URL = "https://xafinance.com.br"
rotas = ["/", "/login", "/upload", "/assinatura", "/verificar", "/api/health"]
print("--- TESTE XT9 ---")
for r in rotas:
    try:
        resp = requests.get(URL + r, timeout=10)
        print(f"{r} -> {resp.status_code} {'OK' if resp.status_code in [200,301,302] else 'FALHOU'}")
    except Exception as e:
        print(f"{r} -> ERRO: {e}")
print("Fim do teste")
