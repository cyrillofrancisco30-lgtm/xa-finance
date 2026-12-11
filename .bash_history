clear
git status
ls -la protegido
cat keys/key-e6-02.json
git diff keys/key-e6-01.json
rm protegido
git add keys/key-e6-01.json keys/key-e6-02.json
git commit -m "Rotate E6: revoke key-e6-01, activate key-e6-02"
git push
""" api_client_executor.py — v1.1
IMPLEMENTATION CANDIDATE — READY FOR INTEGRATION TESTING
Fixes v1.1: SSRF block + TLS por hostname + limite de body / sem redirect
"""
import hashlib
import http.client
import ipaddress
import json
import socket
import ssl
from urllib.parse import urlsplit
try:
except ImportError:
MAX_BODY_BYTES = 1_048_576  # 1MB
class JCSValidationError(ValueError):
class TransportError(Exception):
def _reject_constants(text: str):
def _parse_no_dupes(text: str):
def canonicalize_jcs_from_text(text: str) -> bytes:
def hash_canonical_json_text(text: str) -> dict:
def validate_url(url: str):
""" api_client_executor.py — v1.1
IMPLEMENTATION CANDIDATE — READY FOR INTEGRATION TESTING
Fixes v1.1: SSRF block + TLS por hostname + limite de body / sem redirect
"""
import hashlib
import http.client
import ipaddress
import json
import socket
import ssl
from urllib.parse import urlsplit
try:
except ImportError:
MAX_BODY_BYTES = 1_048_576  # 1MB
class JCSValidationError(ValueError):
class TransportError(Exception):
def _reject_constants(text: str):
def _parse_no_dupes(text: str):
def canonicalize_jcs_from_text(text: str) -> bytes:
def hash_canonical_json_text(text: str) -> dict:
def validate_url(url: str):
def _default_resolver(host, port):
class ApiClientExecutor:
cd ~/xa-trust-verifier
nano api_client_executor.py
rm api_client_executor.py
nano api_client_executor.py
python3 -m py_compile api_client_executor.py && echo OK
pip install rfc8785
python3 -c "from api_client_executor import hash_canonical_json_text; print(hash_canonical_json_text('{\"b\":1,\"a\":2}'))"
# XA Trust — Verificador de Confiança
Um recibo só é VÁLIDO se passar em TUDO junto: assinatura + vigência + não revogado na emissão + claim de governança.
Construído do zero no Termux, E1 até E10, tudo com teste FAIL -> PASS.
## Ciclo completo
| Etapa | O que prova |
| --- | --- |
| E1 | Identidade |
| E2 | Assinatura |
| E3 | Vigência |
| E4 | Revogação |
| E5 | Governança (`xa-trust-v1`) |
| E6 | Política |
| E7 | Auditoria |
| E8 | Revogação no tempo |
| E9 | Rotação sem quebrar o passado |
| E10 | Ponta a ponta: emitir -> verificar -> revogar -> rodar -> antigo ainda vale |
## Regra de ouro
- Recibo antigo, emitido antes da revogação/rotação, **continua válido** (história preservada).
- Recibo novo, emitido com chave antiga ou revogada, **rejeita**.
## Como rodar
```bash
python3 e10_all_in_one.py



git clone https://github.com/cyrillofrancisco30-lgtm/xa-trust-verifier.git
cd xa-trust-verifier
pip install -r requirements.txt
python3 e10_all_in_one.py

+C
+c
