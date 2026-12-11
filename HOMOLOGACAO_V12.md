# HOMOLOGACAO V12 - ASSINATURA Ed25519
# Data: 2026-12-11
# Regra: INVALID SIGNATURE -> NO VERIFIED
# Regra mantida: IDENTITY != INTEGRITY != SEMANTIC TRUTH

## O QUE MUDOU vs V11
- V11: hash canonical prova integridade
- V12: assinatura Ed25519 prova autenticidade
- Assina SOMENTE bytes canonicalizados RFC 8785
- Verifica SOMENTE com chave publica

## TESTES
- T-V12-1 VALIDA: VERIFIED - PASS
- T-V12-2 VALOR ALTERADO: INVALID SIGNATURE - PASS
- T-V12-3 ASSINATURA ALTERADA: INVALID SIGNATURE - PASS
- T-V12-4 CHAVE ERRADA: INVALID SIGNATURE - PASS
- T-V12-5 SEM ASSINATURA: INVALID SIGNATURE - PASS
- T-V12-6 SO COM PUBLICA: VERIFIED - PASS

## ARQUIVOS
- ponte_v10.py (+ assinar_canonical + verificar_assinatura)
- chave_publica.pem (PUBLICA, pode ir pro Git)
- chave_privada.pem (PRIVADA, em ~/.xa-trust-keys/, NUNCA no Git)
- HOMOLOGACAO_V12.md

## CONCLUSAO
V12 HOMOLOGADA 6/6 - INVALID SIGNATURE -> NO VERIFIED
