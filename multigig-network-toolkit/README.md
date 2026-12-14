# MultiGig Network Toolkit

![Architecture illustration](assets/overview.svg)

[English](#english) · [Português](#português)

## English

### Overview
Measure TCP connection latency over repeated attempts and report median and success count.

### Requirements
Python 3.10+, reachable TCP service.

### Quick start
From the repository root, enter `multigig-network-toolkit`. Run the following example (PowerShell for Windows examples):

```text
python app.py example.com --port 443 --count 10
```

### Expected behavior and limitations
Reports median milliseconds for successful connections. DNS and network conditions may affect results. Does not measure bandwidth or negotiated link speed.

### Security and privacy
Test only authorized endpoints; count is limited to 1–100.

## Português

### Visão geral
Mede latência de conexão TCP em tentativas repetidas e informa mediana e sucessos.

### Requisitos
Python 3.10+, serviço TCP acessível.

### Como executar
Na raiz do repositório, entre na pasta `multigig-network-toolkit` e execute o exemplo acima. Substitua endereços, caminhos e credenciais de exemplo pelos seus próprios dados.

### Comportamento esperado e limitações
Informa a mediana em milissegundos das conexões bem-sucedidas. DNS e rede podem afetar resultados. Não mede banda nem velocidade negociada.

### Segurança e privacidade
Teste apenas destinos autorizados; quantidade limitada a 1–100.

## Roadmap / Próximos passos
Interface speed detection, throughput tests / Detecção de velocidade e testes de vazão.

## Status / Estado
Experimental prototype; hardware and end-to-end validation pending. The illustration describes architecture, not an actual screenshot. / Protótipo experimental; validação em hardware e testes completos pendentes. A imagem representa a arquitetura, não uma captura de tela.

[License / Licença MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Desktop interface / Interface gráfica

Run `python gui.py` from this folder. Requires Tkinter (on Linux, install your distribution's Python Tk package). The desktop UI provides editable inputs, background execution, output and EN/PT field labels. Existing CLI requirements and limitations still apply. / Execute `python gui.py` nesta pasta. Requer Tkinter. A interface oferece campos editáveis, execução em segundo plano, resultados e rótulos EN/PT. Os requisitos e limitações da CLI continuam válidos.

Desktop UI is experimental and has not been validated on real hardware. / Interface experimental ainda não validada em hardware real.

## Desktop improvements / Melhorias gráficas

The desktop interface now plots successful TCP attempts, leaves gaps for failed attempts, and reports median, minimum, maximum and success count. / A interface gráfica apresenta tentativas TCP bem-sucedidas, lacunas nas falhas, mediana, mínimo, máximo e quantidade de sucessos.

## iPerf3 throughput / Vazão iPerf3

Install iPerf3 separately and run `iperf3 -s` on an authorized remote endpoint. Open the iPerf3 dialog, enter its host, port (default 5201), duration and parallel streams. Reverse measures server-to-client. Results are TCP throughput, not negotiated link speed. / Instale iPerf3 separadamente e execute `iperf3 -s` em um servidor autorizado. Informe host, porta, duração e fluxos. Reverse mede servidor para cliente. O resultado é vazão TCP, não velocidade negociada da interface.

## Ethernet inventory / Inventário Ethernet

On Windows, Ethernet queries physical adapters using Get-NetAdapter and reports name, description, status and negotiated link speed. No IP or MAC addresses are collected; no adapter settings are changed. Physical Wi-Fi adapters may also appear. Link speed is not measured throughput; use iPerf3 separately. No cable TDR test is performed. / No Windows, Ethernet consulta adaptadores físicos, estado e velocidade negociada. Não coleta IP ou MAC nem altera configurações. Adaptadores Wi-Fi físicos também podem aparecer. Velocidade negociada não é vazão medida; use iPerf3 separadamente. Não realiza teste TDR de cabo.

## Throughput chart / Gráfico de vazão

Completed iPerf3 runs display sender and receiver bars scaled to the largest measured value (minimum scale 1 Gbps). These are endpoints of one test direction, not simultaneous upload/download or a live gauge. / Resultados iPerf3 exibem barras de envio e recepção relativas ao maior valor medido (escala mínima 1 Gbps). São os extremos de um teste unidirecional, não upload/download simultâneos nem velocímetro em tempo real.
