"""Contagem de prazos processuais em dias úteis (CPC, arts. 219, 220 e 224)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .calendario import Calendario, Tipo

DIAS_SEMANA = ("segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo")
_LIMITE_DIAS = 3650


@dataclass(frozen=True)
class Passo:
    data: date
    contagem: int | None
    """Número do dia útil contado, ou None quando o dia não entra na contagem."""
    nota: str = ""


@dataclass
class Resultado:
    dias: int
    dias_contados: int
    dia_do_comeco: date
    inicio: date
    vencimento: date
    disponibilizacao: date | None = None
    publicacao: date | None = None
    passos: list[Passo] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)


class ErroPrazo(ValueError):
    pass


def _nao_conta(cal: Calendario, d: date) -> str | None:
    return cal.motivo(d, Tipo.SEM_EXPEDIENTE, Tipo.SUSPENSAO)


def calcular(
    dias: int,
    calendario: Calendario | None = None,
    *,
    intimacao: date | None = None,
    disponibilizacao: date | None = None,
    dobro: bool = False,
) -> Resultado:
    """Calcula o vencimento de um prazo processual contado em dias úteis.

    Informe ``disponibilizacao`` (data em que o ato saiu no Diário da Justiça
    eletrônico) ou ``intimacao`` (dia do começo: intimação, juntada, ciência etc.).
    """
    if (intimacao is None) == (disponibilizacao is None):
        raise ErroPrazo("Informe a data de intimação ou a de disponibilização, e apenas uma delas.")
    if not 1 <= dias <= _LIMITE_DIAS:
        raise ErroPrazo(f"O prazo deve ter entre 1 e {_LIMITE_DIAS} dias.")

    cal = calendario or Calendario()
    passos: list[Passo] = []
    avisos: list[str] = []
    publicacao = None

    if disponibilizacao is not None:
        passos.append(Passo(disponibilizacao, None, "Disponibilização no Diário da Justiça eletrônico"))
        d = disponibilizacao + timedelta(days=1)
        while (motivo := cal.motivo(d, Tipo.SEM_EXPEDIENTE)) is not None:
            passos.append(Passo(d, None, motivo))
            d += timedelta(days=1)
        publicacao = d
        passos.append(
            Passo(
                d,
                None,
                "Publicação: primeiro dia útil após a disponibilização (CPC, art. 224, § 2º); "
                "dia do começo, excluído (art. 224, caput)",
            )
        )
        comeco = publicacao
    else:
        comeco = intimacao  # type: ignore[assignment]
        passos.append(Passo(comeco, None, "Dia do começo (intimação), excluído (CPC, art. 224, caput)"))
        if (motivo := cal.motivo(comeco, Tipo.SEM_EXPEDIENTE)) is not None:
            avisos.append(
                f"A intimação informada caiu em dia sem expediente ({motivo}). "
                "Confira se o ato deve ser considerado feito no primeiro dia útil seguinte; "
                "o cálculo usou a data informada."
            )

    if cal.suspensao(comeco) is not None:
        avisos.append(
            "O dia do começo caiu em período de suspensão de prazos. Há tribunais que consideram "
            "a intimação feita só no primeiro dia útil após a suspensão, o que adiaria o vencimento "
            "em um dia útil. O cálculo adota a contagem mais cedo."
        )

    total = dias * 2 if dobro else dias
    d = comeco + timedelta(days=1)
    contados = 0
    inicio: date | None = None
    while contados < total:
        motivo = _nao_conta(cal, d)
        if motivo is not None:
            passos.append(Passo(d, None, motivo))
        elif contados == 0 and (red := cal.motivo(d, Tipo.REDUZIDO)) is not None:
            passos.append(Passo(d, None, f"{red}: início protraído (CPC, art. 224, § 1º)"))
        else:
            contados += 1
            nota = ""
            if contados == 1:
                inicio = d
                nota = "Início da contagem (CPC, art. 224, § 3º)"
            passos.append(Passo(d, contados, nota))
        d += timedelta(days=1)

    vencimento = d - timedelta(days=1)
    if (red := cal.motivo(vencimento, Tipo.REDUZIDO)) is not None:
        ultimo = passos[-1]
        passos[-1] = Passo(
            ultimo.data, ultimo.contagem, f"{red}: vencimento protraído (CPC, art. 224, § 1º)"
        )
        while True:
            motivo = cal.motivo(d, Tipo.SEM_EXPEDIENTE, Tipo.SUSPENSAO, Tipo.REDUZIDO)
            if motivo is None:
                break
            passos.append(Passo(d, None, motivo))
            d += timedelta(days=1)
        vencimento = d
        passos.append(Passo(d, None, "Vencimento protraído para o primeiro dia útil seguinte"))

    if dobro:
        avisos.append(
            f"Prazo em dobro: {dias} dias contados como {total}. Confira se a hipótese se aplica "
            "(CPC, arts. 180, 183, 186 ou 229; no art. 229 não há dobra em autos eletrônicos, § 2º)."
        )
    if not cal.tem_eventos_locais:
        avisos.append(
            "Nenhum calendário local carregado: feriados estaduais e municipais, Carnaval fora da "
            "Justiça Federal e portarias do tribunal não foram considerados. Sem eles, o vencimento "
            "real pode ser posterior a este, nunca anterior."
        )

    assert inicio is not None
    return Resultado(
        dias=dias,
        dias_contados=total,
        dia_do_comeco=comeco,
        inicio=inicio,
        vencimento=vencimento,
        disponibilizacao=disponibilizacao,
        publicacao=publicacao,
        passos=passos,
        avisos=avisos,
    )


# --- Saída ------------------------------------------------------------------------


def br(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def com_semana(d: date) -> str:
    return f"{br(d)} ({DIAS_SEMANA[d.weekday()]})"


def resumo(res: Resultado) -> list[str]:
    linhas = []
    if res.disponibilizacao:
        linhas.append(f"Disponibilização: {com_semana(res.disponibilizacao)}")
        linhas.append(f"Publicação:       {com_semana(res.publicacao)}")  # type: ignore[arg-type]
    else:
        linhas.append(f"Intimação:        {com_semana(res.dia_do_comeco)}")
    prazo = f"{res.dias} dias úteis"
    if res.dias_contados != res.dias:
        prazo += f" em dobro ({res.dias_contados})"
    linhas.append(f"Prazo:            {prazo}")
    linhas.append(f"Início:           {com_semana(res.inicio)}")
    linhas.append(f"Vencimento:       {com_semana(res.vencimento)}")
    return linhas


def texto(res: Resultado, *, detalhado: bool = True) -> str:
    out = resumo(res)
    if detalhado:
        out += ["", "Memória de cálculo:"]
        for p in res.passos:
            n = f"{p.contagem:>4}" if p.contagem is not None else "   -"
            out.append(f"  {com_semana(p.data):<24} {n}  {p.nota}".rstrip())
    if res.avisos:
        out += ["", "Avisos:"]
        out += [f"  - {a}" for a in res.avisos]
    return "\n".join(out)


def markdown(res: Resultado, titulo: str = "Memória de cálculo do prazo") -> str:
    out = [f"# {titulo}", ""]
    out += [f"- {linha.split(':', 1)[0]}: **{linha.split(':', 1)[1].strip()}**" for linha in resumo(res)]
    out += ["", "| Data | Dia | Contagem | Observação |", "|---|---|---:|---|"]
    for p in res.passos:
        n = str(p.contagem) if p.contagem is not None else "–"
        nota = p.nota.replace("|", "\\|")
        out.append(f"| {br(p.data)} | {DIAS_SEMANA[p.data.weekday()]} | {n} | {nota} |")
    if res.avisos:
        out += ["", "## Avisos", ""]
        out += [f"- {a}" for a in res.avisos]
    out += [
        "",
        "_Gerado por prazos-br. Ferramenta de apoio: confira o calendário do tribunal antes de protocolar._",
        "",
    ]
    return "\n".join(out)
