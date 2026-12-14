"""Numeração única de processos (Resolução CNJ nº 65/2008): NNNNNNN-DD.AAAA.J.TR.OOOO."""

from __future__ import annotations

import re
from dataclasses import dataclass

_UFS = (
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
    "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SE", "SP", "TO",
)
UF_POR_CODIGO = {f"{i:02d}": uf for i, uf in enumerate(_UFS, start=1)}

SEGMENTOS = {
    "1": "Supremo Tribunal Federal",
    "2": "Conselho Nacional de Justiça",
    "3": "Superior Tribunal de Justiça",
    "4": "Justiça Federal",
    "5": "Justiça do Trabalho",
    "6": "Justiça Eleitoral",
    "7": "Justiça Militar da União",
    "8": "Justiça dos Estados e do Distrito Federal",
    "9": "Justiça Militar Estadual",
}

_FORMATO = re.compile(r"^(\d{7})-?(\d{2})\.?(\d{4})\.?(\d)\.?(\d{2})\.?(\d{4})$")


class ErroCNJ(ValueError):
    pass


@dataclass(frozen=True)
class NumeroCNJ:
    sequencial: str
    dv: str
    ano: str
    segmento: str
    tribunal: str
    origem: str

    @property
    def formatado(self) -> str:
        return f"{self.sequencial}-{self.dv}.{self.ano}.{self.segmento}.{self.tribunal}.{self.origem}"

    @property
    def valido(self) -> bool:
        return self.dv == digito_verificador(
            self.sequencial, self.ano, self.segmento, self.tribunal, self.origem
        )

    @property
    def nome_segmento(self) -> str:
        return SEGMENTOS.get(self.segmento, "segmento desconhecido")

    @property
    def nome_tribunal(self) -> str | None:
        return nome_tribunal(self.segmento, self.tribunal)


def digito_verificador(sequencial: str, ano: str, segmento: str, tribunal: str, origem: str) -> str:
    """Dígito verificador pelo módulo 97 (ISO 7064), como no anexo da Resolução CNJ 65/2008."""
    base = f"{sequencial:0>7}{ano:0>4}{segmento}{tribunal:0>2}{origem:0>4}"
    if not base.isdigit() or len(base) != 18:
        raise ErroCNJ("Partes do número em formato inválido.")
    return f"{98 - (int(base) * 100) % 97:02d}"


def ler(numero: str) -> NumeroCNJ:
    """Lê um número com ou sem pontuação. Não verifica o dígito: use ``.valido``."""
    limpo = re.sub(r"\s", "", numero)
    m = _FORMATO.match(limpo)
    if not m:
        raise ErroCNJ(
            f"{numero!r} não está no formato NNNNNNN-DD.AAAA.J.TR.OOOO (20 dígitos)."
        )
    return NumeroCNJ(*m.groups())


def validar(numero: str) -> bool:
    try:
        return ler(numero).valido
    except ErroCNJ:
        return False


def nome_tribunal(segmento: str, tribunal: str) -> str | None:
    """Nome do tribunal a partir de J e TR, quando a combinação é conhecida."""
    t = int(tribunal) if tribunal.isdigit() else -1
    uf = UF_POR_CODIGO.get(tribunal)
    if segmento in {"1", "2", "3"}:
        return SEGMENTOS[segmento] if t == 0 else None
    if segmento == "4":
        if t == 90:
            return "Conselho da Justiça Federal"
        return f"Tribunal Regional Federal da {t}ª Região" if 1 <= t <= 6 else None
    if segmento == "5":
        if t == 0:
            return "Tribunal Superior do Trabalho"
        if t == 90:
            return "Conselho Superior da Justiça do Trabalho"
        return f"Tribunal Regional do Trabalho da {t}ª Região" if 1 <= t <= 24 else None
    if segmento == "6":
        if t == 0:
            return "Tribunal Superior Eleitoral"
        return f"Tribunal Regional Eleitoral ({uf})" if uf else None
    if segmento == "7":
        if t == 0:
            return "Superior Tribunal Militar"
        return f"{t}ª Circunscrição Judiciária Militar" if 1 <= t <= 12 else None
    if segmento == "8":
        return f"Tribunal de Justiça ({uf})" if uf else None
    if segmento == "9":
        return {"13": "Tribunal de Justiça Militar (MG)", "21": "Tribunal de Justiça Militar (RS)",
                "26": "Tribunal de Justiça Militar (SP)"}.get(tribunal)
    return None


def descrever(numero: str) -> str:
    n = ler(numero)
    linhas = [f"Número:     {n.formatado}"]
    if n.valido:
        linhas.append("Dígito:     válido")
    else:
        esperado = digito_verificador(n.sequencial, n.ano, n.segmento, n.tribunal, n.origem)
        linhas.append(f"Dígito:     INVÁLIDO (informado {n.dv}, esperado {esperado})")
    linhas.append(f"Ano:        {n.ano}")
    linhas.append(f"Segmento:   {n.segmento} – {n.nome_segmento}")
    trib = n.nome_tribunal
    linhas.append(f"Tribunal:   {n.tribunal} – {trib or 'combinação não reconhecida'}")
    origem = "competência originária do tribunal" if n.origem == "0000" else "unidade de origem"
    linhas.append(f"Origem:     {n.origem} ({origem})")
    return "\n".join(linhas)
