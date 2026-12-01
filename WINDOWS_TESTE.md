# Testar no Windows, do zero

Guia para o primeiro teste numa máquina Windows, incluindo o app de desktop.

## 1. Pasta de trabalho

Baixe o repositório (**Code › Download ZIP**) e extraia em `Documentos\SEI`.
A pasta deve ficar assim:

```
Documentos\SEI\
  install_windows.bat
  install_windows.ps1
  verify.py
  sei_desktop.py
  SEI_Desktop.bat
  config.example.json
  README.md ...
```

## 2. config.json

Copie `config.example.json`, renomeie para `config.json` e edite:

```json
{ "instanceUrl": "https://SUA-ORG.my.salesforce.com", "alias": "minhaorg", "maxAgeHours": 12 }
```

> O Windows pode esconder a extensão. Em **Exibir › Mostrar › Extensões de nomes de arquivos**,
> confirme que o arquivo é `config.json`, e não `config.json.txt`.

## 3. Instalar Python e Salesforce CLI

Dois cliques em **`install_windows.bat`**.

- "O Windows protegeu o computador" → **Mais informações › Executar assim mesmo**.
- Se o Python faltar, ele instala pelo `winget` (só para o seu usuário). Sem `winget`, abre a
  página do Python: instale marcando **"Add Python to PATH"**.
- O Salesforce CLI é baixado do site oficial e abre o instalador: siga as telas.
- **Feche a janela e abra outra** depois da instalação do CLI, para o comando `sf` entrar no PATH.
- No fim, o navegador abre para o login SSO do Salesforce.

Conferir pelo Prompt de Comando, dentro da pasta:

```
py -3 verify.py
```

## 4. Colocar o kit interno

Descompacte o zip do time dentro de `Documentos\SEI`. Depois dele, a pasta terá também:

```
se_insights.html              (ou brazil_se_insights.html)
SEI_Lite_version.py           (ou bsei_refresh.py)
SEI_Lite_version_build.py     (ou bsei_build.py)
```

Rode `py -3 verify.py` de novo: a saída deve terminar em **"Tudo pronto"**.

## 5. Abrir o app

Dois cliques em **`SEI_Desktop.bat`**.

O que acontece:

1. uma janela de console aparece e mostra a idade dos dados;
2. se passar de 12 horas, ele atualiza (1 a 2 minutos, com o progresso das consultas);
3. o painel abre numa janela do Edge ou do Chrome em modo aplicativo, sem abas.

Para abrir sem atualizar: `SEI_Desktop.bat --no-refresh`.
Para forçar a atualização: `SEI_Desktop.bat --refresh`.

## 6. Atalho na área de trabalho

Botão direito em `SEI_Desktop.bat` › **Mostrar mais opções › Enviar para › Área de trabalho
(criar atalho)**.

Para trocar o ícone: botão direito no atalho › **Propriedades › Alterar ícone**.
Para abrir sem a janela preta do console, troque o destino do atalho para:

```
pythonw.exe "C:\Users\SEU-USUARIO\Documents\SEI\sei_desktop.py" --no-refresh
```

(`pythonw.exe` fica na pasta de instalação do Python; com `--no-refresh` porque sem console
você não veria o progresso da atualização.)

## 7. Atualização automática diária (opcional)

**Agendador de Tarefas › Criar Tarefa Básica**

- Disparador: diariamente, 07:30
- Ação: **Iniciar um programa**
- Programa: `py`
- Argumentos: `-3 sei_desktop.py --refresh --browser default`
- Iniciar em: `C:\Users\SEU-USUARIO\Documents\SEI`

## 8. Se algo falhar

| Sintoma | Causa provável |
|---|---|
| A janela fecha na hora | rode pelo Prompt de Comando para ver a mensagem: `cd Documentos\SEI` e `py -3 sei_desktop.py` |
| `sf` não é reconhecido | terminal antigo: feche e abra outro |
| `Painel não encontrado` | o kit interno não está na pasta |
| Login bloqueado | o admin do Salesforce precisa liberar o app Salesforce CLI |
| Abre em aba do navegador | sem Edge nem Chrome: instale um, ou siga assim mesmo |
