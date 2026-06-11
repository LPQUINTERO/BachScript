#  bach_token.py  –  Definición de tipos de token y clase Token
# ==============================================================
#
# BachScript: lenguaje para arreglos corales a cuatro voces (SATB).
#   - Estructura: CHORALE, MEASURE, REPEAT, END
#   - Encabezado: KEY, TEMPO, TIME, MAJOR, MINOR
#   - Voces: SOPRANO, ALTO, TENOR, BASS
#   - Eventos: CHORD, REST, FERMATA
#   - Duraciones: WHOLE, HALF, QUARTER, EIGHTH, SIXTEENTH
#
# Se mantiene la estructura de GameScript: TokenType, KEYWORDS y Token.

from enum import Enum, auto


class TokenType(Enum):
    # ── Palabras reservadas - Estructura ─────────────────────
    CHORALE  = auto()
    MEASURE  = auto()
    REPEAT   = auto()
    END      = auto()

    # ── Palabras reservadas - Encabezado ─────────────────────
    KEY      = auto()
    TEMPO    = auto()
    TIME     = auto()
    MAJOR    = auto()
    MINOR    = auto()

    # ── Palabras reservadas - Voces (siempre en orden SATB) ──
    SOPRANO  = auto()
    ALTO     = auto()
    TENOR    = auto()
    BASS     = auto()

    # ── Palabras reservadas - Eventos ────────────────────────
    CHORD    = auto()
    REST     = auto()
    FERMATA  = auto()

    # ── Palabras reservadas - Duraciones ─────────────────────
    WHOLE     = auto()   # redonda
    HALF      = auto()   # blanca
    QUARTER   = auto()   # negra
    EIGHTH    = auto()   # corchea
    SIXTEENTH = auto()   # semicorchea

    # ── Literales ────────────────────────────────────────────
    ID       = auto()   # identificador: JesuMeineFreude, Coral1...
    NUM      = auto()   # número entero: 72, 4, 1...
    NOTA     = auto()   # nota musical: C4, F#3, Bb2, E (sin octava en KEY)

    # ── Símbolos ─────────────────────────────────────────────
    LBRACE    = auto()  # {
    RBRACE    = auto()  # }
    SEMICOLON = auto()  # ;
    COMMA     = auto()  # ,
    SLASH     = auto()  # /  (compás 4/4)

    # ── Especiales ───────────────────────────────────────────
    COMMENT  = auto()   # // …  (ignorado por el parser)
    ERROR    = auto()   # keyword mal escrita (error léxico, ignorado por el parser)
    EOF      = auto()


# Tabla de palabras clave  →  TokenType
# Se guardan en mayúsculas; el lexer usa buf.upper() para permitir
# escribir también en minúsculas si se desea.
KEYWORDS: dict[str, TokenType] = {
    # Estructura
    "CHORALE":  TokenType.CHORALE,
    "MEASURE":  TokenType.MEASURE,
    "REPEAT":   TokenType.REPEAT,
    "END":      TokenType.END,

    # Encabezado
    "KEY":      TokenType.KEY,
    "TEMPO":    TokenType.TEMPO,
    "TIME":     TokenType.TIME,
    "MAJOR":    TokenType.MAJOR,
    "MINOR":    TokenType.MINOR,

    # Voces
    "SOPRANO":  TokenType.SOPRANO,
    "ALTO":     TokenType.ALTO,
    "TENOR":    TokenType.TENOR,
    "BASS":     TokenType.BASS,

    # Eventos
    "CHORD":    TokenType.CHORD,
    "REST":     TokenType.REST,
    "FERMATA":  TokenType.FERMATA,

    # Duraciones
    "WHOLE":     TokenType.WHOLE,
    "HALF":      TokenType.HALF,
    "QUARTER":   TokenType.QUARTER,
    "EIGHTH":    TokenType.EIGHTH,
    "SIXTEENTH": TokenType.SIXTEENTH,
}


class Token:
    """Unidad léxica con tipo, valor, línea y columna."""

    def __init__(
        self,
        tipo: TokenType,
        valor: str,
        linea: int,
        columna: int,
    ) -> None:
        self.tipo = tipo
        self.valor = valor
        self.linea = linea
        self.columna = columna

    def __repr__(self) -> str:
        return (
            f"Token({self.tipo.name!r}, {self.valor!r}, "
            f"L{self.linea}:C{self.columna})"
        )
