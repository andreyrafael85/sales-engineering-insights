# Segurança

## O que este repositório contém

Apenas o necessário para **preparar uma máquina** e abrir o painel: verificação de
pré-requisitos, instalação do Salesforce CLI, login e o lançador do app de desktop.

## O que este repositório nunca contém

- Consultas SOQL, nomes de campos ou regras de negócio internas
- Dados do Salesforce, em qualquer formato (HTML, JSON, CSV, capturas de tela)
- Tokens, chaves, sessões ou arquivos de credencial
- O domínio da organização no Salesforce (fica em `config.json`, que não é versionado)

O `.gitignore` bloqueia esses arquivos por padrão. Antes de qualquer commit, rode:

```
git status --short
```

e confirme que nenhum `.html`, `.json` de dados, `sei_raw/`, `history/` ou relatório de
acesso aparece na lista.

## Onde fica a parte interna

O kit com as consultas e as regras é distribuído **por canais internos da empresa**
(Teams, SharePoint ou o canal do time), nunca por aqui.

## Credenciais

O login é feito pelo Salesforce CLI, com o SSO de cada pessoa. A sessão fica no
armazenamento do próprio CLI, na máquina do usuário. Nenhum script deste repositório lê,
copia ou grava tokens.

## Encontrou algo exposto?

Abra uma issue **sem incluir o conteúdo sensível** e avise o time de SE pelo canal interno.

## Conferência rápida antes de publicar

```bash
grep -rIn -E "SELECT |FROM Opportunity|__c|my\.salesforce\.com|access_token" . | grep -v node_modules
git status --short
```

A primeira linha não deve retornar nada; a segunda deve listar apenas arquivos de instalação
e documentação.
