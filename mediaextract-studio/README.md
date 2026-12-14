# MediaExtract Studio

![Architecture illustration](assets/overview.svg)

[English](#english) · [Português](#português)

## English

### Overview
Extract MP3 audio from supported videos in one folder using LAME quality level 0.

### Requirements
Python 3.10+, FFmpeg with libmp3lame on PATH.

### Quick start
From the repository root, enter `mediaextract-studio`. Run the following example (PowerShell for Windows examples):

```text
python app.py "C:\Videos\Demo"
```

### Expected behavior and limitations
Creates Audio_MP3 and names outputs with original extension plus .mp3. Skips existing outputs; nonrecursive, sequential conversion.

### Security and privacy
Use media you are authorized to process. Original videos are not deleted.

## Português

### Visão geral
Extrai áudio MP3 de vídeos compatíveis em uma pasta usando nível de qualidade 0 do LAME.

### Requisitos
Python 3.10+, FFmpeg com libmp3lame no PATH.

### Como executar
Na raiz do repositório, entre na pasta `mediaextract-studio` e execute o exemplo acima. Substitua endereços, caminhos e credenciais de exemplo pelos seus próprios dados.

### Comportamento esperado e limitações
Cria Audio_MP3 e mantém extensão original antes de .mp3. Ignora saídas existentes; conversão sequencial e não recursiva.

### Segurança e privacidade
Use mídias que você pode processar legalmente. Vídeos originais não são excluídos.

## Roadmap / Próximos passos
Progress UI, format options, parallel jobs / Interface de progresso, formatos e paralelismo.

## Status / Estado
Experimental prototype; hardware and end-to-end validation pending. The illustration describes architecture, not an actual screenshot. / Protótipo experimental; validação em hardware e testes completos pendentes. A imagem representa a arquitetura, não uma captura de tela.

[License / Licença MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Desktop interface / Interface gráfica

Run `python gui.py` from this folder. Requires Tkinter (on Linux, install your distribution's Python Tk package). The desktop UI provides editable inputs, background execution, output and EN/PT field labels. Existing CLI requirements and limitations still apply. / Execute `python gui.py` nesta pasta. Requer Tkinter. A interface oferece campos editáveis, execução em segundo plano, resultados e rótulos EN/PT. Os requisitos e limitações da CLI continuam válidos.

Desktop UI is experimental and has not been validated on real hardware. / Interface experimental ainda não validada em hardware real.

## Desktop improvements / Melhorias gráficas

Batch progress bar and current filename, updated between files. / Barra de progresso do lote e nome do arquivo atual, atualizados entre arquivos. No within-file progress or cancellation yet.

## Audio formats and cancellation / Formatos e cancelamento

GUI supports MP3, FLAC, WAV and M4A (AAC). Cancellation terminates the active FFmpeg process and removes temporary output. Completed files remain. Output folders use Audio_FORMAT; publishing completed files requires hard-link support (e.g. NTFS). / A interface suporta MP3, FLAC, WAV e M4A (AAC). Cancelar encerra o FFmpeg ativo e remove a saída temporária. Arquivos concluídos permanecem. A pasta de saída usa Audio_FORMAT e requer suporte a hard links (ex.: NTFS).

## Individual progress / Progresso individual

The desktop app uses ffprobe duration and FFmpeg out_time_us to estimate current-file completion and ETA. Install ffprobe alongside ffmpeg on PATH. Unknown durations omit the estimate; probing can delay cancellation by up to 10 seconds. ETA is approximate, not batch-wide. Temporary progress files are removed after processing. / O aplicativo estima progresso e tempo restante do arquivo atual usando ffprobe e FFmpeg. Instale ambos no PATH. Duração desconhecida omite a estimativa; a sondagem pode atrasar o cancelamento em até 10 segundos. O ETA é aproximado e não representa o lote inteiro. Arquivos temporários são removidos ao final.
