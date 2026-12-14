"""prazos-br: prazos processuais em dias úteis e números CNJ, com memória de cálculo."""

__version__ = "0.1.0"

from .calendario import Calendario, Evento, Tipo, ler_eventos, pascoa  # noqa: E402
from .cnj import digito_verificador, ler as ler_cnj, validar as validar_cnj  # noqa: E402
from .prazo import Resultado, calcular, markdown  # noqa: E402

__all__ = [
    "Calendario",
    "Evento",
    "Resultado",
    "Tipo",
    "calcular",
    "digito_verificador",
    "ler_cnj",
    "ler_eventos",
    "markdown",
    "pascoa",
    "validar_cnj",
]
