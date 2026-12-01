# Instalação detalhada

## Windows

1. **Python 3.9+** — o instalador tenta pelo `winget` (só para o seu usuário). Se não houver
   `winget`, ele abre a página do Python: instale marcando **"Add Python to PATH"** e rode o
   instalador de novo. Se a empresa usa um portal de software, instale por lá.
2. **Salesforce CLI** — o instalador baixa e abre o instalador oficial (`sf-x64.exe`).
3. **Login** — abre o navegador para o SSO.

Se o Windows mostrar "O Windows protegeu o computador", clique em **Mais informações ›
Executar assim mesmo**.

## macOS

1. **Python 3** — vem com as Command Line Tools da Apple. Se faltar, o instalador inicia a
   instalação; depois rode o instalador de novo.
2. **Salesforce CLI** — instalador oficial `.pkg` conforme o processador (Apple Silicon ou Intel).
   Pode pedir a senha do Mac.
3. **Login** — abre o navegador para o SSO.

Se os arquivos `.command` não abrirem com dois cliques: clique com o botão direito › **Abrir**,
ou rode `chmod +x *.command` no Terminal.

## Linux

```bash
bash install_linux.sh            # login pelo navegador
bash install_linux.sh --device   # login por código, sem navegador
```

Instala o Salesforce CLI em `~/.local` (sem sudo). Requisitos da distribuição: `python3` 3.9+,
`curl` ou `wget` e `xz` (pacote `xz-utils` no Debian/Ubuntu).

Se a rede bloquear o download, baixe o tarball oficial em outra máquina e extraia:

```bash
mkdir -p ~/.local/share/sf-cli
tar -xJf sf-linux-x64.tar.xz -C ~/.local/share/sf-cli --strip-components 1
ln -sf ~/.local/share/sf-cli/bin/sf ~/.local/bin/sf
```

## Verificação

```bash
python verify.py
```

Confere Python, Salesforce CLI, login ativo e presença do kit. Não executa consultas.

## Agendamento (opcional)

- **Windows (Agendador de Tarefas):** tarefa diária › Iniciar um programa › `py`,
  argumentos `-3 sei_desktop.py --refresh --no-open`, "Iniciar em" = pasta do projeto.
- **macOS / Linux (cron):**

```
30 7 * * 1-5 cd "/caminho/do/projeto" && python3 sei_desktop.py --refresh --browser default >> sei.log 2>&1
```

A sessão do Salesforce CLI pode expirar pela política da empresa; nesse caso, rode o
instalador de novo ou `sf org login web`.
