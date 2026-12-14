"""Calendário forense: dias sem expediente, suspensões de prazo e expediente reduzido.

Regra de projeto: o calendário embutido só contém o que decorre de lei federal ou do
CPC. Tudo o que depende do tribunal (feriados estaduais e municipais, Carnaval na
Justiça Estadual, portarias de suspensão, indisponibilidade do sistema) entra por
arquivo. Faltando um dia no calendário, ele é contado como útil, e o vencimento
calculado fica igual ou anterior ao real, nunca posterior.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Iterable


class Tipo(str, Enum):
    SEM_EXPEDIENTE = "sem-expediente"
    """Dia não útil: não conta e não pode ser início nem vencimento."""

    SUSPENSAO = "suspensao"
    """Prazo suspenso (ex.: art. 220 do CPC). Não conta."""

    REDUZIDO = "reduzido"
    """Expediente iniciado depois ou encerrado antes da hora normal, ou sistema
    indisponível. Conta no meio do prazo, mas início e vencimento que caiam nele
    são protraídos (art. 224, § 1º, do CPC)."""


@dataclass(frozen=True)
class Evento:
    data: date
    tipo: Tipo
    motivo: str


def pascoa(ano: int) -> date:
    """Domingo de Páscoa no calendário gregoriano (algoritmo de Meeus/Jones/Butcher)."""
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes, dia = divmod(h + l - 7 * m + 114, 31)
    return date(ano, mes, dia + 1)


def feriados_nacionais(ano: int) -> list[Evento]:
    """Feriados declarados em lei federal, mais a Sexta-feira da Paixão."""
    sem = Tipo.SEM_EXPEDIENTE
    eventos = [
        Evento(date(ano, 1, 1), sem, "Confraternização Universal (Lei 662/1949)"),
        Evento(date(ano, 4, 21), sem, "Tiradentes (Lei 662/1949)"),
        Evento(date(ano, 5, 1), sem, "Dia do Trabalho (Lei 662/1949)"),
        Evento(date(ano, 9, 7), sem, "Independência (Lei 662/1949)"),
        Evento(date(ano, 10, 12), sem, "Nossa Senhora Aparecida (Lei 6.802/1980)"),
        Evento(date(ano, 11, 2), sem, "Finados (Lei 662/1949)"),
        Evento(date(ano, 11, 15), sem, "Proclamação da República (Lei 662/1949)"),
        Evento(date(ano, 12, 25), sem, "Natal (Lei 662/1949)"),
        Evento(
            pascoa(ano) - timedelta(days=2),
            sem,
            "Sexta-feira da Paixão (Lei 9.093/1995, art. 2º)",
        ),
    ]
    if ano >= 2024:
        eventos.append(
            Evento(
                date(ano, 11, 20),
                sem,
                "Dia Nacional de Zumbi e da Consciência Negra (Lei 14.759/2023)",
            )
        )
    return eventos


def feriados_justica_federal(ano: int) -> list[Evento]:
    """Feriados da Justiça Federal e dos Tribunais Superiores (Lei 5.010/1966, art. 62)."""
    sem = Tipo.SEM_EXPEDIENTE
    p = pascoa(ano)
    eventos = [
        Evento(p - timedelta(days=48), sem, "Segunda-feira de Carnaval (Lei 5.010/1966, art. 62, III)"),
        Evento(p - timedelta(days=47), sem, "Terça-feira de Carnaval (Lei 5.010/1966, art. 62, III)"),
        Evento(p - timedelta(days=4), sem, "Quarta-feira da Semana Santa (Lei 5.010/1966, art. 62, II)"),
        Evento(p - timedelta(days=3), sem, "Quinta-feira da Semana Santa (Lei 5.010/1966, art. 62, II)"),
        Evento(date(ano, 8, 11), sem, "11 de agosto (Lei 5.010/1966, art. 62, IV)"),
        Evento(date(ano, 11, 1), sem, "Dia de Todos os Santos (Lei 5.010/1966, art. 62, IV)"),
        Evento(date(ano, 12, 8), sem, "8 de dezembro (Lei 5.010/1966, art. 62, IV)"),
    ]
    recesso = "Recesso da Justiça Federal, 20/12 a 6/1 (Lei 5.010/1966, art. 62, I)"
    eventos += [Evento(date(ano, 1, d), sem, recesso) for d in range(1, 7)]
    eventos += [Evento(date(ano, 12, d), sem, recesso) for d in range(20, 32)]
    return eventos


def em_suspensao_art220(d: date) -> bool:
    """CPC, art. 220: suspende-se o curso do prazo de 20 de dezembro a 20 de janeiro, inclusive."""
    return (d.month == 12 and d.day >= 20) or (d.month == 1 and d.day <= 20)


MOTIVO_ART220 = "Suspensão de prazos de 20/12 a 20/1 (CPC, art. 220)"
_PRIORIDADE = {Tipo.SEM_EXPEDIENTE: 0, Tipo.SUSPENSAO: 1, Tipo.REDUZIDO: 2}


class Calendario:
    """Reúne as regras embutidas e os eventos locais carregados de arquivo."""

    def __init__(
        self,
        eventos: Iterable[Evento] = (),
        *,
        justica_federal: bool = False,
        suspensao_art220: bool = True,
    ) -> None:
        self.justica_federal = justica_federal
        self.suspensao_art220 = suspensao_art220
        self._locais: dict[date, list[Evento]] = {}
        for ev in eventos:
            self._locais.setdefault(ev.data, []).append(ev)

    @property
    def tem_eventos_locais(self) -> bool:
        return bool(self._locais)

    def eventos(self, d: date) -> list[Evento]:
        """Todos os eventos do dia, do mais restritivo ao menos restritivo."""
        evs: list[Evento] = []
        if d.weekday() == 5:
            evs.append(Evento(d, Tipo.SEM_EXPEDIENTE, "Sábado (CPC, art. 216)"))
        elif d.weekday() == 6:
            evs.append(Evento(d, Tipo.SEM_EXPEDIENTE, "Domingo (CPC, art. 216)"))
        evs += _por_data(d.year, self.justica_federal).get(d, [])
        if self.suspensao_art220 and em_suspensao_art220(d):
            evs.append(Evento(d, Tipo.SUSPENSAO, MOTIVO_ART220))
        evs += self._locais.get(d, [])
        return sorted(evs, key=lambda e: _PRIORIDADE[e.tipo])

    def _primeiro(self, d: date, tipo: Tipo) -> Evento | None:
        return next((e for e in self.eventos(d) if e.tipo is tipo), None)

    def sem_expediente(self, d: date) -> Evento | None:
        return self._primeiro(d, Tipo.SEM_EXPEDIENTE)

    def suspensao(self, d: date) -> Evento | None:
        return self._primeiro(d, Tipo.SUSPENSAO)

    def reduzido(self, d: date) -> Evento | None:
        return self._primeiro(d, Tipo.REDUZIDO)

    def motivo(self, d: date, *tipos: Tipo) -> str | None:
        """Motivos do dia, dos tipos pedidos, unidos por '; ' (None se não houver)."""
        vistos: list[str] = []
        for e in self.eventos(d):
            if e.tipo in tipos and e.motivo not in vistos:
                vistos.append(e.motivo)
        return "; ".join(vistos) or None

    def eh_util(self, d: date) -> bool:
        """Dia com expediente forense (pode estar em período de suspensão)."""
        return self.sem_expediente(d) is None


@lru_cache(maxsize=64)
def _por_data(ano: int, justica_federal: bool) -> dict[date, list[Evento]]:
    evs = feriados_nacionais(ano)
    if justica_federal:
        evs += feriados_justica_federal(ano)
    out: dict[date, list[Evento]] = {}
    for ev in evs:
        out.setdefault(ev.data, []).append(ev)
    return out


# --- Arquivo de calendário local -------------------------------------------------

_LINHA = re.compile(
    r"^(?P<ini>\d{4}-\d{2}-\d{2})(?:\.\.(?P<fim>\d{4}-\d{2}-\d{2}))?"
    r"\s+(?P<tipo>sem-expediente|suspensao|suspensão|reduzido)"
    r"(?:\s+(?P<motivo>.+))?$"
)


class ErroCalendario(ValueError):
    pass


def ler_eventos(texto: str, origem: str = "calendário") -> list[Evento]:
    """Lê eventos no formato de uma linha por data ou intervalo.

    Exemplos::

        # comentário
        2027-02-08 sem-expediente Carnaval (Resolução do tribunal nº ...)
        2027-02-10 reduzido Quarta-feira de Cinzas, expediente a partir das 12h
        2027-07-01..2027-07-05 suspensao Portaria nº ... (migração de sistema)
    """
    eventos: list[Evento] = []
    for n, bruta in enumerate(texto.splitlines(), start=1):
        linha = bruta.split("#", 1)[0].strip()
        if not linha:
            continue
        m = _LINHA.match(linha)
        if not m:
            raise ErroCalendario(
                f"{origem}, linha {n}: formato inválido: {bruta.strip()!r}. "
                "Use 'AAAA-MM-DD tipo motivo' ou 'AAAA-MM-DD..AAAA-MM-DD tipo motivo', "
                "com tipo sem-expediente, suspensao ou reduzido."
            )
        try:
            ini = date.fromisoformat(m["ini"])
            fim = date.fromisoformat(m["fim"]) if m["fim"] else ini
        except ValueError as exc:
            raise ErroCalendario(f"{origem}, linha {n}: data inválida ({exc}).") from None
        if fim < ini:
            raise ErroCalendario(f"{origem}, linha {n}: o intervalo termina antes de começar.")
        tipo = Tipo(m["tipo"].replace("ã", "a"))
        motivo = (m["motivo"] or "").strip() or f"{origem}, linha {n}"
        d = ini
        while d <= fim:
            eventos.append(Evento(d, tipo, motivo))
            d += timedelta(days=1)
    return eventos


def carregar_arquivos(caminhos: Iterable[str | Path]) -> list[Evento]:
    eventos: list[Evento] = []
    for c in caminhos:
        p = Path(c)
        eventos += ler_eventos(p.read_text(encoding="utf-8"), origem=p.name)
    return eventos
