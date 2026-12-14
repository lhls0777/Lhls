# webOS Control Center

![Architecture illustration](assets/overview.svg)

[English](#english) · [Português](#português)

## English

### Overview
Read-only system diagnostics: kernel information, disk usage and uptime.

### Requirements
Python 3.10+, OpenSSH, authorized root key and trusted host key.

### Quick start
From the repository root, enter `webos-control-center`. Run the following example (PowerShell for Windows examples):

```text
python app.py 192.0.2.10 --port 22
```

### Expected behavior and limitations
Outputs the three remote command results; no graphical interface, installation or rooting.

### Security and privacy
Use only on your own authorized device. Verify host fingerprint before connecting.

## Português

### Visão geral
Diagnóstico somente leitura: informações do kernel, espaço em disco e tempo ligado.

### Requisitos
Python 3.10+, OpenSSH, chave root autorizada e chave de host confiável.

### Como executar
Na raiz do repositório, entre na pasta `webos-control-center` e execute o exemplo acima. Substitua endereços, caminhos e credenciais de exemplo pelos seus próprios dados.

### Comportamento esperado e limitações
Exibe os resultados dos três comandos remotos; não possui interface gráfica, instalação ou root.

### Segurança e privacidade
Use apenas em dispositivo autorizado. Verifique a impressão digital do host antes de conectar.

## Roadmap / Próximos passos
Device inventory, graphical read-only diagnostics / Inventário e diagnóstico gráfico.

## Status / Estado
Experimental prototype; hardware and end-to-end validation pending. The illustration describes architecture, not an actual screenshot. / Protótipo experimental; validação em hardware e testes completos pendentes. A imagem representa a arquitetura, não uma captura de tela.

[License / Licença MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Desktop interface / Interface gráfica

Run `python gui.py` from this folder. Requires Tkinter (on Linux, install your distribution's Python Tk package). The desktop UI provides editable inputs, background execution, output and EN/PT field labels. Existing CLI requirements and limitations still apply. / Execute `python gui.py` nesta pasta. Requer Tkinter. A interface oferece campos editáveis, execução em segundo plano, resultados e rótulos EN/PT. Os requisitos e limitações da CLI continuam válidos.

Desktop UI is experimental and has not been validated on real hardware. / Interface experimental ainda não validada em hardware real.

## Desktop improvements / Melhorias gráficas

Read-only report with labeled kernel, storage, uptime and OS sections. / Relatório somente leitura com seções de kernel, armazenamento, tempo ligado e sistema. No firmware modifications.
