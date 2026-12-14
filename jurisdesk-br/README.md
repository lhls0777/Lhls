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

## Desktop interface / Interface gráfica

Run `python gui.py` from this folder. Requires Tkinter (on Linux, install your distribution's Python Tk package). The desktop UI provides editable inputs, background execution, output and EN/PT field labels. Existing CLI requirements and limitations still apply. / Execute `python gui.py` nesta pasta. Requer Tkinter. A interface oferece campos editáveis, execução em segundo plano, resultados e rótulos EN/PT. Os requisitos e limitações da CLI continuam válidos.

Desktop UI is experimental and has not been validated on real hardware. / Interface experimental ainda não validada em hardware real.

## Desktop improvements / Melhorias gráficas

Monthly date picker with previous/next navigation; selecting a day fills the hearing date at 09:00, editable before saving. / Calendário mensal navegável; selecionar um dia preenche a data às 09:00, editável antes de salvar. Existing records are listed below; editing and deletion are not yet implemented.

### Manage records / Gerenciar registros

Manage opens a local record editor with save and confirmed deletion. Refresh the main list after editing. / Gerenciar abre um editor local com salvamento e exclusão confirmada. Atualize a lista principal após editar.

## Calendar export / Exportação de agenda

Use Calendar / Agenda (.ics) to export saved hearings with a 30-minute display reminder. Import manually into your calendar. Dates without offsets are floating local times; check the destination timezone. Private classification is not encryption. The file contains hearing titles and dates; keep it confidential. Re-importing edited hearings may create duplicates. / Exporte audiências com lembrete de 30 minutos e importe manualmente. Datas sem offset usam horário local flutuante; confira o fuso de destino. A classificação privada não criptografa o arquivo. Proteja os dados e confira possíveis duplicatas após alterações.

## Local reminders / Alertas locais

While the app is open, it checks hearings every 30 seconds and displays a private dialog for events within 30 minutes, once per event per session. No hearing title appears in the dialog. Local dates use the computer timezone. Disable via Local reminders. Not a background Windows service; missed or closed-app reminders are not guaranteed. / Com o aplicativo aberto, consulta audiências a cada 30 segundos e alerta sobre eventos nos próximos 30 minutos, uma vez por sessão e evento. O título não aparece no alerta. Datas locais usam o fuso do computador. Pode desativar. Não é serviço Windows em segundo plano.
