#  lexer.py  –  Analizador Léxico de BachScript (AFD implementado a mano)
# ========================================================================
#
#  Autómatas implementados:
#    AFD-1  Identificadores y palabras clave   letra (letra|dígito|_)*
#    AFD-2  Números enteros                    dígito+
#    AFD-3  Notas musicales                    [A-G] (#|b)? dígito?
#    AFD-4  Comentarios                        / / hasta fin de línea
#
#  Diferencias con GameScript:
#    - El símbolo # ya NO abre comentarios: es el sostenido (F#3).
#      Los comentarios ahora son con // .
#    - La / sola es un token (SLASH) para el compás: TIME 4/4.
#
#  El balanceo de bloques { } es responsabilidad del parser
#  (error sintáctico), ya que es una propiedad de la gramática
#  libre de contexto, no del lenguaje regular del lexer.

import difflib

from bach_token import Token, TokenType, KEYWORDS
from lexer_errors import CodigoErrorLexico, mensaje_error_lexico

_NOTAS_BASE = "ABCDEFG"


class LexerError(Exception):
    """Error léxico con posición y código de catálogo."""

    def __init__(
        self,
        mensaje: str,
        linea: int,
        columna: int,
        sugerencia: str | None = None,
        codigo: str | None = None,
    ) -> None:
        self.mensaje = mensaje
        self.linea = linea
        self.columna = columna
        self.sugerencia = sugerencia
        self.codigo = codigo or CodigoErrorLexico.CARACTER_NO_RECONOCIDO.value
        etiqueta = f" [{self.codigo}]"
        texto = f"[Error Léxico]{etiqueta} Línea {linea}, Columna {columna}:\n  {mensaje}"
        if sugerencia:
            texto += f"\n  Sugerencia: {sugerencia}"
        super().__init__(texto)


class LexerErrorMultiple(Exception):
    """Agrupa varios errores léxicos detectados en una sola pasada."""

    def __init__(self, errores: list[LexerError], tokens: list[Token]) -> None:
        self.errores = errores
        self.tokens = tokens
        msgs = "\n".join(str(e) for e in errores)
        super().__init__(f"[{len(errores)} Error(es) Léxico(s)]\n{msgs}")


