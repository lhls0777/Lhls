from datetime import date
from pathlib import Path

import pytest

from prazos_br.calendario import Calendario, Tipo, carregar_arquivos, ler_eventos
from prazos_br.prazo import calcular

PASTA = Path(__file__).resolve().parents[1] / "calendarios"


@pytest.mark.parametrize("arquivo", sorted(PASTA.glob("*.txt")), ids=lambda p: p.name)
def test_todo_calendario_publicado_e_valido(arquivo):
    eventos = ler_eventos(arquivo.read_text(encoding="utf-8"), origem=arquivo.name)
    assert eventos
    if arquivo.name != "exemplo.txt":
        assert all(e.motivo and "linha" not in e.motivo for e in eventos), "cite a fonte em cada linha"


def test_tjpr_2027_dias_e_dias_da_semana():
    eventos = carregar_arquivos([PASTA / "tjpr-2027.txt"])
    datas = {e.data for e in eventos}
    assert len(datas) == 21
    assert all(e.tipo is Tipo.SEM_EXPEDIENTE and e.data.year == 2027 for e in eventos)
    # Dias da semana conforme o decreto
    assert date(2027, 2, 8).weekday() == 0  # véspera de Carnaval, segunda
    assert date(2027, 10, 29).weekday() == 4  # Dia do Funcionário Público, sexta
    assert date(2027, 12, 17).weekday() == 4  # Dia da Justiça, sexta
    assert date(2027, 9, 8) not in datas  # só Curitiba, em arquivo próprio


def test_tjpr_2027_carnaval_no_prazo():
    cal = Calendario(carregar_arquivos([PASTA / "tjpr-2027.txt"]))
    # Disponibilizado qui 4/2, publicado sex 5/2; 8 e 9/2 sem expediente
    r = calcular(5, cal, disponibilizacao=date(2027, 2, 4))
    assert r.publicacao == date(2027, 2, 5)
    assert r.inicio == date(2027, 2, 10)
    assert r.vencimento == date(2027, 2, 16)


def test_tjpr_2027_curitiba_soma_o_8_de_setembro():
    so_estado = Calendario(carregar_arquivos([PASTA / "tjpr-2027.txt"]))
    curitiba = Calendario(
        carregar_arquivos([PASTA / "tjpr-2027.txt", PASTA / "tjpr-2027-curitiba.txt"])
    )
    # Intimação sex 3/9: 6/9 suspenso, 7/9 feriado; 8/9 feriado só em Curitiba
    assert calcular(1, so_estado, intimacao=date(2027, 9, 3)).vencimento == date(2027, 9, 8)
    assert calcular(1, curitiba, intimacao=date(2027, 9, 3)).vencimento == date(2027, 9, 9)
