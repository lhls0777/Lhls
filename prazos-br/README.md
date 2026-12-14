# prazos-br

Calcula prazos processuais do CPC em dias úteis e mostra a **memória de cálculo dia a dia**,
com o artigo de lei que justifica cada dia contado ou pulado. Também valida e descreve
números de processo no padrão CNJ.

```console
$ prazos prazo 15 --disponibilizacao 15/04/2027
Disponibilização: 15/04/2027 (quinta)
Publicação:       16/04/2027 (sexta)
Prazo:            15 dias úteis
Início:           19/04/2027 (segunda)
Vencimento:       10/05/2027 (segunda)

Memória de cálculo:
  15/04/2027 (quinta)         -  Disponibilização no Diário da Justiça eletrônico
  16/04/2027 (sexta)          -  Publicação: primeiro dia útil após a disponibilização (CPC, art. 224, § 2º); ...
  17/04/2027 (sábado)         -  Sábado (CPC, art. 216)
  18/04/2027 (domingo)        -  Domingo (CPC, art. 216)
  19/04/2027 (segunda)        1  Início da contagem (CPC, art. 224, § 3º)
  20/04/2027 (terça)          2
  21/04/2027 (quarta)         -  Tiradentes (Lei 662/1949)
  ...
  10/05/2027 (segunda)       15
```

Sem dependências. Python 3.10 ou superior.

## Por que existe

Calculadoras de prazo costumam dar só a data final. Quem assina a petição precisa saber
*por que* é aquela data, e o tribunal pode pedir a comprovação de feriado local. Aqui
cada dia aparece com a regra aplicada, e a memória sai em Markdown pronta para anexar.

**Conservador por desenho.** O calendário embutido só traz o que vem de lei federal e do
CPC. O que depende do tribunal entra por arquivo. Se faltar um feriado, o dia é contado
como útil, e o vencimento calculado fica igual ou anterior ao real, nunca posterior.
Um teste automatizado confere essa garantia em 300 cenários aleatórios.

## Instalação

```bash
pipx install "git+https://github.com/lhls0777/Lhls.git#subdirectory=prazos-br"
# ou
pip install "git+https://github.com/lhls0777/Lhls.git#subdirectory=prazos-br"
```

## Uso

```bash
# Prazo a partir da disponibilização no DJe
prazos prazo 15 -d 2027-04-15

# A partir do dia da intimação (juntada, ciência...)
prazos prazo 5 -i 16/12/2027

# Com o calendário do seu tribunal e memória em Markdown
prazos prazo 15 -d 2027-04-15 -c calendarios/meu-tribunal-2027.txt --md memoria.md

# Justiça Federal (Lei 5.010/1966, art. 62) e prazo em dobro
prazos prazo 30 -i 2027-02-05 --federal --dobro

# Número CNJ: valida o dígito e identifica segmento e tribunal
prazos cnj 0001234-51.2027.8.16.0001

# Calcula o dígito verificador
prazos cnj --dv 1234 2027 8 16 1
```

### Calendário do tribunal

Calendários prontos, cada linha com a fonte:

| Arquivo | Conteúdo | Fonte |
|---|---|---|
| [`tjpr-2027.txt`](calendarios/tjpr-2027.txt) | TJPR, todo o Estado: feriados e suspensões de expediente | Decreto Judiciário nº 693/2026, arts. 1º a 3º |
| [`tjpr-2027-curitiba.txt`](calendarios/tjpr-2027-curitiba.txt) | 8/9, só no Município de Curitiba | Decreto Judiciário nº 693/2026, art. 1º |

```bash
prazos prazo 5 -d 2027-02-04 -c calendarios/tjpr-2027.txt -c calendarios/tjpr-2027-curitiba.txt
```

Para outro tribunal, ou para os feriados da sua comarca, crie um arquivo de texto com uma
linha por data ou intervalo. Veja [`calendarios/exemplo.txt`](calendarios/exemplo.txt).

