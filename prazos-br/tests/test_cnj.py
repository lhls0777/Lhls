import random

import pytest

from prazos_br.cli import main
from prazos_br.cnj import ErroCNJ, digito_verificador, ler, nome_tribunal, validar


def test_propriedade_iso_7064_mod_97():
    """Com o dígito calculado, o número inteiro deixa resto 1 na divisão por 97."""
    rnd = random.Random(65)
    for _ in range(500):
        n = f"{rnd.randrange(10**7):07d}"
        a = str(rnd.randrange(1990, 2030))
        j = str(rnd.randrange(1, 10))
        tr = f"{rnd.randrange(100):02d}"
        o = f"{rnd.randrange(10**4):04d}"
        dv = digito_verificador(n, a, j, tr, o)
        assert int(n + a + j + tr + o + dv) % 97 == 1
        assert validar(f"{n}-{dv}.{a}.{j}.{tr}.{o}")
        assert validar(f"{n}{dv}{a}{j}{tr}{o}")


def test_digito_errado_e_invalido():
    n = "0001234"
    dv = digito_verificador(n, "2027", "8", "16", "0001")
    errado = f"{(int(dv) + 1) % 100:02d}"
    assert not validar(f"{n}-{errado}.2027.8.16.0001")


@pytest.mark.parametrize("entrada", ["123", "0001234-51.2027.8.16.001", "abc", ""])
def test_formato_invalido(entrada):
    assert not validar(entrada)
    with pytest.raises(ErroCNJ):
        ler(entrada)


@pytest.mark.parametrize(
    "j, tr, nome",
    [
        ("8", "16", "Tribunal de Justiça (PR)"),
        ("8", "26", "Tribunal de Justiça (SP)"),
        ("8", "07", "Tribunal de Justiça (DF)"),
        ("4", "04", "Tribunal Regional Federal da 4ª Região"),
        ("5", "09", "Tribunal Regional do Trabalho da 9ª Região"),
        ("6", "16", "Tribunal Regional Eleitoral (PR)"),
        ("9", "21", "Tribunal de Justiça Militar (RS)"),
        ("3", "00", "Superior Tribunal de Justiça"),
        ("8", "99", None),
        ("4", "07", None),
    ],
)
def test_nome_tribunal(j, tr, nome):
    assert nome_tribunal(j, tr) == nome


def test_cli_cnj(capsys):
    dv = digito_verificador("0001234", "2027", "8", "16", "0001")
    assert main(["cnj", f"0001234-{dv}.2027.8.16.0001"]) == 0
    assert "Tribunal de Justiça (PR)" in capsys.readouterr().out
    assert main(["cnj", f"0001234-{(int(dv) + 1) % 100:02d}.2027.8.16.0001"]) == 1
    assert main(["cnj", "--dv", "1234", "2027", "8", "16", "1"]) == 0
    assert capsys.readouterr().out.strip().endswith(f"0001234-{dv}.2027.8.16.0001")


def test_cli_prazo(capsys, tmp_path):
    cal = tmp_path / "local.txt"
    cal.write_text("2027-05-10 sem-expediente Feriado municipal\n", encoding="utf-8")
    md = tmp_path / "memoria.md"
    assert main(["prazo", "15", "-d", "15/04/2027", "-c", str(cal), "--md", str(md)]) == 0
    out = capsys.readouterr().out
    assert "Vencimento:       11/05/2027 (terça)" in out
    assert "Feriado municipal" in md.read_text(encoding="utf-8")
    with pytest.raises(SystemExit):
        main(["prazo", "15", "-i", "2027-02-30"])
    capsys.readouterr()
    assert main(["prazo", "15", "-i", "2027-03-01", "-c", str(tmp_path / "nao-existe.txt")]) == 2
