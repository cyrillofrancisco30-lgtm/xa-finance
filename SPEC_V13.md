# SPEC V13 - MERKLE + OTS (One-Time Signature / Timestamp)
# XA FINANCE + XA TRUST
# Data: 2026-12-11
# Status: ESPECIFICACAO - sem codigo ainda

## OBJETIVO
Provar que um lote de claims existe, esta ordenado e nao foi alterado,
sem precisar revelar todas as transacoes.
V12 provou: UMA transacao e autentica.
V13 vai provar: UM LOTE inteiro e integro e ordenado.

## REGRAS MANTIDAS
1. NO CANONICAL BINDING -> NO VERIFIED (V11)
2. INVALID SIGNATURE -> NO VERIFIED (V12)
3. NO MERKLE PROOF -> NO VERIFIED (V13 nova)
4. IDENTITY != INTEGRITY != SEMANTIC TRUTH (sempre)

## FLUXO V13
1. Canonicalizar cada transacao com RFC 8785 -> bytes canonical
2. Hash de cada canonical -> leaf = sha256(canon)
3. Montar Merkle Tree com leaves ordenadas por id
4. Root = hash final da arvore
5. Assinar Root com Ed25519 (chave V12) -> assinatura da raiz
6. Publicar: root + assinatura_root + lista de leaves
7. Verificar: recalcular root a partir de 1 leaf + proof, sem precisar de todas as txs
8. OTS: registrar root + timestamp (prova de existencia no tempo)

## ARQUIVOS
- ponte_v10.py: + merkle_root() + merkle_proof() + verificar_merkle()
- NOVO: merkle_root.json (root + assinatura + timestamp)
- HOMOLOGACAO_V13

