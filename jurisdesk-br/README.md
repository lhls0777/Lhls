# JurisDesk BR

![Architecture illustration](assets/overview.svg)

[English](#english) · [Português](#português)

## English

### Overview
Store and list hearing dates and titles locally in chronological text order.

### Requirements
Python 3.10+; SQLite included.

### Quick start
From the repository root, enter `jurisdesk-br`. Run the following example (PowerShell for Windows examples):

```text
python app.py --db demo.sqlite add 2027-01-15T14:00 'Demo hearing'
python app.py --db demo.sqlite list
```

### Expected behavior and limitations
Lists stored entries. No court integration, reminders, timezone normalization or deadline calculations.

### Security and privacy
Database is unencrypted; use fictional data only for demos and avoid sensitive case details.

## Português

### Visão geral
Armazena e lista datas e títulos de audiências localmente em ordem textual cronológica.

### Requisitos
Python 3.10+; SQLite integrado.

### Como executar
Na raiz do repositório, entre na pasta `jurisdesk-br` e execute o exemplo acima. Substitua endereços, caminhos e credenciais de exemplo pelos seus próprios dados.

### Comportamento esperado e limitações
Lista registros salvos. Sem integração judicial, lembretes, normalização de fuso ou cálculo de prazos.

### Segurança e privacidade
Banco sem criptografia; use dados fictícios em demonstrações e evite informações processuais sensíveis.

## Roadmap / Próximos passos
Calendar UI, export and reminders / Calendário gráfico, exportação e lembretes.

## Status / Estado
Experimental prototype; hardware and end-to-end validation pending. The illustration describes architecture, not an actual screenshot. / Protótipo experimental; validação em hardware e testes completos pendentes. A imagem representa a arquitetura, não uma captura de tela.

[License / Licença MIT](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
