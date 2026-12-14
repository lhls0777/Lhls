# v0.1.0 — Preview release candidate / Candidato a lançamento experimental

## Validation / Validação

- 2026-12-14: repository user reported all six preview Windows applications functional after testing. Exact hardware, test cases and feature coverage were not supplied; this is user-reported acceptance, not independent certification.
- CI: [successful desktop validation and Windows builds](https://github.com/lhls0777/Lhls/actions/runs/49287831367), source `8088b83da8d8de8a857ef9d19e294e9ed14242fe`.
- [Downloads and ZIP hashes / Downloads e hashes](PREVIEW-BUILDS.md).

## Included / Incluído

- HA Desktop Companion: entity listing, search and opt-in refresh.
- webOS Control Center: read-only SSH diagnostics.
- MultiGig Network Toolkit: TCP latency chart and iPerf3 throughput.
- JurisDesk BR: local SQLite hearing management and calendar.
- NVMe Health Monitor: SMART reports and temperature history.
- MediaExtract Studio: MP3, FLAC, WAV and M4A conversion and cancellation.

## Limitations / Limitações

Unsigned portable executables; external dependencies required; no installer, comprehensive hardware coverage or security certification. Advanced roadmap features remain pending. Prazos BR is a separate project and is not included in this six-app desktop build. / Executáveis portáteis sem assinatura; dependências externas necessárias; sem instalador, cobertura integral de hardware ou certificação de segurança. Funcionalidades avançadas pendentes. Prazos BR é um projeto separado.

## Publication gate / Publicação

Candidate notes only: no Git tag or GitHub Release is created by this document. Review CI for the exact source revision and attach matching binaries and checksums before publishing a prerelease. Keep the tested build available as a rollback reference.
