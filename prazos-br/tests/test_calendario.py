from datetime import date

import pytest

from prazos_br.calendario import (
    Calendario,
    ErroCalendario,
    Tipo,
    em_suspensao_art220,
    ler_eventos,
    pascoa,
)


@pytest.mark.parametrize(
    "ano, esperado",
    [
        (2000, date(2000, 4, 23)),
        (2019, date(2019, 4, 21)),
        (2024, date(2024, 3, 31)),
        (2025, date(2025, 4, 20)),
        (2026, date(2026, 4, 5)),
        (2027, date(2027, 3, 28)),
        (2028, date(2028, 4, 16)),
    ],
)
def test_pascoa(ano, esperado):
    assert pascoa(ano) == esperado


def test_feriados_nacionais_fixos_e_moveis():
    cal = Calendario()
    for d in [date(2027, 4, 21), date(2027, 9, 7), date(2027, 10, 12), date(2027, 11, 15)]:
        assert not cal.eh_util(d)
    assert not cal.eh_util(date(2027, 3, 26))  # Sexta-feira da Paixão
    assert cal.eh_util(date(2027, 2, 9))  # Carnaval não é feriado nacional


def test_consciencia_negra_so_a_partir_de_2024():
    cal = Calendario()
    assert cal.eh_util(date(2023, 11, 20))
    assert not cal.eh_util(date(2024, 11, 20))
    assert "14.759" in cal.motivo(date(2025, 11, 20), Tipo.SEM_EXPEDIENTE)


def test_justica_federal_lei_5010():
    fed = Calendario(justica_federal=True)
    for d in [
        date(2027, 2, 8),  # segunda de Carnaval
        date(2027, 2, 9),  # terça de Carnaval
        date(2027, 3, 24),  # quarta da Semana Santa
        date(2027, 3, 25),  # quinta da Semana Santa
        date(2027, 8, 11),
        date(2027, 11, 1),
        date(2027, 12, 8),
        date(2027, 12, 20),
        date(2028, 1, 6),
    ]:
        assert not fed.eh_util(d), d
    assert fed.eh_util(date(2028, 1, 7))
    assert Calendario().eh_util(date(2027, 8, 11))


def test_limites_do_art_220():
    assert not em_suspensao_art220(date(2027, 12, 19))
    assert em_suspensao_art220(date(2027, 12, 20))
    assert em_suspensao_art220(date(2028, 1, 20))
    assert not em_suspensao_art220(date(2028, 1, 21))
    assert Calendario(suspensao_art220=False).suspensao(date(2028, 1, 10)) is None


def test_motivos_somados_no_mesmo_dia():
    motivo = Calendario().motivo(date(2027, 5, 1), Tipo.SEM_EXPEDIENTE)
    assert "Sábado" in motivo and "Dia do Trabalho" in motivo


def test_ler_eventos_com_intervalo_e_comentarios():
    texto = """
    # calendário de teste
    2027-02-08 sem-expediente Carnaval
    2027-02-10 reduzido Cinzas   # comentário no fim
    2027-07-01..2027-07-03 suspensão Portaria 1/2027
    2027-08-01 sem-expediente
    """
    evs = ler_eventos(texto, origem="teste.txt")
    assert [e.data.day for e in evs if e.tipo is Tipo.SUSPENSAO] == [1, 2, 3]
    assert evs[0].motivo == "Carnaval"
    assert evs[1].tipo is Tipo.REDUZIDO and evs[1].motivo == "Cinzas"
    assert evs[-1].motivo == "teste.txt, linha 6"


@pytest.mark.parametrize(
    "linha",
    ["2027-02-30 sem-expediente x", "08/02/2027 sem-expediente", "2027-02-08 feriado",
     "2027-02-10..2027-02-01 suspensao x"],
)
def test_ler_eventos_rejeita_linhas_invalidas(linha):
    with pytest.raises(ErroCalendario):
        ler_eventos(linha)
