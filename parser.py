# Analizador sintáctico descendente recursivo de BachScript.
#
# Gramática:
#
#  PROGRAMA    → CHORALE ID { ENCABEZADO* ELEMENTO* } | ENCABEZADO* ELEMENTO*
#
#  ENCABEZADO  → KEY NOTA MODO
#              | TEMPO NUM
#              | TIME NUM / NUM
#
#  ELEMENTO    → MEASURE NUM { EVENTO* }
#              | REPEAT NUM { ELEMENTO* } END
#
#  EVENTO      → CHORD DURACION { VOCES } (FERMATA)? (;)?
#              | REST DURACION (;)?
#
#  VOCES       → SOPRANO NOTA ALTO NOTA TENOR NOTA BASS NOTA
#                (siempre en orden SATB, las cuatro obligatorias)
#
#  DURACION    → WHOLE | HALF | QUARTER | EIGHTH | SIXTEENTH
#  MODO        → MAJOR | MINOR
#  NOTA        → letra A–G + alteración opcional (#|b) + octava opcional
#                (en KEY va sin octava; en VOCES la octava es obligatoria)

from bach_token import Token, TokenType
from parser_errors import CodigoErrorSintactico, sugerencia_de
from ast_nodes import (
    NodoPrograma, NodoTonalidad, NodoTempo, NodoCompas,
    NodoMeasure, NodoRepeat, NodoAcorde, NodoSilencio, NodoAST,
)

_ENCABEZADOS = {
    TokenType.KEY,
    TokenType.TEMPO,
    TokenType.TIME,
}

_INICIO_ELEMENTO = {
    TokenType.MEASURE,
    TokenType.REPEAT,
}

_INICIO_EVENTO = {
    TokenType.CHORD,
    TokenType.REST,
}

_DURACIONES = {
    TokenType.WHOLE:     "WHOLE",
    TokenType.HALF:      "HALF",
    TokenType.QUARTER:   "QUARTER",
    TokenType.EIGHTH:    "EIGHTH",
    TokenType.SIXTEENTH: "SIXTEENTH",
}

_MODOS = {
    TokenType.MAJOR: "MAJOR",
    TokenType.MINOR: "MINOR",
}

_VOCES = {
    TokenType.SOPRANO: "SOPRANO",
    TokenType.ALTO:    "ALTO",
    TokenType.TENOR:   "TENOR",
    TokenType.BASS:    "BASS",
}

# Orden obligatorio de las voces en todo acorde coral
_ORDEN_SATB = [TokenType.SOPRANO, TokenType.ALTO, TokenType.TENOR, TokenType.BASS]


# Nombres legibles para mostrar en mensajes de error
_NOMBRE_TOKEN = {
    TokenType.LBRACE:    "'{' (apertura de bloque)",
    TokenType.RBRACE:    "'}' (cierre de bloque)",
    TokenType.SEMICOLON: "';'",
    TokenType.SLASH:     "'/' (separador de compás)",
    TokenType.ID:        "un identificador",
    TokenType.NUM:       "un número",
    TokenType.NOTA:      "una nota musical",
    TokenType.EOF:       "fin de archivo",
}

# Código de catálogo cuando falta una llave
_CODIGO_LLAVE = {
    TokenType.LBRACE: CodigoErrorSintactico.LLAVE_SIN_ABRIR,
    TokenType.RBRACE: CodigoErrorSintactico.LLAVE_SIN_CERRAR,
}


class ParseError(Exception):
    """Error sintáctico con posición y código de catálogo opcional."""
    def __init__(
        self,
        mensaje: str,
        token: Token,
        sugerencia: str | None = None,
        codigo: CodigoErrorSintactico | str | None = None,
    ) -> None:
        self.token = token
        self.sugerencia = sugerencia
        self.codigo = (
            codigo.value if isinstance(codigo, CodigoErrorSintactico)
            else (codigo or "")
        )
        encontrado = (
            "fin de archivo"
            if token.tipo == TokenType.EOF
            else f"'{token.valor}'"
        )
        etiqueta = f" [{self.codigo}]" if self.codigo else ""
        texto = (
            f"[Error Sintáctico]{etiqueta} Línea {token.linea}, "
            f"Columna {token.columna}: {mensaje} "
            f"(encontrado: {encontrado})"
        )
        if sugerencia:
            texto += f"\n  Sugerencia: {sugerencia}"
        super().__init__(texto)
        self.token = token


