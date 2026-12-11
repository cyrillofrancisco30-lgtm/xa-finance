# PONTE V10 - XA FINANCE + XA TRUST
# Integração sem misturar núcleos

## PRINCÍPIO
- XA-TRUST fica independente (governança)
- XA-FINANCE fica independente (gestão)
- V10 = só a PONTE entre eles

## FLUXO
TRANSAÇÃO -> CLAIM -> EVIDÊNCIA -> ASSINATURA -> VERIFICAÇÃO

1. Finance cria transação no SQLite
   - id, valor, tipo, data, usuário
   - status = PENDENTE / APROVADO

2. Finance pede claim ao Trust (NÃO copia código)
   - chama: gerar_claim_v3.py
   - entrada: transaction_id + hash da transação
   - saída: claim_id + claim.json

3. Trust devolve evidência
   - claim.json assinado
   - merkle.py gera prova
   - selo.py + gera_qr.py geram selo + QR

4. Finance salva só a referência
   - tabela transactions ganha 3 campos novos:
   - claim_id TEXT
   - selo_qr TEXT (caminho do SVG)
   - proof_url TEXT
   - NUNCA salva chave privada

5. Verificação independente
   - usuário clica no QR / selo no extrato
   - abre verificar_claim.py / verify_independent.py
   - resposta: VERIFIED / INVALID

## O QUE REUTILIZA (sem copiar)
- verificar_claim.py / v2 / v3
- gerar_claim_v3.py
- merkle.py
- verify_independent.py
- xa_trust.py
- xa-proof/

## O QUE ADAPTA (reescreve pra Finance)
- selo.py -> selo_transacao.py
- make_receipt.py -> recibo_transacao.py
- index.html / verificar.html -> aba "Verificar" no Finance

## O QUE FICA INDEPENDENTE (não mexe)
- e5 até e20 (homologação E3-E20)
- PROOF, HOMOLOGACAO, TERMO, EVIDENCIAS
- cartorio_dados/
- test_*.py, verify.sh

## REGRAS DE OURO
1. Finance NUNCA gera chave, só pede claim
2. Trust NUNCA toca no SQLite do Finance
3. Nenhuma chave privada no Git
4. server.log NUNCA sobe
5. Homologação E3-E20 NÃO transfere automaticamente
   - V10 precisa homologação própria da ponte

## PRÓXIMOS PASSOS
1. Adicionar 3 campos no SQLite do Finance
2. Criar funcao solicitar_claim(transaction_id)
3. Criar tela Verificar no extrato
4. Testar 1 transação real ponta a ponta
5. Homologar ponte V10
