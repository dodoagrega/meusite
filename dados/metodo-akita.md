# Método Akita - passo a passo, testes antes de publicar
Referência: Fábio Akita - testes automatizados antes de ir para produção.
Regra principal: cada bug corrigido vira um teste de regressão, para ele nunca voltar.

## Passo a passo do DodoAgregaValor
1. Segurança dos dados publicados - FEITO em 08/12/2026
   - Testes em testes-seguranca.py: 10/10 passaram
   - Bug encontrado: títulos sem escape (XSS) -> corrigido + virou teste
2. Coletor RSS - FEITO em 08/12/2026
   - Testes em testes-coletor.py: 7/7 passaram
   - 15 vídeos, IDs únicos, datas em ordem, CSV igual ao JSON, JSON igual ao RSS ao vivo
3. Site de dados no ar - depois do passo 2
   - Testar: https://www.dodoagrega.com.br/dados/ abre, dados.json carrega
4. API do YouTube (comunidade e comentários) - depois
   - Chave só no segredo do GitHub, nunca no site nem no repositório
   - Testar: chave não vaza, só leitura, respeita a cota
5. Banco de dados (planilha)
   - Testar: dados.csv importa certo, sem duplicar vídeos

## Regra de ouro
Nada vai para o GitHub / site sem rodar os testes antes.
Se um teste falhar, corrige primeiro, depois publica.
