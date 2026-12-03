# Sales Engineering Insights

*[English](README.md) · **Português (Brasil)***

**Painel local para Solutions Engineers.** Transforma os seus dados do Salesforce em uma visão
pronta para agir: oportunidades, POCs, atividades e as vendas em que você participou — num
único arquivo HTML que abre no navegador ou numa janela própria, como um aplicativo.

Tudo roda na **sua máquina**, com o **seu login SSO**. Não há servidor, não há banco de dados,
nada é publicado e nenhum dado sai do seu computador.

```
Salesforce ──(Salesforce CLI, seu SSO)──▶ script local ──▶ painel HTML ──▶ navegador ou app
```

> ### Este repositório é só a instalação
> As consultas, as regras de negócio e os dados ficam no **kit interno**, distribuído pelos
> canais da empresa. Aqui não há SOQL, nome de campo, dado, captura de tela nem credencial.
> Veja [SECURITY.md](SECURITY.md).

---

## Índice

- [O que o painel mostra](#o-que-o-painel-mostra)
- [Pré-requisitos](#pré-requisitos)
- [Instalação em 4 passos](#instalação-em-4-passos)
- [Começo rápido no Windows](#começo-rápido-no-windows)
- [Abrindo como app de desktop](#abrindo-como-app-de-desktop)
- [Atualizando](#atualizando)
- [Problemas comuns](#problemas-comuns)
- [Privacidade](#privacidade)
- [Arquivos deste repositório](#arquivos-deste-repositório)

---

## O que o painel mostra

O painel (`se_insights.html`) mostra **a sua carteira**, em qualquer região, em seis guias:

| Guia | O que traz |
|---|---|
| **Hoje** | o que precisa de você agora, por risco e valor |
| **Insights** | pendências com a ação sugerida para cada uma |
| **Visão executiva** | tamanho do seu pipeline, cobertura técnica e efeito das POCs |
| **Oportunidades** | saúde, tempo em estágio e cobertura técnica por deal |
| **POCs** | prazos, entregáveis e estado da tenant |
| **Atividades** | o que você registrou, quando e se está ligado a uma oportunidade |

Está em **inglês, português e espanhol** e segue o tema **claro ou escuro** do navegador.

**O que entra na sua carteira:** oportunidades abertas em que você está no Opportunity Team ou
é Lead, 2º ou 3º SE de uma POC; as suas POCs; os seus eventos; e as vendas fechadas no ano
fiscal em que você participou.

---

## Pré-requisitos

| Item | Para quê | Se faltar |
|---|---|---|
| **Python 3.9+** | roda os scripts | o instalador resolve |
| **Salesforce CLI** | consulta o Salesforce com o seu SSO | o instalador resolve |
| **Acesso ao Salesforce** com SSO | os dados que você já enxerga | peça ao time |
| **Kit interno** (zip do time) | o painel e o script de atualização | peça ao time de SE |
| Edge ou Chrome | abrir em janela de aplicativo | opcional; sem ele abre no navegador padrão |

O app "Salesforce CLI" precisa estar liberado para o seu perfil no Salesforce. Se o login for
bloqueado, fale com o admin do Salesforce.

---

## Instalação em 4 passos

### 1. Baixe este repositório

```bash
git clone https://github.com/andreyrafael85/sales-engineering-insights.git
cd sales-engineering-insights
```

Sem Git? Use **Code › Download ZIP** aqui no GitHub e descompacte numa pasta sua
(por exemplo `Documentos\SEI`).

### 2. Crie o seu `config.json`

Copie o exemplo e preencha com a URL da sua organização no Salesforce e um apelido (alias):

```bash
cp config.example.json config.json      # Windows: copy config.example.json config.json
```

```json
{
  "instanceUrl": "https://SUA-ORG.my.salesforce.com",
  "alias": "minhaorg",
  "maxAgeHours": 12
}
```

Este arquivo **não** é versionado: ele fica só na sua máquina.

### 3. Rode o instalador do seu sistema

| Sistema | Comando |
|---|---|
| **Windows** | dois cliques em `install_windows.bat` |
| **macOS** | dois cliques em `install_macos.command` |
| **Linux** | `bash install_linux.sh` |

O instalador confere o Python, instala o Salesforce CLI se precisar e abre o navegador para o
login SSO. Em máquina sem interface gráfica, rode com `--device` para fazer login por código.

### 4. Copie o kit interno para esta pasta

Peça o zip ao time de SE e descompacte **nesta mesma pasta**, ao lado do `README.md`.
Depois confirme:

```bash
python verify.py          # Windows: py -3 verify.py
```

A saída esperada termina em **"Tudo pronto"**. O `verify.py` só confere ferramentas e login:
ele não executa nenhuma consulta.

> **Já recebeu o kit interno?** Ele é completo e não precisa de `config.json`: abra a pasta dele
> e rode direto o `SEI_Desktop.bat` (Windows), `SEI_Desktop.command` (Mac) ou `SEI_Desktop.sh`
> (Linux). Os passos acima valem para quem instala por este repositório.

---

## Começo rápido no Windows

Passo a passo, do zero até o painel aberto:

1. **Baixe o repositório:** botão verde **Code › Download ZIP**. Clique com o botão direito no
   arquivo baixado › **Extrair tudo** › escolha `Documentos\SEI`.
2. **Crie o config:** abra a pasta, copie `config.example.json`, renomeie a cópia para
   `config.json` e edite no Bloco de Notas com a URL da sua org e o alias.
3. **Instale:** dois cliques em `install_windows.bat`.
   - Se aparecer "O Windows protegeu o computador", clique em **Mais informações › Executar assim mesmo**.
   - A janela instala o Python (se faltar), baixa o instalador do Salesforce CLI e abre o navegador para o login.
   - **Feche a janela e abra outra** depois que o CLI instalar, para o comando `sf` entrar no PATH.
4. **Coloque o kit interno:** descompacte o zip do time dentro de `Documentos\SEI`.
5. **Confira:** dois cliques em `verify.py`, ou no Prompt de Comando, dentro da pasta:
   `py -3 verify.py`.
6. **Abra o painel:** dois cliques em **`SEI_Desktop.bat`**. Na primeira vez ele atualiza os
   dados (1 a 2 minutos) e abre a janela do painel.
7. **Crie o atalho:** botão direito em `SEI_Desktop.bat` › **Mostrar mais opções › Enviar para ›
   Área de trabalho (criar atalho)**. A partir daí é um clique só.

---

## Colocar no desktop

Supondo o Python e o Salesforce CLI já instalados:

| Sistema | Como | Resultado |
|---|---|---|
| **Windows** | dois cliques em `create_desktop_shortcut_windows.bat` | atalho com ícone próprio na Área de Trabalho |
| **macOS** | dois cliques em `create_desktop_app_macos.command` | um `.app` em `~/Applications`, pronto para Launchpad e Dock |
| **Linux** | veja [DESKTOP_APP.md](DESKTOP_APP.md) | entrada `.desktop` no menu |

Daí em diante é um clique só, e o botão **Atualizar dados** dentro do painel atualiza sem
terminal.

## Abrindo como app de desktop

| Sistema | Como |
|---|---|
| **Windows** | `SEI_Desktop.bat` |
| **macOS** | `SEI_Desktop.command` |
| **Linux** | `./SEI_Desktop.sh` |

O painel abre em **janela própria**, sem abas nem barra de endereço, usando o Edge ou o Chrome
em modo aplicativo com um perfil separado. Antes de abrir, os dados são atualizados
automaticamente se tiverem mais de 12 horas.

**O botão "Atualizar dados" funciona.** O app serve o painel por um servidor local em
`127.0.0.1`, acessível só com um token gerado na hora, então o botão roda a atualização nesta
máquina e recarrega a página ao terminar. Nada é exposto na rede e nada fica rodando depois que
você fecha a janela.

| Opção | O que faz |
|---|---|
| `--refresh` | atualiza antes de abrir |
| `--no-refresh` | abre direto, com os dados atuais |
| `--max-age 4` | considera velho a partir de 4 horas |
| `--browser edge` | escolhe o navegador: `chrome`, `edge`, `chromium`, `default` |

Opções a mais são repassadas ao script de atualização do kit, por exemplo `--workers 6`,
`--check` ou `--login`.

Detalhes e atalhos na área de trabalho: [DESKTOP_APP.md](DESKTOP_APP.md).

---

## Prefere não instalar nada?

Existe também uma **skill do Claude** que gera o mesmo painel dentro de uma conversa, lendo o
Salesforce pelo seu próprio conector. Sem Python, sem Salesforce CLI, sem nada na sua máquina:
você pede e o Claude devolve o HTML.

Ela fica na biblioteca interna de ativos de campo, e não aqui, porque carrega as consultas e as
regras de negócio. Peça o `sei-report.skill` ao time de SE, clique em **Save skill** e diga
*"Gere meu relatório SEI"* em qualquer conversa.

| | Skill do Claude | Kit local (este repositório) |
|---|---|---|
| Instalação | um clique | ~10 minutos, uma vez |
| Velocidade | alguns minutos | cerca de 1 minuto |
| Consome uso do Claude | sim | não |
| Funciona offline | não | sim, com os últimos dados |
| Ícone no desktop e botão de atualizar | não | sim |

---

## Atualizando

- **Kit interno** (painel e regras): peça a versão nova ao time e descompacte por cima.
  O histórico e os dados locais são preservados.
- **Este repositório:** `git pull`, ou baixe o ZIP de novo e substitua os arquivos.

---

## Problemas comuns

| Mensagem | O que fazer |
|---|---|
| `Crie o config.json…` | passo 2 da instalação |
| `Salesforce CLI ("sf") não encontrado` | rode o instalador e **abra um terminal novo** |
| Bloqueio do app "Salesforce CLI" no login | peça ao admin do Salesforce para liberar o app para o seu perfil |
| `Painel não encontrado` | o kit interno ainda não está na pasta (passo 4) |
| `acesso ao Salesforce incompleto` | o script gera um relatório na pasta; envie ao admin do Salesforce |
| Abriu numa aba, não em janela | instale o Edge ou o Chrome, ou use `--browser default` |
| `python` não é reconhecido (Windows) | reinstale o Python marcando **Add Python to PATH**, ou use `py -3` |
| Fonte do painel parece diferente | a fonte da marca vem da internet; sem acesso, o painel usa a fonte do sistema |

Mais detalhes em [INSTALL.md](INSTALL.md).

---

## Privacidade

O painel contém os dados que **o seu** acesso ao Salesforce permite ver, e o cabeçalho mostra o
seu nome como autor da atualização. Estes scripts não gravam nenhum token: a sessão fica no
armazenamento do próprio Salesforce CLI, na sua máquina.

Compartilhe o HTML gerado apenas com quem pode ver essas informações e **nunca** envie as
pastas de dados brutos (`sei_raw/`) nem publique o painel em lugar algum.

---

## Arquivos deste repositório

| Arquivo | Para quê |
|---|---|
| `install_windows.bat` + `install_windows.ps1` | instalação no Windows |
| `install_macos.command` | instalação no macOS |
| `install_linux.sh` | instalação no Linux (sem sudo) |
| `verify.py` | confere Python, Salesforce CLI, login e presença do kit |
| `sei_desktop.py` | abre o painel em janela de aplicativo e atualiza quando preciso |
| `SEI_Desktop.bat` / `.command` / `.sh` | atalhos do app por sistema |
| `config.example.json` | modelo do `config.json` (que não é versionado) |
| `INSTALL.md`, `DESKTOP_APP.md` | passo a passo detalhado (inglês) |
| `WINDOWS_TEST.pt-BR.md` | teste no Windows, passo a passo |
| `create_desktop_shortcut_windows.bat` | cria o atalho na Área de Trabalho |
| `create_desktop_app_macos.command` | cria o app em ~/Applications |
| `SECURITY.md`, `NOTICE.md` | o que nunca entra aqui e as regras de uso |

Ferramenta interna de apoio ao time de Sales Engineering.
