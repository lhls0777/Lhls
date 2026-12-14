# NVMe Health Monitor

![Architecture illustration](assets/overview.svg)

[English](#english) · [Português](#português)

## English

### Overview
Read available model, temperature, SMART status and NVMe health information.

### Requirements
Python 3.10+, smartmontools on PATH, device access permissions.

### Quick start
From the repository root, enter `nvme-health-monitor`. Run the following example (PowerShell for Windows examples):

```text
smartctl --scan
python app.py /dev/nvme0
```

### Expected behavior and limitations
Prints JSON including smartctl exit status. Missing fields may be null; RAID/VMD can obscure data. No continuous monitoring.

### Security and privacy
Use the correct device from scan; SMART is not a guarantee against failure.

## Português

### Visão geral
Lê modelo, temperatura, estado SMART e informações de saúde NVMe disponíveis.

### Requisitos
Python 3.10+, smartmontools no PATH e permissão de acesso ao dispositivo.

### Como executar
Na raiz do repositório, entre na pasta `nvme-health-monitor` e execute o exemplo acima. Substitua endereços, caminhos e credenciais de exemplo pelos seus próprios dados.

### Comportamento esperado e limitações
Exibe JSON com código de saída do smartctl. Campos ausentes podem ser nulos; RAID/VMD pode ocultar dados. Sem monitoramento contínuo.

### Segurança e privacidade
Use o dispositivo correto da busca; SMART não garante ausência de falhas.

## Roadmap / Próximos passos
History, alerts, Windows device discovery / Histórico, alertas e descoberta no Windows.

## Status / Estado
Experimental prototype; hardware and end-to-end validation pending. The illustration describes architecture, not an actual screenshot. / Protótipo experimental; validação em hardware e testes completos pendentes. A imagem representa a arquitetura, não uma captura de tela.

[License / Licença MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Desktop interface / Interface gráfica

Run `python gui.py` from this folder. Requires Tkinter (on Linux, install your distribution's Python Tk package). The desktop UI provides editable inputs, background execution, output and EN/PT field labels. Existing CLI requirements and limitations still apply. / Execute `python gui.py` nesta pasta. Requer Tkinter. A interface oferece campos editáveis, execução em segundo plano, resultados e rótulos EN/PT. Os requisitos e limitações da CLI continuam válidos.

Desktop UI is experimental and has not been validated on real hardware. / Interface experimental ainda não validada em hardware real.

## Desktop improvements / Melhorias gráficas

Manual SMART queries append temperature samples to a local JSONL history, grouped by device path, with minimum and maximum. / Consultas manuais gravam temperaturas em histórico JSONL local por caminho do dispositivo, com mínimo e máximo. No automatic polling; device paths can change.

### Automatic refresh / Atualização automática

Enable Auto and enter an interval in seconds (15–3600; first scheduled check after 60 seconds). Disabled by default; no overlapping requests. / Ative Auto e informe o intervalo em segundos (15–3600; primeira verificação após 60 segundos). Desativado por padrão; sem consultas simultâneas.

## Temperature chart and alerts / Gráfico e alertas

The chart displays the latest 120 valid temperature readings for the selected device path, spaced by sample order, not elapsed time. The configurable temperature warning defaults to 70 °C; this is a user-adjustable heuristic, not a manufacturer limit. SMART failure and nonzero NVMe critical warning are displayed separately. Missing data is not proof of health. Alerts are in-app only. / O gráfico mostra as últimas 120 leituras válidas por caminho do dispositivo, em ordem de amostragem, não por tempo decorrido. O alerta configurável de 70 °C é uma referência ajustável, não limite do fabricante. Falhas SMART e avisos críticos NVMe aparecem separadamente. Ausência de dados não comprova saúde. Alertas apenas na janela.
