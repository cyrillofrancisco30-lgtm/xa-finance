import streamlit as st
import requests, hashlib, os, json

st.set_page_config(page_title="ALPHA x XA-TRUST", layout="centered")
st.title("ALPHA OMEGA x XA-TRUST-VERIFIER")

XA_URL = os.environ.get("XA_URL", "http://localhost:8000")
XA_KEY = os.environ.get("XA_KEY", "xa-123")

# 1. Tenta usar seu verifier se existir
try:
    import xa_trust_verifier as verifier
    TEM_VERIFIER = True
except:
    try:
        import verifier as verifier
        TEM_VERIFIER = True
    except:
        TEM_VERIFIER = False
        verifier = None

def calc_claim(t):
    # Mesmo calculo do salvar() do main.py V18
    s = f"{t['id']}-{t['valor']}-{t['descricao']}-{t['hora']}"
    return hashlib.sha256(s.encode()).hexdigest()[:12]

def verificar(t):
    # Se tem o verifier oficial, usa ele
    if TEM_VERIFIER and hasattr(verifier, "verificar"):
        try:
            return verifier.verificar(t)
        except:
            pass
    if TEM_VERIFIER and hasattr(verifier, "verify"):
        try:
            return verifier.verify(t)
        except:
            pass
    # Fallback: cruzamento direto
    return calc_claim(t) == t.get("claim_id")

st.caption(f"XA_URL: {XA_URL} | Verifier: {'ON - xa-trust-verifier' if TEM_VERIFIER else 'OFF - fallback interno'}")

if st.button("Verificar tudo agora"):
    try:
        r = requests.get(f"{XA_URL}/transacoes", headers={"X-API-KEY": XA_KEY}, timeout=5)
        j = r.json()
        st.metric("Bruto Aprovado", f"R$ {j['total_bruto_aprovado']}")
        st.metric("Estornado", f"R$ {j['total_estornado']}")
        st.metric("Saldo Liquido", f"R$ {j['saldo_liquido']}")

        ok = 0
        falsos = 0
        for t in j["transacoes"]:
            v = verificar(t)
            if v: ok += 1
            else: falsos += 1
            status = "✅ VERIFICADO" if v else "❌ FALSIFICADO / CLAIM DIVERGENTE"
            with st.expander(f"#{t['id']} {t['descricao']} - R$ {t['valor']} - {status}"):
                st.write(f"**Status:** {t['status']}")
                st.write(f"**Hora:** {t['hora']}")
                st.write(f"**Claim no banco:** `{t.get('claim_id')}`")
                st.write(f"**Claim recalculado:** `{calc_claim(t)}`")
                st.write(f"**Original ID:** {t.get('original_id')}")
                st.json(t)

        st.success(f"Verificados: {ok} | Divergentes: {falsos}")
    except Exception as e:
        st.error(f"Nao consegui conectar no XA: {e}")
        st.info("Rode em outro terminal: python3 main.py")

st.divider()
st.subheader("Verificar 1 claim manual")
cid = st.text_input("ID da transacao")
if st.button("Verificar ID"):
    try:
        r = requests.get(f"{XA_URL}/transacoes", headers={"X-API-KEY": XA_KEY}, timeout=5)
        txs = r.json()["transacoes"]
        t = next((x for x in txs if str(x["id"]) == str(cid)), None)
        if not t:
            st.warning("Nao achei esse ID")
        else:
            st.write(f"Claim banco: `{t.get('claim_id')}`")
            st.write(f"Claim calc: `{calc_claim(t)}`")
            st.success("VERIFICADO") if verificar(t) else st.error("FALSIFICADO")
    except Exception as e:
        st.error(str(e))
