import random
from datetime import date, timedelta

import pytest

from prazos_br.calendario import Calendario, Evento, Tipo
from prazos_br.prazo import ErroPrazo, calcular, markdown, texto


def venc(dias, **kw):
    cal = kw.pop("cal", None)
    return calcular(dias, cal, **kw).vencimento


def local(*eventos):
    return Calendario([Evento(d, t, "teste") for d, t in eventos])


# Casos conferidos à mão no calendário de 2027 (1º de janeiro de 2027 é sexta-feira).

def test_semana_simples():
    assert venc(5, intimacao=date(2027, 3, 1)) == date(2027, 3, 8)


def test_disponibilizacao_publicacao_e_tiradentes():
    r = calcular(15, disponibilizacao=date(2027, 4, 15))
    assert r.publicacao == date(2027, 4, 16)
    assert r.inicio == date(2027, 4, 19)
    assert r.vencimento == date(2027, 5, 10)
    assert [p.contagem for p in r.passos if p.data == date(2027, 4, 21)] == [None]


def test_disponibilizacao_na_sexta_publica_na_segunda():
    r = calcular(1, disponibilizacao=date(2027, 3, 5))
    assert r.publicacao == date(2027, 3, 8)
    assert r.vencimento == date(2027, 3, 9)


def test_prazo_atravessa_a_suspensao_do_art_220():
    assert venc(3, intimacao=date(2027, 12, 16)) == date(2028, 1, 24)
    assert venc(5, intimacao=date(2027, 12, 17)) == date(2028, 1, 27)


def test_sem_art220_conta_dias_uteis_de_janeiro():
    cal = Calendario(suspensao_art220=False)
    # 17/12 sex (1), 20 seg (2), 21 (3), 22 (4), 23 (5)
    assert venc(5, intimacao=date(2027, 12, 16), cal=cal) == date(2027, 12, 23)


def test_publicacao_durante_a_suspensao_gera_aviso():
    r = calcular(1, disponibilizacao=date(2028, 1, 10))
    assert r.publicacao == date(2028, 1, 11)
    assert r.inicio == date(2028, 1, 21)
    assert any("suspensão" in a for a in r.avisos)


def test_feriado_local_empurra_o_vencimento():
    cal = local((date(2027, 3, 8), Tipo.SEM_EXPEDIENTE))
    assert venc(5, intimacao=date(2027, 3, 1), cal=cal) == date(2027, 3, 9)


def test_expediente_reduzido_no_vencimento_protrai():
    cal = local((date(2027, 3, 8), Tipo.REDUZIDO))
    r = calcular(5, cal, intimacao=date(2027, 3, 1))
    assert r.vencimento == date(2027, 3, 9)
    assert "protraído" in r.passos[-1].nota


def test_expediente_reduzido_no_inicio_protrai():
    cal = local((date(2027, 3, 2), Tipo.REDUZIDO))
    r = calcular(5, cal, intimacao=date(2027, 3, 1))
    assert r.inicio == date(2027, 3, 3)
    assert r.vencimento == date(2027, 3, 9)


def test_expediente_reduzido_no_meio_conta_normalmente():
    cal = local((date(2027, 3, 4), Tipo.REDUZIDO))
    assert venc(5, intimacao=date(2027, 3, 1), cal=cal) == date(2027, 3, 8)


def test_vencimento_protraido_para_depois_da_suspensao():
    cal = local((date(2027, 12, 17), Tipo.REDUZIDO))
    assert venc(1, intimacao=date(2027, 12, 16), cal=cal) == date(2028, 1, 21)


def test_justica_federal_carnaval():
    assert venc(2, intimacao=date(2027, 2, 5)) == date(2027, 2, 9)
    fed = Calendario(justica_federal=True)
    assert venc(2, intimacao=date(2027, 2, 5), cal=fed) == date(2027, 2, 11)


def test_prazo_em_dobro():
    r = calcular(5, intimacao=date(2027, 3, 1), dobro=True)
    assert r.dias_contados == 10
    assert r.vencimento == date(2027, 3, 15)
    assert any("dobro" in a for a in r.avisos)


def test_consciencia_negra():
    assert venc(1, intimacao=date(2024, 11, 19)) == date(2024, 11, 21)
    assert venc(1, intimacao=date(2023, 11, 17)) == date(2023, 11, 20)


def test_aviso_sem_calendario_local():
    sem = calcular(1, intimacao=date(2027, 3, 1))
    com = calcular(1, local((date(2027, 8, 1), Tipo.SEM_EXPEDIENTE)), intimacao=date(2027, 3, 1))
    assert any("calendário local" in a for a in sem.avisos)
    assert not any("calendário local" in a for a in com.avisos)


@pytest.mark.parametrize(
    "kw", [{}, {"intimacao": date(2027, 3, 1), "disponibilizacao": date(2027, 3, 1)}]
)
def test_exige_um_marco(kw):
    with pytest.raises(ErroPrazo):
        calcular(5, **kw)


def test_rejeita_prazo_zero():
    with pytest.raises(ErroPrazo):
        calcular(0, intimacao=date(2027, 3, 1))


def test_contagem_tem_exatamente_n_dias():
    r = calcular(30, disponibilizacao=date(2027, 11, 25), dobro=True)
    assert [p.contagem for p in r.passos if p.contagem] == list(range(1, 61))


def test_calendario_local_nunca_antecipa_o_vencimento():
    """Garantia do projeto: acrescentar dias ao calendário só adia ou mantém o vencimento."""
    rnd = random.Random(2027)
    base = date(2026, 1, 1)
    for _ in range(300):
        marco = base + timedelta(days=rnd.randrange(900))
        dias = rnd.choice([1, 5, 10, 15, 30])
        eventos = [
            Evento(marco + timedelta(days=rnd.randrange(1, 90)), rnd.choice(list(Tipo)), "x")
            for _ in range(rnd.randrange(1, 12))
        ]
        sem = venc(dias, intimacao=marco)
        com = venc(dias, intimacao=marco, cal=Calendario(eventos))
        assert com >= sem, (marco, dias, eventos)


def test_saidas_texto_e_markdown():
    r = calcular(15, disponibilizacao=date(2027, 4, 15))
    t = texto(r)
    assert "Vencimento:       10/05/2027 (segunda)" in t
    md = markdown(r)
    assert md.startswith("# Memória de cálculo do prazo")
    assert "| 10/05/2027 | segunda | 15 |" in md
