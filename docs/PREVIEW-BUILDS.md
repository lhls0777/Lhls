# Preview builds / Compilações experimentais

Source commit: `8088b83da8d8de8a857ef9d19e294e9ed14242fe`

[Successful CI run / Execução aprovada](https://github.com/lhls0777/Lhls/actions/runs/49287831367)

These are unsigned experimental portable executables, not installers or a stable release. Sign in to GitHub to download, extract ZIP and verify its SHA-256 with `Get-FileHash -Algorithm SHA256 <zip>`. External tools (SSH, smartctl, FFmpeg, iPerf3) must be installed separately as needed. Do not disable security protections. / São executáveis portáteis experimentais sem assinatura, não instaladores nem versão estável. Entre no GitHub, extraia o ZIP após conferir seu SHA-256. Instale dependências externas conforme necessário. Não desative proteções de segurança.

| Artifact | ZIP SHA-256 |
|---|---|
| [jurisdesk-br-windows](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16753825171) | `7bbd1548bc8fc037231db1979b0cc4a513efe255b7d5bb591dc54bafaad13b65` |
| [ha-desktop-companion-windows](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16752970033) | `ffc438627f232f829ecd23d94b871902b8474cb222cd6c954d3a6f225cce97ea` |
| [webos-control-center-windows](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16752440028) | `b7e49c674686347a7f6e8dec8a0c3a5a4cb5f37bdf6c1dca51b379f9fbe6fbce` |
| [nvme-health-monitor-windows](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16752185125) | `4ef9c2da9da5bf299cdd84f40d4ea2f9b2517b75b62798e1092509dca6f43bf6` |
| [mediaextract-studio-windows](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16751725671) | `556df6f9dfc6b44519c397e373dfeb8f2d361a8acb9309850585bad55de70397` |
| [multigig-network-toolkit-windows](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16751606050) | `4b20973c64de00388a42aa917c490cda47f011d233c9cac1d85397005722e357` |
| [desktop-screenshots](https://github.com/lhls0777/Lhls/actions/runs/49287831367/artifacts/16750184735) | `5005562bff0fbd5aa6e1dbbc06a39eaa6b369f1d29439c322107aa3b99dbc7fb` |

Expires / Expira: 2027-03-14. Hashes are GitHub-reported ZIP digests, not independently verified executable hashes.

## Acceptance checklist / Checklist de aceitação

- [ ] Launch each executable on Windows 11 without administrator rights where possible.
- [ ] Check external dependency errors and GUI responsiveness.
- [ ] Validate HA and webOS against authorized devices only.
- [ ] Validate NVMe read-only queries, iPerf3 against authorized server, and FFmpeg with disposable sample videos.
- [ ] Validate JurisDesk using fictional records and a backup of any existing database.
- [ ] Record failures without credentials or personal data.
- [ ] Review screenshots, license and dependencies before a stable release.
