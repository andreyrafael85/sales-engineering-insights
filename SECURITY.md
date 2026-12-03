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
(Teams, SharePoint ou o canal do time), nunca por aqui. A skill do Claude (`sei-report`) segue a
mesma regra e vive na biblioteca interna de ativos de campo, porque embute as consultas SOQL, os
nomes de campo e as regras de negócio.

## O que os scripts fazem, em concreto

| Pergunta | Resposta |
|---|---|
| Gravam algum token? | Não. Nenhum script lê, copia ou grava credenciais. |
| Quem guarda a sessão? | O próprio Salesforce CLI, no armazenamento dele, na sua máquina. |
| O `verify.py` consulta dados? | Não. Roda `sf --version` e `sf org display`, e usa só o `username` da resposta. |
| O app abre porta na rede? | Não. O servidor local escuta em `127.0.0.1` numa porta aleatória, com um token gerado a cada início. Nada é exposto para fora da máquina. |
| O que é baixado da internet? | Apenas o instalador oficial do Salesforce CLI (`developer.salesforce.com`) e, se faltar, a página do Python (`python.org`). |
| O domínio da organização aparece aqui? | Não. Fica no `config.json`, que não é versionado. |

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
