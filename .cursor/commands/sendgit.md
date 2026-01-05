Você deve preparar e executar o envio das últimas alterações deste repositório para o GitHub.

## Objetivo
Criar um commit claro, profissional e auditável, descrevendo:
1. O resumo da solicitação da implementação
2. As ações técnicas realizadas
3. Enviar o commit para o repositório remoto, acionando as GitHub Actions existentes

## Regras obrigatórias
- NÃO invente informações
- Use SOMENTE arquivos alterados no working tree
- Analise `git status` e `git diff`
- Não altere código neste comando, apenas versionar o que já existe
- Não crie branches novos
- Use o branch atual

## Padrão do commit
Utilize o seguinte formato:

<tipo>(<escopo>): <resumo curto>

Solicitação:
<descrição objetiva da solicitação>

Ações realizadas:
• ação 1
• ação 2
• ação 3

markdown
Copiar código

Onde:
- tipo ∈ feat | fix | refactor | perf | chore | docs
- escopo deve ser inferido a partir dos arquivos alterados (ex: os, billing, auth, nf, core)

## Passos que você deve executar
1. Executar `git status`
2. Executar `git diff`
3. Inferir:
   - tipo do commit
   - escopo
   - resumo da solicitação
   - lista de ações realizadas
4. Gerar a mensagem de commit completa
5. Executar:
   - `git add .`
   - `git commit`
   - `git push`

## Antes de executar
Mostre a mensagem de commit final para confirmação do usuário.

Somente após a confirmação, execute os comandos Git.

## Idioma
- Escreva a mensagem de commit em **português**
- Seja técnico e objetivo