# Tokens de sincronización para el modo pánico
_SINCRONIZACION = {
    TokenType.KEY, TokenType.TEMPO, TokenType.TIME,
    TokenType.MEASURE, TokenType.REPEAT,
    TokenType.CHORD, TokenType.REST,
    TokenType.RBRACE, TokenType.END, TokenType.EOF,
}


class Parser:
    """
    Parser descendente recursivo con modo pánico.

    Cada método _parsear_* corresponde a un no-terminal
    de la gramática descrita arriba.
    Al encontrar un error, el modo pánico avanza tokens hasta un
    punto de sincronización y continúa analizando.
    """

    def __init__(self, tokens: list[Token]) -> None:
        self._tokens: list[Token] = tokens
        self._pos: int = 0
        self.errores: list[str] = []   # errores acumulados por modo pánico

    # API pública
    def parsear(self) -> NodoPrograma:
        coral: str | None = None
        encabezados: list[NodoAST] = []
        elementos: list[NodoAST] = []

        try:
            if self._actual().tipo == TokenType.CHORALE:
                self._consumir(TokenType.CHORALE)
                coral = self._consumir(TokenType.ID).valor
                self._consumir(TokenType.LBRACE)
                self._parsear_contenido(encabezados, elementos)
                self._consumir(TokenType.RBRACE)
            else:
                self._parsear_contenido(encabezados, elementos)
        except ParseError as e:
            self.errores.append(str(e))
            # Avanzar a EOF para evitar error en cascada "tokens inesperados al final".
            while self._tokens[self._pos].tipo != TokenType.EOF:
                self._pos += 1

        # Verificar que llegamos al final del archivo
        if self._actual().tipo == TokenType.RBRACE:
            self.errores.append(str(ParseError(
                "llave '}' de más: no hay ningún bloque abierto",
                self._actual(),
                sugerencia=sugerencia_de(CodigoErrorSintactico.LLAVE_INESPERADA),
                codigo=CodigoErrorSintactico.LLAVE_INESPERADA,
            )))
        elif self._actual().tipo != TokenType.EOF:
            self.errores.append(
                f"[Error Sintáctico] Línea {self._actual().linea}, "
                f"Columna {self._actual().columna}: tokens inesperados al final "
                f"(encontrado: '{self._actual().valor}')"
            )

        return NodoPrograma(
            coral=coral,
            encabezados=encabezados,
            elementos=elementos,
        )

    # Navegación por tokens
    def _actual(self) -> Token:
        return self._tokens[self._pos]

    def _consumir(self, tipo: TokenType) -> Token:
        t = self._actual()
        if t.tipo != tipo:
            nombre = _NOMBRE_TOKEN.get(tipo, f"'{tipo.name}'")
            codigo = _CODIGO_LLAVE.get(tipo)
            raise ParseError(
                f"se esperaba {nombre}",
                t,
                sugerencia=sugerencia_de(codigo) if codigo else None,
                codigo=codigo,
            )
        self._pos += 1
        return t

    def _consumir_end_obligatorio(self, estructura: str) -> None:
        t = self._actual()
        if t.tipo != TokenType.END:
            raise ParseError(
                f"falta END para cerrar el bloque '{estructura}'",
                t,
                sugerencia=f"Escribe END después del '}}' que cierra el {estructura}.",
                codigo=CodigoErrorSintactico.END_FALTANTE,
            )
        self._consumir(TokenType.END)

    def _verificar_continuacion(self, kw_token: Token, campo: str) -> None:
        """Error si el siguiente token está en una línea distinta a la keyword."""
        t = self._actual()
        if t.linea == kw_token.linea:
            return
        raise ParseError(
            f"'{kw_token.tipo.name}' incompleto en línea {kw_token.linea}: "
            f"falta {campo}. Todos los argumentos deben ir en la misma línea.",
            kw_token,
        )

    def _coincide(self, tipo: TokenType) -> bool:
        if self._actual().tipo == tipo:
            self._pos += 1
            return True
        return False

    def _consumir_duracion(self) -> str:
        t = self._actual()
        if t.tipo not in _DURACIONES:
            raise ParseError(
                "se esperaba una duración (WHOLE, HALF, QUARTER, EIGHTH, SIXTEENTH)",
                t,
                codigo=CodigoErrorSintactico.DURACION_ESPERADA,
            )
        self._pos += 1
        return _DURACIONES[t.tipo]

    def _consumir_modo(self) -> str:
        t = self._actual()
        if t.tipo not in _MODOS:
            raise ParseError(
                "se esperaba el modo de la tonalidad (MAJOR o MINOR)",
                t,
                codigo=CodigoErrorSintactico.MODO_ESPERADO,
            )
        self._pos += 1
        return _MODOS[t.tipo]

    def _consumir_nota_tonalidad(self) -> str:
        """Nota de KEY: sin octava (E, F#, Bb)."""
        t = self._actual()
        if t.tipo != TokenType.NOTA:
            raise ParseError(
                "se esperaba la nota de la tonalidad (C, F#, Bb…)",
                t,
                codigo=CodigoErrorSintactico.NOTA_ESPERADA,
            )
        if t.valor[-1].isdigit():
            raise ParseError(
                f"la tonalidad va sin octava: KEY {t.valor[:-1]} …, no KEY {t.valor} …",
                t,
                codigo=CodigoErrorSintactico.TONALIDAD_CON_OCTAVA,
            )
        self._pos += 1
        return t.valor

    def _consumir_nota_con_octava(self, voz: str) -> str:
        """Nota de una voz: con octava obligatoria (B4, F#3)."""
        t = self._actual()
        if t.tipo != TokenType.NOTA:
            raise ParseError(
                f"se esperaba la nota de la voz {voz} (ej. {voz} B4)",
                t,
                codigo=CodigoErrorSintactico.NOTA_ESPERADA,
            )
        if not t.valor[-1].isdigit():
            raise ParseError(
                f"la nota de {voz} necesita octava: {t.valor}4, no {t.valor}",
                t,
                sugerencia="Dentro de CHORD toda nota lleva octava (0–8).",
                codigo=CodigoErrorSintactico.NOTA_SIN_OCTAVA,
            )
        self._pos += 1
        return t.valor

    # Gramática
    def _parsear_contenido(
        self,
        encabezados: list[NodoAST],
        elementos: list[NodoAST],
    ) -> None:
        while self._actual().tipo not in {TokenType.RBRACE, TokenType.EOF}:
            pos_inicial = self._pos
            try:
                if self._actual().tipo in _ENCABEZADOS:
                    if elementos:
                        raise ParseError(
                            "el encabezado (KEY/TEMPO/TIME) va antes del primer MEASURE",
                            self._actual(),
                            codigo=CodigoErrorSintactico.ENCABEZADO_FUERA_DE_LUGAR,
                        )
                    encabezados.append(self._parsear_encabezado())
                elif self._actual().tipo in _INICIO_ELEMENTO:
                    elementos.append(self._parsear_elemento())
                elif self._actual().tipo in _INICIO_EVENTO:
                    raise ParseError(
                        "CHORD y REST solo pueden ir dentro de un MEASURE",
                        self._actual(),
                        codigo=CodigoErrorSintactico.EVENTO_INVALIDO,
                    )
                elif self._actual().tipo == TokenType.SEMICOLON:
                    # ';' suelto (suele quedar tras recuperar un bloque): ignorar.
                    self._pos += 1
                elif self._actual().tipo == TokenType.ERROR:
                    # Token ya reportado como error léxico: avanzar con modo pánico sin duplicar el error.
                    self._pos += 1
                    while (self._actual().tipo not in _SINCRONIZACION
                           and self._actual().tipo != TokenType.EOF):
                        self._pos += 1
                else:
                    raise ParseError("token no esperado", self._actual())
            except ParseError as e:
                # No duplicar si el token ya fue reportado como error léxico.
                if e.token.tipo != TokenType.ERROR:
                    self.errores.append(str(e))
                # Modo pánico: saltar tokens hasta el próximo punto seguro
                while (self._actual().tipo not in _SINCRONIZACION
                       and self._actual().tipo != TokenType.EOF):
                    self._pos += 1
                # Garantía de progreso: si el token erróneo ya era de
                # sincronización, el bucle anterior no avanza y el while
                # exterior repetiría el mismo error por siempre.
                if self._pos == pos_inicial:
                    self._pos += 1

    # ENCABEZADO → KEY NOTA MODO | TEMPO NUM | TIME NUM / NUM
    def _parsear_encabezado(self) -> NodoAST:
        t = self._actual()

        match t.tipo:
            case TokenType.KEY:
                kw = self._consumir(TokenType.KEY)
                self._verificar_continuacion(kw, "la nota de la tonalidad")
                nota = self._consumir_nota_tonalidad()
                self._verificar_continuacion(kw, "el modo (MAJOR o MINOR)")
                modo = self._consumir_modo()
                return NodoTonalidad(nota=nota, modo=modo)

            case TokenType.TEMPO:
                kw = self._consumir(TokenType.TEMPO)
                self._verificar_continuacion(kw, "las pulsaciones por minuto (número)")
                valor = int(self._consumir(TokenType.NUM).valor)
                return NodoTempo(valor=valor)

            case TokenType.TIME:
                kw = self._consumir(TokenType.TIME)
                self._verificar_continuacion(kw, "el numerador del compás (número)")
                numerador = int(self._consumir(TokenType.NUM).valor)
                if self._actual().tipo != TokenType.SLASH:
                    raise ParseError(
                        "el compás se escribe con diagonal: TIME 4/4",
                        self._actual(),
                        codigo=CodigoErrorSintactico.COMPAS_MAL_FORMADO,
                    )
                self._consumir(TokenType.SLASH)
                denominador = int(self._consumir(TokenType.NUM).valor)
                return NodoCompas(numerador=numerador, denominador=denominador)

            case _:
                raise ParseError("encabezado no reconocido", t)

    # ELEMENTO → MEASURE NUM { EVENTO* } | REPEAT NUM { ELEMENTO* } END
    def _parsear_elemento(self) -> NodoAST:
        t = self._actual()

        match t.tipo:
            case TokenType.MEASURE:
                return self._parsear_measure()
            case TokenType.REPEAT:
                return self._parsear_repeat()
            case _:
                raise ParseError("elemento no reconocido", t)

    # MEASURE → MEASURE NUM { EVENTO* }
    def _parsear_measure(self) -> NodoMeasure:
        kw = self._consumir(TokenType.MEASURE)
        self._verificar_continuacion(kw, "el número de compás")
        numero = int(self._consumir(TokenType.NUM).valor)
        self._consumir(TokenType.LBRACE)

        eventos = self._parsear_bloque_eventos()
        self._consumir_rbrace_o_recuperar()

        return NodoMeasure(numero=numero, eventos=eventos)

    # REPEAT → REPEAT NUM { ELEMENTO* } END
    def _parsear_repeat(self) -> NodoRepeat:
        kw = self._consumir(TokenType.REPEAT)
        self._verificar_continuacion(kw, "el número de repeticiones")
        veces = int(self._consumir(TokenType.NUM).valor)
        self._consumir(TokenType.LBRACE)

        elementos: list[NodoAST] = []
        while self._actual().tipo in _INICIO_ELEMENTO or self._actual().tipo == TokenType.ERROR:
            pos_inicial = self._pos
            if self._actual().tipo == TokenType.ERROR:
                self._pos += 1
                while (self._actual().tipo not in _SINCRONIZACION
                       and self._actual().tipo != TokenType.EOF):
                    self._pos += 1
            else:
                try:
                    elementos.append(self._parsear_elemento())
                except ParseError as e:
                    if e.token.tipo != TokenType.ERROR:
                        self.errores.append(str(e))
                    while (self._actual().tipo not in _SINCRONIZACION
                           and self._actual().tipo != TokenType.EOF):
                        self._pos += 1
                    if self._pos == pos_inicial:
                        self._pos += 1  # garantía de progreso (ver _parsear_contenido)

        self._consumir_rbrace_o_recuperar()
        self._consumir_end_obligatorio("REPEAT")
        return NodoRepeat(veces=veces, elementos=elementos)

    def _consumir_rbrace_o_recuperar(self) -> None:
        """Consume '}' o, si falta, registra el error y avanza hasta el próximo '}' sin propagarlo."""
        try:
            self._consumir(TokenType.RBRACE)
        except ParseError as e:
            self.errores.append(str(e))
            # Avanzar hasta el próximo '}', END o EOF sin salir del bloque padre
            while self._actual().tipo not in {TokenType.RBRACE, TokenType.END, TokenType.EOF}:
                self._pos += 1
            if self._actual().tipo == TokenType.RBRACE:
                self._pos += 1  # consumir el '}' recuperado

    def _parsear_bloque_eventos(self) -> list[NodoAST]:
        eventos: list[NodoAST] = []

        while (self._actual().tipo in _INICIO_EVENTO
               or self._actual().tipo in {TokenType.ERROR, TokenType.SEMICOLON}):
            pos_inicial = self._pos
            if self._actual().tipo == TokenType.SEMICOLON:
                # ';' suelto (suele quedar tras recuperar un bloque): ignorar.
                self._pos += 1
            elif self._actual().tipo == TokenType.ERROR:
                # Token ya reportado como error léxico: saltar hasta el próximo punto seguro.
                self._pos += 1
                while (self._actual().tipo not in _SINCRONIZACION
                       and self._actual().tipo != TokenType.EOF):
                    self._pos += 1
            else:
                try:
                    eventos.append(self._parsear_evento())
                except ParseError as e:
                    if e.token.tipo != TokenType.ERROR:
                        self.errores.append(str(e))
                    # Modo pánico local: no dejar que el error suba al bloque padre.
                    while (self._actual().tipo not in _SINCRONIZACION
                           and self._actual().tipo != TokenType.EOF):
                        self._pos += 1
                    if self._pos == pos_inicial:
                        self._pos += 1  # garantía de progreso (ver _parsear_contenido)

        return eventos

    # EVENTO → CHORD DURACION { VOCES } (FERMATA)? (;)? | REST DURACION (;)?
    def _parsear_evento(self) -> NodoAST:
        t = self._actual()

        match t.tipo:
            case TokenType.CHORD:
                return self._parsear_chord()
            case TokenType.REST:
                return self._parsear_rest()
            case _:
                raise ParseError(
                    "evento no reconocido (dentro de MEASURE van CHORD y REST)",
                    t,
                    codigo=CodigoErrorSintactico.EVENTO_INVALIDO,
                )

    # CHORD → CHORD DURACION { SOPRANO NOTA ALTO NOTA TENOR NOTA BASS NOTA } (FERMATA)? (;)?
    def _parsear_chord(self) -> NodoAcorde:
        kw = self._consumir(TokenType.CHORD)
        self._verificar_continuacion(kw, "la duración (WHOLE/HALF/QUARTER/…)")
        try:
            duracion = self._consumir_duracion()
        except ParseError as e:
            # CHORD sin duración pero con su bloque: reportar y continuar
            # para no desincronizar las llaves.
            if self._actual().tipo == TokenType.LBRACE:
                self.errores.append(str(e))
                duracion = "?"
            else:
                raise
        self._consumir(TokenType.LBRACE)

        notas = self._parsear_voces()
        self._consumir(TokenType.RBRACE)

        fermata = self._coincide(TokenType.FERMATA)
        self._coincide(TokenType.SEMICOLON)

        return NodoAcorde(
            duracion=duracion,
            soprano=notas["SOPRANO"],
            alto=notas["ALTO"],
            tenor=notas["TENOR"],
            bajo=notas["BASS"],
            fermata=fermata,
        )

    # VOCES → SOPRANO NOTA ALTO NOTA TENOR NOTA BASS NOTA (orden SATB estricto)
    #
    # La validación (orden, duplicados, faltantes, octavas) reporta el error
    # pero sigue leyendo pares voz-nota: así un acorde mal escrito no
    # desincroniza las llaves del CHORD ni arrastra errores fantasma
    # al resto del compás.
    def _parsear_voces(self) -> dict[str, str]:
        notas: dict[str, str] = {}
        vistos: list[Token] = []

        if self._actual().tipo not in _VOCES and self._actual().tipo != TokenType.RBRACE:
            raise ParseError(
                "se esperaba la voz SOPRANO",
                self._actual(),
                codigo=CodigoErrorSintactico.VOZ_ESPERADA,
            )

        while self._actual().tipo in _VOCES:
            t_voz = self._actual()
            nombre = _VOCES[t_voz.tipo]
            self._pos += 1
            vistos.append(t_voz)

            if nombre in notas:
                self.errores.append(str(ParseError(
                    f"la voz {nombre} ya apareció en este acorde",
                    t_voz,
                    sugerencia="Cada voz aparece una sola vez por acorde.",
                    codigo=CodigoErrorSintactico.VOZ_DUPLICADA,
                )))

            try:
                notas[nombre] = self._consumir_nota_con_octava(nombre)
            except ParseError as e:
                self.errores.append(str(e))
                notas.setdefault(nombre, "?")
                # Saltar el token problemático sin salir del bloque de voces
                if (self._actual().tipo not in _VOCES
                        and self._actual().tipo not in {TokenType.RBRACE, TokenType.EOF}):
                    self._pos += 1

        # Verificar el orden SATB (solo si el orden relativo está violado;
        # una voz ausente ya se reporta aparte como VOZ_FALTANTE)
        unicos: list[Token] = []
        tipos_vistos: set[TokenType] = set()
        for t_voz in vistos:
            if t_voz.tipo not in tipos_vistos:
                tipos_vistos.add(t_voz.tipo)
                unicos.append(t_voz)

        orden_correcto = sorted(unicos, key=lambda t: _ORDEN_SATB.index(t.tipo))
        for encontrada, esperada in zip(unicos, orden_correcto):
            if encontrada.tipo != esperada.tipo:
                self.errores.append(str(ParseError(
                    f"se esperaba {_VOCES[esperada.tipo]} (las voces van en orden SATB)",
                    encontrada,
                    sugerencia="Orden correcto: SOPRANO, ALTO, TENOR, BASS.",
                    codigo=CodigoErrorSintactico.ORDEN_VOCES_INVALIDO,
                )))
                break

        # Verificar voces faltantes
        faltantes = [_VOCES[v] for v in _ORDEN_SATB if _VOCES[v] not in notas]
        if faltantes:
            self.errores.append(str(ParseError(
                f"falta la voz {', '.join(faltantes)} en el acorde",
                self._actual(),
                sugerencia="Todo acorde coral lleva sus cuatro voces SATB.",
                codigo=CodigoErrorSintactico.VOZ_FALTANTE,
            )))
            for v in faltantes:
                notas[v] = "?"

        return notas

    # REST → REST DURACION (;)?
    def _parsear_rest(self) -> NodoSilencio:
        kw = self._consumir(TokenType.REST)
        self._verificar_continuacion(kw, "la duración del silencio")
        duracion = self._consumir_duracion()
        self._coincide(TokenType.SEMICOLON)
        return NodoSilencio(duracion=duracion)
