# Validation / Validação

## English
Open Actions → Desktop validation and Windows builds. A successful run produces six unsigned Windows executables and six screenshots captured from real GUI windows in a virtual Linux display. These are build artifacts, not signed installers or published releases. Download only artifacts from trusted runs. External tools (OpenSSH, smartctl, FFmpeg) must be installed separately.

Hardware checklist: Home Assistant HTTPS and token; webOS trusted SSH key; network test on an authorized endpoint; JurisDesk with fictional data; SMART device permissions; FFmpeg with a disposable test video. Record OS, versions and observed behavior without credentials. Do not publish private case data.

## Português
Abra Actions → Desktop validation and Windows builds. Uma execução bem-sucedida gera seis executáveis Windows sem assinatura e seis capturas das janelas reais em ambiente Linux virtual. São artefatos de compilação, não instaladores assinados nem releases publicados. Baixe apenas de execuções confiáveis. OpenSSH, smartctl e FFmpeg precisam ser instalados separadamente.

Checklist físico: Home Assistant com HTTPS e token; webOS com chave SSH confiável; rede em destino autorizado; JurisDesk com dados fictícios; SMART com permissões; FFmpeg com vídeo descartável. Registre sistema, versões e comportamento sem credenciais ou dados processuais privados.

## Release checklist / Checklist de lançamento
- Passing CI / CI aprovada
- Windows smoke test / Teste de abertura no Windows
- Hardware checks / Validação física
- Review dependencies and security / Revisar dependências e segurança
- Publish versioned release with checksums / Publicar release versionada com hashes
