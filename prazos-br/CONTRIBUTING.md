# Como contribuir

Obrigado pelo interesse. Há três formas de ajudar.

## 1. Calendário do seu tribunal

1. Copie `calendarios/exemplo.txt` para `calendarios/<tribunal>-<ano>.txt`
   (ex.: `tjpr-2027.txt`, `trf4-2027.txt`).
2. Inclua só datas que constem de ato oficial, e cite o ato em cada linha.
3. Abra um pull request com o link do ato na descrição.

Datas sem fonte não são aceitas: um feriado errado no calendário adia o vencimento
calculado, e esse é o único erro que a ferramenta foi desenhada para não cometer.

## 2. Relatar um cálculo errado

Abra uma issue com o comando usado, a saída obtida, a data que você esperava e o
fundamento (artigo, súmula, ato do tribunal). Não inclua número de processo nem nome
de parte.

## 3. Código

```bash
cd prazos-br
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest
```

- Toda regra nova vem com teste e com a fonte legal citada no código.
- Sem dependências externas no pacote.
- Mensagens e documentação em português.
