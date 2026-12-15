# LHLS Open Source Toolkit

**Practical tools for everyday technology / Ferramentas práticas para tecnologia do dia a dia**

## [prazos-br](prazos-br/) — prazos processuais com memória de cálculo

Calcula prazos do CPC em dias úteis e mostra, dia a dia, a regra que fez cada dia contar ou não (arts. 216, 219, 220 e 224, feriados por lei federal, calendário do tribunal por arquivo). Também valida números de processo CNJ. Conservador por desenho: faltando um feriado, o vencimento calculado nunca passa do real.

Computes Brazilian civil-procedure deadlines in business days with a day-by-day audit trail, and validates CNJ case numbers.

```bash
pipx install "git+https://github.com/lhls0777/Lhls.git#subdirectory=prazos-br"
prazos prazo 15 --disponibilizacao 15/04/2027
```

[Documentação / Documentation](prazos-br/README.md)

## Projects / Projetos

Six experimental Python projects, licensed individually under MIT. / Seis projetos experimentais em Python, licenciados individualmente sob MIT.

### [HA Desktop Companion](ha-desktop-companion/)

[![Architecture illustration](ha-desktop-companion/assets/overview.svg)](ha-desktop-companion/)

View entity IDs and current states in an always-on-top Tkinter window.

Visualize IDs e estados atuais das entidades em uma janela Tkinter sempre visível.

[Documentation / Documentação](ha-desktop-companion/README.md)

### [webOS Control Center](webos-control-center/)

[![Architecture illustration](webos-control-center/assets/overview.svg)](webos-control-center/)

Read-only system diagnostics: kernel information, disk usage and uptime.

Diagnóstico somente leitura: informações do kernel, espaço em disco e tempo ligado.

[Documentation / Documentação](webos-control-center/README.md)

### [MultiGig Network Toolkit](multigig-network-toolkit/)

[![Architecture illustration](multigig-network-toolkit/assets/overview.svg)](multigig-network-toolkit/)

Measure TCP connection latency over repeated attempts and report median and success count.

Mede latência de conexão TCP em tentativas repetidas e informa mediana e sucessos.

[Documentation / Documentação](multigig-network-toolkit/README.md)

### [JurisDesk BR](jurisdesk-br/)

[![Architecture illustration](jurisdesk-br/assets/overview.svg)](jurisdesk-br/)

Store and list hearing dates and titles locally in chronological text order.

Armazena e lista datas e títulos de audiências localmente em ordem textual cronológica.

[Documentation / Documentação](jurisdesk-br/README.md)

### [NVMe Health Monitor](nvme-health-monitor/)

[![Architecture illustration](nvme-health-monitor/assets/overview.svg)](nvme-health-monitor/)

Read available model, temperature, SMART status and NVMe health information.

Lê modelo, temperatura, estado SMART e informações de saúde NVMe disponíveis.

[Documentation / Documentação](nvme-health-monitor/README.md)

### [MediaExtract Studio](mediaextract-studio/)

[![Architecture illustration](mediaextract-studio/assets/overview.svg)](mediaextract-studio/)

Extract MP3 audio from supported videos in one folder using LAME quality level 0.

Extrai áudio MP3 de vídeos compatíveis em uma pasta usando nível de qualidade 0 do LAME.

[Documentation / Documentação](mediaextract-studio/README.md)

## Getting started / Primeiros passos

```bash
git clone https://github.com/lhls0777/Lhls.git
cd Lhls
```

Open a project README for dependencies and commands. / Consulte o README de cada projeto para dependências e comandos.

## Quality / Qualidade

Shared CI checks syntax, regression tests, GUI startup and Windows builds. Physical validation remains limited. Illustrations are not screenshots. / CI verifica sintaxe, regressões, abertura das interfaces e builds Windows. Validação física limitada. Ilustrações não são capturas de tela.

## Contribute / Contribua

Open an issue with reproducible, sanitized details or submit a focused pull request. / Abra uma issue com detalhes reproduzíveis e sem dados sensíveis ou envie um pull request focado.

## Desktop apps / Aplicativos gráficos

Each project now includes `gui.py`, a dark-themed Tkinter interface with EN/PT field labels and background task execution. Run `python gui.py` inside the desired project. / Cada projeto inclui uma interface escura com rótulos EN/PT e execução em segundo plano. Execute `python gui.py` na pasta desejada. Experimental; real-device validation pending. / Experimental; validação em dispositivos reais pendente.

## Builds and validation / Compilação e validação

See [validation guide](docs/VALIDATION.md) and [GitHub Actions](https://github.com/lhls0777/Lhls/actions). Automated tests, screenshot capture and Windows executable builds are configured; results depend on successful CI runs. / Testes, capturas e compilação Windows configurados; os resultados dependem da execução bem-sucedida da CI.

## Experimental candidate / Candidato experimental

[Current features and roadmap / Funcionalidades e roadmap](docs/ROADMAP.md) · [v0.1.0 candidate notes / Notas](docs/RELEASE-v0.1.0.md) · [Matching Windows builds, screenshots and hashes / Builds, capturas e hashes](docs/PREVIEW-BUILDS.md).

## Animation resources / Recursos de animação

External repositories / Repositórios externos

### UI and transitions / Interfaces e transições

| Project / Projeto | Use | Aplicação |
| --- | --- | --- |
| [Affect UI](https://github.com/flohoeller/affectui) | Animated UI components | Componentes de interface animados |
| [Motion](https://github.com/motiondivision/motion) | Gestures and transitions | Gestos e transições |
| [Anime.js](https://github.com/juliangarnier/anime) | Animation timelines | Linhas do tempo de animação |
| [Shifty](https://github.com/jeremyckahn/shifty) | Value interpolation | Interpolação de valores |
| [TweenJS](https://github.com/CreateJS/TweenJS) | Property transitions | Transições de propriedades |

### Video and animation / Vídeo e animação

| Project / Projeto | Use | Aplicação |
| --- | --- | --- |
| [Remotion Skills](https://github.com/remotion-dev/skills) | Agent skills for video creation | Instruções para agentes criarem vídeos |
| [Lottie Web](https://github.com/airbnb/lottie-web) | Lottie playback in browsers | Reprodução de animações Lottie no navegador |
| [Manim](https://github.com/ManimCommunity/manim) | Math animations in Python | Animações matemáticas em Python |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | Animated videos in TypeScript | Vídeos animados em TypeScript |
| [gifenc](https://github.com/mattdesl/gifenc) | GIF encoding | Codificação de GIFs |

### 2D and 3D graphics / Gráficos 2D e 3D

| Project / Projeto | Use | Aplicação |
| --- | --- | --- |
| [Konva](https://github.com/konvajs/konva) | Interactive 2D graphics | Gráficos 2D interativos |
| [Two.js](https://github.com/jonobr1/two.js) | Vector drawing | Desenho vetorial |
| [LUME](https://github.com/lume/lume) | 3D scenes in HTML | Cenas 3D em HTML |

## Desktop automation / Automação de desktop

| External project / Projeto externo | Use | Aplicação |
| --- | --- | --- |
| [Freefall](https://github.com/walidboulanouar/freefall) | Control Mac apps by voice on macOS 14 or later | Controle de aplicativos por voz no macOS 14 ou superior |
