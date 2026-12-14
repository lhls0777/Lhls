# HA Desktop Companion

![Architecture illustration](assets/overview.svg)

[English](#english) · [Português](#português)

## English

### Overview
View entity IDs and current states in an always-on-top Tkinter window.

### Requirements
Python 3.10+, Tkinter, reachable Home Assistant and long-lived access token.

### Quick start
From the repository root, enter `ha-desktop-companion`. Run the following example (PowerShell for Windows examples):

```text
$env:HA_URL = 'https://ha.example.com'
$env:HA_TOKEN = '<your-token>'
python app.py
```

### Expected behavior and limitations
The window lists states at startup; it does not refresh automatically or control devices.

### Security and privacy
Use HTTPS, never commit tokens; remove the environment variable after use.

## Português

### Visão geral
Visualize IDs e estados atuais das entidades em uma janela Tkinter sempre visível.

### Requisitos
Python 3.10+, Tkinter, Home Assistant acessível e token de longa duração.

### Como executar
Na raiz do repositório, entre na pasta `ha-desktop-companion` e execute o exemplo acima. Substitua endereços, caminhos e credenciais de exemplo pelos seus próprios dados.

### Comportamento esperado e limitações
A janela lista estados na abertura; não atualiza automaticamente nem controla dispositivos.

### Segurança e privacidade
Use HTTPS, nunca publique tokens; remova a variável de ambiente após o uso.

## Roadmap / Próximos passos
Live refresh, filtering, secure credential storage / Atualização contínua, filtros e armazenamento seguro.

## Status / Estado
Experimental prototype; hardware and end-to-end validation pending. The illustration describes architecture, not an actual screenshot. / Protótipo experimental; validação em hardware e testes completos pendentes. A imagem representa a arquitetura, não uma captura de tela.

[License / Licença MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Desktop interface / Interface gráfica

Run `python gui.py` from this folder. Requires Tkinter (on Linux, install your distribution's Python Tk package). The desktop UI provides editable inputs, background execution, output and EN/PT field labels. Existing CLI requirements and limitations still apply. / Execute `python gui.py` nesta pasta. Requer Tkinter. A interface oferece campos editáveis, execução em segundo plano, resultados e rótulos EN/PT. Os requisitos e limitações da CLI continuam válidos.

Desktop UI is experimental and has not been validated on real hardware. / Interface experimental ainda não validada em hardware real.

## Desktop improvements / Melhorias gráficas

The desktop interface supports case-insensitive filtering of the last retrieved entity list. Export reflects the visible filtered results. / A interface permite filtrar a última lista de entidades sem distinção de maiúsculas. A exportação reflete os resultados visíveis.

### Automatic refresh / Atualização automática

Enable Auto and enter an interval in seconds (15–3600; first scheduled check after 60 seconds). Disabled by default; no overlapping requests. / Ative Auto e informe o intervalo em segundos (15–3600; primeira verificação após 60 segundos). Desativado por padrão; sem consultas simultâneas.

## Light controls / Controle de iluminação

Light / Luz supports explicit turn_on and turn_off for a single light entity, with confirmation, HTTPS certificate validation and no redirects. HTTP installations cannot use this control. Refresh to verify actual state. Tokens are not saved by this feature. / Controle individual de luzes com confirmação, HTTPS e sem redirecionamento. Instalações HTTP não podem usar este controle. Atualize para verificar o estado real. O recurso não grava tokens.

## Favorite widgets / Widgets favoritos

Choose up to six entity IDs in Widgets / Favoritos. Cards display the latest retrieved state, or unknown when unavailable. Favorites are session-only; Always on top is optional. Refresh manually or enable Auto. Cards are read-only; use the confirmed Light dialog for commands. / Escolha até seis entidades. Os cartões mostram o último estado consultado ou unknown quando indisponível. Favoritos duram apenas a sessão; janela sempre visível é opcional. Atualize manualmente ou via Auto. Cartões somente leitura; comandos pelo diálogo Luz com confirmação.
