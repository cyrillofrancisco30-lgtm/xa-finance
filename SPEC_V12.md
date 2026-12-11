# SPEC V12 - ASSINATURA Ed25519
# XA FINANCE + XA TRUST
# Data: 2026-12-11
# Status: ESPECIFICACAO - sem codigo ainda

## OBJETIVO
Provar autenticidade, nao so integridade.
V11 provou: bytes nao foram alterados (hash canonical).
V12 vai provar: quem assinou foi quem diz que assinou.

## REGRAS
1. NO CANONICAL BINDING -> NO VERIFIED (V11 mantida)
2. INVALID SIGNATURE -> NO VERIFIED (V12 nova)
3. IDENTITY != INTEGRITY != SEMANTIC TRUTH (sempre)

## FLUXO V12
1. Canonicalizar transacao com RFC 8785 -> bytes canonical
2. Assinar bytes canonical com chave privada Ed25519 -> assinatura
3. Publicar: claim + canonical + assinatura + chave_publica
4. Verificar: usando SOMENTE chave publica + bytes canonical
5. Chave privada NUNCA sai do Termux, NUNCA vai pro GitHub

## ARQUIVOS
- ponte_v10.py: + assinar_canonical() + verificar_assinatura()
- NOVO: chave_privada.pem -> FORA DO GIT, em ~/.xa-trust-keys/
- NOVO: chave_publica.pem -> PODE ir pro Git (e publica)
- HOMOLOGACAO_V12.md

## TESTES O

