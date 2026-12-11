# HOMOLOGACAO V11 - CRYPTOGRAPHIC CLAIM BINDING
# Data: 2026-12-11
# Regra: NO CANONICAL BINDING -> NO VERIFIED
# Regra mantida: IDENTITY != INTEGRITY != SEMANTIC TRUTH

## O QUE MUDOU vs V10
- V10: hash de string concatenada "id|valor|descricao|status|hora"
- V11: hash de JSON canonicalizado RFC 8785 (JCS)
- V11: requirements.txt declara rfc8785, cryptography, ecdsa

## TESTE V11-1 - Canonicalizacao
- Entrada A: {"id":1,"valor":500,"status":"aprovado"}
- Entrada B: {"status":"aprovado","valor":500,"id":1}
- Saida: ambas -> b'{"id":1,"status":"aprovado","valor":500}'
- Resultado: IGUAL? True - PASS

## TESTE V11-2 - Verificacao Canonical
- Comando: verificar_canonical(1)
- Canonical: {"descricao":"teste v6 sqlite","hora":"2026-12-11T01:48:24","id":1,"status":"APROVADA","valor":500}
- Hash: feeea12c68e1514f3a3eaff6800b8c92fd5d87f1fde187a169fe157c46038931
- Claim V10: XA-1-B55A3BA547F9
- Claim V11: XA-1-FEEEA12C68E1
- Status: CANONICAL_OK - PASS

## LIMITACOES
- V11 ainda nao assina com Ed25519 (proximo passo)
- V11 nao faz Merkle / OTS ainda
- Homologacao E3-E20 do Trust NAO transfere

## ARQUIVOS V11
- ponte_v10.py (+ canonical_bind + verificar_canonical)
- requirements.txt (+ rfc8785, cryptography, ecdsa)
- HOMOLOGACAO_V11.md

## CONCLUSAO
V11 HOMOLOGADA - Claim agora vincula transacao canonicalizada.