```text
# AAAA-MM-DD[..AAAA-MM-DD]  tipo  motivo (cite a fonte)
2027-02-08 sem-expediente Carnaval (Resolução nº ... do tribunal)
2027-02-10 reduzido Quarta-feira de Cinzas, expediente a partir das 12h
2027-07-01..2027-07-05 suspensao Portaria nº ... (migração de sistema)
```

| Tipo | Efeito |
|---|---|
| `sem-expediente` | Não conta e não pode ser início nem vencimento (CPC, art. 216) |
| `suspensao` | Não conta (ex.: portaria de suspensão de prazos) |
| `reduzido` | Conta no meio do prazo; início ou vencimento nele são protraídos (CPC, art. 224, § 1º). Use também para indisponibilidade do sistema |

### Como biblioteca

```python
from datetime import date
from prazos_br import Calendario, calcular, ler_eventos, markdown

cal = Calendario(ler_eventos(open("meu-tribunal.txt", encoding="utf-8").read()))
r = calcular(15, cal, disponibilizacao=date(2027, 4, 15))
print(r.vencimento)        # 2027-05-10
print(markdown(r))         # memória de cálculo
```

## Regras aplicadas

| Regra | Fonte |
|---|---|
| Prazo em dias úteis | CPC, art. 219 |
| Sábados, domingos e dias sem expediente não são úteis | CPC, art. 216 |
| Exclui o dia do começo e inclui o do vencimento | CPC, art. 224, caput |
| Publicação no primeiro dia útil após a disponibilização no DJe | CPC, art. 224, § 2º |
| Contagem começa no primeiro dia útil após a publicação | CPC, art. 224, § 3º |
| Início e vencimento protraídos em dia de expediente reduzido | CPC, art. 224, § 1º |
| Suspensão de 20/12 a 20/1 | CPC, art. 220 (desligue com `--sem-art220`) |
| Feriados nacionais | Lei 662/1949, Lei 6.802/1980, Lei 14.759/2023 (20/11, a partir de 2024) |
| Sexta-feira da Paixão | Lei 9.093/1995, art. 2º |
| Feriados da Justiça Federal (`--federal`) | Lei 5.010/1966, art. 62 |
| Prazo em dobro (`--dobro`) | CPC, arts. 180, 183, 186 e 229 |
| Dígito verificador do número único | Resolução CNJ 65/2008 (módulo 97) |

**Ainda não cobre:** prazos em dias corridos (processo penal, prazos materiais), regras
próprias da CLT, os marcos do art. 231 do CPC (juntada do AR, do mandado etc.) e a
intimação pelo portal (Lei 11.419/2006, art. 5º). Estão no roteiro abaixo.

Quando a publicação ou a intimação cai dentro da suspensão do art. 220, há tribunais que
consideram o ato feito só depois de 20/1. A ferramenta adota a contagem mais cedo e
avisa.

## Roteiro

- [x] Calendário 2027 do TJPR (todo o Estado e Curitiba)
- [ ] Feriados locais das demais comarcas do TJPR (art. 4º do Decreto Judiciário nº 693/2026)
- [ ] Calendários de outros tribunais, com fonte, em `calendarios/` (contribuições bem-vindas)
- [ ] Modo trabalhista (CLT, arts. 775 e 775-A)
- [ ] Marcos de início do art. 231 do CPC
- [ ] Intimação pelo portal, com os 10 dias corridos da Lei 11.419/2006, art. 5º, § 3º
- [ ] Página web estática, sem instalar nada
- [ ] Publicação no PyPI

## Aviso

Ferramenta de apoio. Não substitui a conferência do calendário oficial do tribunal nem
o juízo profissional sobre o prazo aplicável. Confira antes de protocolar.

## Contribuir

Veja [CONTRIBUTING.md](CONTRIBUTING.md). A contribuição mais útil agora é o calendário
do seu tribunal, com o link para o ato que fixou cada data.

## English

`prazos-br` computes Brazilian civil-procedure deadlines (CPC) in business days and prints
a day-by-day audit trail citing the rule behind each counted or skipped day. It also
validates Brazilian unified case numbers (CNJ Resolution 65/2008). Built-in calendars hold
only federal-law holidays; court-specific days come from a plain-text file, so a missing
holiday can only make the computed deadline earlier, never later. MIT licensed.