class Lexer:
    """
    Convierte el código fuente en una lista de Tokens.

    Estados internos:
      - Se recorre el texto carácter a carácter.
      - Cada método privado (_leer_*) modela uno o varios estados
        de autómata finito determinista.
    """

    def __init__(self, fuente: str) -> None:
        self._fuente: str = fuente
        self._pos: int = 0
        self._linea: int = 1
        self._columna: int = 1
        self._tokens: list[Token] = []
        self._errores: list[LexerError] = []

    @property
    def errores(self) -> list[str]:
        """Lista de mensajes de error (compatible con código existente)."""
        return [str(e) for e in self._errores]

    def _reportar_codigo(
        self,
        codigo: CodigoErrorLexico,
        linea: int,
        columna: int,
        sugerencia_override: str | None = None,
        **formato: str | int,
    ) -> None:
        mensaje, sugerencia, etiqueta = mensaje_error_lexico(codigo, linea, columna, **formato)
        if sugerencia_override:
            sugerencia = sugerencia_override
        self._errores.append(LexerError(mensaje, linea, columna, sugerencia, codigo=etiqueta))

    # ── API pública ──────────────────────────────────────────────────────────

    def tokenizar(self) -> list[Token]:
        """Punto de entrada principal. Devuelve la lista de tokens."""
        self._errores = []

        while not self._fin():
            self._saltar_espacios()
            if self._fin():
                break
            self._siguiente_token()

        self._tokens.append(Token(TokenType.EOF, "", self._linea, self._columna))
        return self._tokens

    # ── Navegación por el texto ──────────────────────────────────────────────

    def _actual(self) -> str:
        """Carácter en la posición actual (sin avanzar)."""
        return self._fuente[self._pos] if not self._fin() else ""

    def _mirar(self, delta: int = 1) -> str:
        """Carácter a `delta` posiciones de distancia (sin avanzar)."""
        pos = self._pos + delta
        return self._fuente[pos] if pos < len(self._fuente) else ""

    def _avanzar(self) -> str:
        """Consume el carácter actual y actualiza posición."""
        c = self._fuente[self._pos]
        self._pos += 1

        if c == "\n":
            self._linea += 1
            self._columna = 1
        else:
            self._columna += 1

        return c

    def _fin(self) -> bool:
        return self._pos >= len(self._fuente)

    # ── AFD-1  Identificadores / palabras clave ──────────────────────────────
    #
    #   q0 ──letra/_──► q1* ──letra|dígito|_──► q1*
    #                          (bucle)
    #   q1 es estado de aceptación.
    #   Post-proceso: si lexema.upper() ∈ KEYWORDS → tipo = keyword.

    def _leer_identificador(self) -> Token:
        inicio_col = self._columna
        inicio_lin = self._linea
        buf = ""

        # q0 → q1: primera letra o guion bajo
        buf += self._avanzar()

        # q1 → q1: letras, dígitos o guion bajo adicionales
        while not self._fin() and (self._actual().isalnum() or self._actual() == "_"):
            buf += self._avanzar()

        tipo = KEYWORDS.get(buf.upper())
        if tipo is None:
            # Identificador todo en mayúsculas que no es keyword → posible typo
            if len(buf) >= 2 and buf == buf.upper() and buf.isalpha():
                candidatos = difflib.get_close_matches(
                    buf.upper(), list(KEYWORDS.keys()), n=1, cutoff=0.65
                )
                sug = f"¿Quisiste decir '{candidatos[0]}'?" if candidatos else None
                self._reportar_codigo(
                    CodigoErrorLexico.TOKEN_INVALIDO,
                    inicio_lin,
                    inicio_col,
                    sugerencia_override=sug,
                    detalle=buf,
                )
                return Token(TokenType.ERROR, buf, inicio_lin, inicio_col)
            tipo = TokenType.ID
        return Token(tipo, buf, inicio_lin, inicio_col)

    # ── AFD-2  Números enteros ───────────────────────────────────────────────
    #
    #   q0 ──dígito──► q1* ──dígito──► q1*
    #                       (bucle)

    def _leer_numero(self) -> Token:
        inicio_col = self._columna
        inicio_lin = self._linea
        buf = ""

        while not self._fin() and self._actual().isdigit():
            buf += self._avanzar()

        # 60.5 → decimal: BachScript solo admite enteros
        if self._actual() == "." and self._mirar(1).isdigit():
            buf += self._avanzar()
            while not self._fin() and self._actual().isdigit():
                buf += self._avanzar()
            self._reportar_codigo(
                CodigoErrorLexico.NUMERO_DECIMAL_INVALIDO,
                inicio_lin,
                inicio_col,
                detalle=buf,
            )
            return Token(TokenType.ERROR, buf, inicio_lin, inicio_col)

        return Token(TokenType.NUM, buf, inicio_lin, inicio_col)

    # ── AFD-3  Notas musicales ───────────────────────────────────────────────
    #
    #   q0 ──[A-G]──► q1* ──#|b──► q2* ──dígito──► q3*
    #                  q1 ──dígito──► q3*
    #
    #   q1, q2 y q3 son estados de aceptación:
    #     q1: nota sin alteración ni octava   → E      (válida en KEY)
    #     q2: nota con alteración sin octava  → F#     (válida en KEY)
    #     q3: nota completa con octava        → F#3    (válida en CHORD)
    #
    #   La octava válida es un solo dígito 0–8 (rango del piano).

    def _es_inicio_de_nota(self) -> bool:
        """Decide si el carácter actual arranca una nota y no un identificador."""
        if self._actual() not in _NOTAS_BASE:
            return False
        sig = self._mirar(1)
        if sig.isdigit():
            return True                       # C4
        if sig in "#b":
            despues = self._mirar(2)
            # F#3, Bb2, o F# / Bb al final de palabra (tonalidad en KEY)
            return despues.isdigit() or not (despues.isalnum() or despues == "_")
        # Letra sola al final de palabra: KEY E MINOR
        return not (sig.isalnum() or sig == "_")

    def _leer_nota(self) -> Token:
        inicio_col = self._columna
        inicio_lin = self._linea
        buf = ""

        # q0 → q1: letra de nota A–G
        buf += self._avanzar()

        # q1 → q2: alteración opcional (# sostenido, b bemol)
        if self._actual() in "#b":
            buf += self._avanzar()
            if self._actual() in "#b":
                # F##3 / Bbb2 → alteración duplicada
                while self._actual() in "#b":
                    buf += self._avanzar()
                if self._actual().isdigit():
                    buf += self._avanzar()
                self._reportar_codigo(
                    CodigoErrorLexico.ALTERACION_DUPLICADA,
                    inicio_lin,
                    inicio_col,
                    detalle=buf,
                )
                return Token(TokenType.ERROR, buf, inicio_lin, inicio_col)

        # q2 → q3: octava opcional (un solo dígito 0–8)
        if self._actual().isdigit():
            octava = self._avanzar()
            buf += octava
            if self._actual().isdigit():
                # C44 → octava de dos dígitos
                while self._actual().isdigit():
                    buf += self._avanzar()
                self._reportar_codigo(
                    CodigoErrorLexico.OCTAVA_INVALIDA,
                    inicio_lin,
                    inicio_col,
                    detalle=buf,
                )
                return Token(TokenType.ERROR, buf, inicio_lin, inicio_col)
            if octava == "9":
                self._reportar_codigo(
                    CodigoErrorLexico.OCTAVA_INVALIDA,
                    inicio_lin,
                    inicio_col,
                    detalle=buf,
                )
                return Token(TokenType.ERROR, buf, inicio_lin, inicio_col)

        return Token(TokenType.NOTA, buf, inicio_lin, inicio_col)

    # ── AFD-4  Comentarios ───────────────────────────────────────────────────
    #
    #   q0 ──'/'──► q1 ──'/'──► q2* ──cualquier cosa──► q2*  (hasta \n)
    #   q1 sin segunda '/' → token SLASH (para TIME 4/4).

    def _leer_comentario(self) -> None:
        """Ignora todo hasta el fin de línea (ya se consumieron las dos //)."""
        while not self._fin() and self._actual() != "\n":
            self._avanzar()

    # ── Símbolos ─────────────────────────────────────────────────────────────

    def _leer_simbolo(self) -> Token:
        inicio_col = self._columna
        inicio_lin = self._linea
        c = self._avanzar()

        match c:
            case "{":
                return Token(TokenType.LBRACE, "{", inicio_lin, inicio_col)
            case "}":
                return Token(TokenType.RBRACE, "}", inicio_lin, inicio_col)
            case ";":
                return Token(TokenType.SEMICOLON, ";", inicio_lin, inicio_col)
            case ",":
                return Token(TokenType.COMMA, ",", inicio_lin, inicio_col)
            case _:
                return Token(TokenType.ERROR, c, inicio_lin, inicio_col)  # inalcanzable

    # ── Espacios ─────────────────────────────────────────────────────────────

    def _saltar_espacios(self) -> None:
        while not self._fin() and self._actual() in " \t\r\n":
            self._avanzar()

    # ── Despacho principal ────────────────────────────────────────────────────

    def _siguiente_token(self) -> None:
        c = self._actual()

        if c == "/":
            lin, col = self._linea, self._columna
            self._avanzar()
            if self._actual() == "/":
                self._avanzar()
                self._leer_comentario()
            else:
                # SLASH solo: separador del compás TIME 4/4
                self._tokens.append(Token(TokenType.SLASH, "/", lin, col))
        elif c == "#":
            # Sostenido sin nota: en BachScript # NO es comentario
            lin, col = self._linea, self._columna
            self._avanzar()
            self._reportar_codigo(
                CodigoErrorLexico.ALTERACION_HUERFANA,
                lin,
                col,
                detalle="#",
            )
        elif self._es_inicio_de_nota():
            self._tokens.append(self._leer_nota())
        elif c.isalpha() or c == "_":
            self._tokens.append(self._leer_identificador())
        elif c.isdigit():
            self._tokens.append(self._leer_numero())
        elif c in "{};,":
            self._tokens.append(self._leer_simbolo())
        else:
            lin, col = self._linea, self._columna
            self._reportar_codigo(
                CodigoErrorLexico.CARACTER_NO_RECONOCIDO,
                lin,
                col,
                detalle=c,
            )
            self._avanzar()
