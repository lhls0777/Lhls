"""Linha de comando: ``prazos prazo ...`` e ``prazos cnj ...``."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .calendario import Calendario, ErroCalendario, carregar_arquivos
from .cnj import ErroCNJ, descrever, digito_verificador
from .prazo import ErroPrazo, calcular, markdown, texto


def _data(valor: str) -> date:
    for fmt in ("iso", "br"):
        try:
            if fmt == "iso":
                return date.fromisoformat(valor)
            d, m, a = valor.split("/")
            return date(int(a), int(m), int(d))
        except ValueError:
            continue
    raise argparse.ArgumentTypeError(f"data inválida: {valor!r} (use AAAA-MM-DD ou DD/MM/AAAA)")


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="prazos",
        description="Prazos processuais em dias úteis (CPC) e números CNJ, com memória de cálculo.",
    )
    p.add_argument("--version", action="version", version=f"prazos-br {__version__}")
    sub = p.add_subparsers(dest="comando", required=True)

    pz = sub.add_parser("prazo", help="calcula o vencimento de um prazo em dias úteis")
    pz.add_argument("dias", type=int, help="quantidade de dias do prazo (ex.: 15)")
    marco = pz.add_mutually_exclusive_group(required=True)
    marco.add_argument("-d", "--disponibilizacao", type=_data, metavar="DATA",
                       help="data de disponibilização no Diário da Justiça eletrônico")
    marco.add_argument("-i", "--intimacao", type=_data, metavar="DATA",
                       help="dia do começo (intimação, juntada, ciência)")
    pz.add_argument("-c", "--calendario", action="append", default=[], metavar="ARQUIVO",
                    help="arquivo com feriados e suspensões do tribunal (pode repetir)")
    pz.add_argument("--federal", action="store_true",
                    help="inclui os feriados da Justiça Federal (Lei 5.010/1966, art. 62)")
    pz.add_argument("--sem-art220", action="store_true",
                    help="não aplica a suspensão de 20/12 a 20/1 do art. 220 do CPC")
    pz.add_argument("--dobro", action="store_true", help="conta o prazo em dobro")
    pz.add_argument("--curto", action="store_true", help="mostra só o resumo")
    pz.add_argument("--md", type=Path, metavar="ARQUIVO",
                    help="salva a memória de cálculo em Markdown")

    cj = sub.add_parser("cnj", help="valida e descreve um número de processo CNJ")
    cj.add_argument("numero", nargs="?", help="ex.: 0001234-56.2027.8.16.0001")
    cj.add_argument("--dv", nargs=5, metavar=("NNNNNNN", "AAAA", "J", "TR", "OOOO"),
                    help="calcula o dígito verificador a partir das demais partes")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.comando == "prazo":
            cal = Calendario(
                carregar_arquivos(args.calendario),
                justica_federal=args.federal,
                suspensao_art220=not args.sem_art220,
            )
            res = calcular(
                args.dias,
                cal,
                intimacao=args.intimacao,
                disponibilizacao=args.disponibilizacao,
                dobro=args.dobro,
            )
            print(texto(res, detalhado=not args.curto))
            if args.md:
                args.md.write_text(markdown(res), encoding="utf-8")
                print(f"\nMemória de cálculo salva em {args.md}")
            return 0

        if args.dv:
            n, a, j, tr, o = args.dv
            dv = digito_verificador(n, a, j, tr, o)
            print(f"{n:0>7}-{dv}.{a}.{j}.{tr:0>2}.{o:0>4}")
            return 0
        if not args.numero:
            print("Informe o número do processo ou use --dv.", file=sys.stderr)
            return 2
        saida = descrever(args.numero)
        print(saida)
        return 0 if "INVÁLIDO" not in saida else 1
    except (ErroPrazo, ErroCalendario, ErroCNJ, OSError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
