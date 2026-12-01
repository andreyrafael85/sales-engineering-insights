# App de desktop (uso local)

## O que é

Um lançador que abre o painel numa **janela própria**, sem abas nem barra de endereço, usando
o navegador Chromium que já existe na máquina (Edge, Chrome ou Chromium). Antes de abrir, ele
olha a idade dos dados e atualiza se necessário.

Não é um aplicativo de loja: nada é publicado em marketplace, nada é assinado digitalmente e
nada roda em segundo plano. É para testar na máquina do SE.

## Como funciona

1. Encontra o painel na pasta (`se_insights.html` ou `brazil_se_insights.html`).
2. Lê a data da última extração que está dentro do próprio arquivo.
3. Se passou do limite (12 horas por padrão), chama o script de atualização do kit.
4. Abre o painel com `--app=`, que é o modo aplicativo do Chromium, com perfil próprio
   na pasta `.sei_app_profile` (não mexe no seu navegador do dia a dia).

Sem navegador Chromium, ele abre no navegador padrão e avisa.

## Opções

| Opção | O que faz |
|---|---|
| `--refresh` | atualiza antes de abrir |
| `--no-refresh` | abre direto |
| `--max-age N` | horas a partir das quais os dados são considerados velhos (padrão: 12) |
| `--browser` | `auto`, `chrome`, `edge`, `chromium` ou `default` |

Qualquer outra opção é repassada ao script de atualização, por exemplo `--workers 6`,
`--check` ou `--login`.

## Atalho na área de trabalho

- **Windows:** clique com o botão direito em `SEI_Desktop.bat` › **Enviar para › Área de
  trabalho (criar atalho)**. Para trocar o ícone: botão direito no atalho › Propriedades › Alterar ícone.
- **macOS:** arraste `SEI_Desktop.command` para o Dock, segurando ⌘.
- **Linux:** crie `~/.local/share/applications/sei.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=Sales Engineering Insights
Exec=/caminho/do/projeto/SEI_Desktop.sh
Terminal=false
Categories=Office;
```

## Limitações conhecidas

- A janela não tem menu nativo nem ícone próprio na barra de tarefas: é o Chromium em modo
  aplicativo. Um app nativo de verdade (Tauri ou Electron) exigiria empacotamento, assinatura
  de código e distribuição interna, que ficam para uma etapa seguinte.
- A atualização roda em primeiro plano e mostra o progresso no terminal.
- Em máquina sem interface gráfica, use o script de atualização direto, sem este lançador.
