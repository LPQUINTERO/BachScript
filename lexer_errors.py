#  lexer_errors.py  –  Catálogo de errores léxicos (BachScript)
# =============================================================

from __future__ import annotations

from enum import Enum


class CodigoErrorLexico(str, Enum):
    CARACTER_INVALIDO = "CARACTER_INVALIDO"
    CARACTER_NO_RECONOCIDO = "CARACTER_NO_RECONOCIDO"
    SIMBOLO_INESPERADO = "SIMBOLO_INESPERADO"
    TOKEN_INVALIDO = "TOKEN_INVALIDO"
    SECUENCIA_INVALIDA_CARACTERES = "SECUENCIA_INVALIDA_CARACTERES"
    IDENTIFICADOR_MAL_FORMADO = "IDENTIFICADOR_MAL_FORMADO"
    IDENTIFICADOR_INICIADO_CON_NUMERO = "IDENTIFICADOR_INICIADO_CON_NUMERO"
    NUMERO_INVALIDO = "NUMERO_INVALIDO"
    NUMERO_MAL_FORMADO = "NUMERO_MAL_FORMADO"
    NUMERO_DECIMAL_INVALIDO = "NUMERO_DECIMAL_INVALIDO"
    OVERFLOW_NUMERICO_LEXICO = "OVERFLOW_NUMERICO_LEXICO"

    # ── Específicos de notas musicales ────────────────────────
    NOTA_MAL_FORMADA = "NOTA_MAL_FORMADA"
    OCTAVA_INVALIDA = "OCTAVA_INVALIDA"
    ALTERACION_HUERFANA = "ALTERACION_HUERFANA"
    ALTERACION_DUPLICADA = "ALTERACION_DUPLICADA"

    COMENTARIO_MAL_FORMADO = "COMENTARIO_MAL_FORMADO"
    DELIMITADOR_INVALIDO = "DELIMITADOR_INVALIDO"
    BLOQUE_SIN_CERRAR = "BLOQUE_SIN_CERRAR"
    BLOQUE_HUERFANO = "BLOQUE_HUERFANO"
    ARCHIVO_VACIO = "ARCHIVO_VACIO"
    FIN_ARCHIVO_INESPERADO = "FIN_ARCHIVO_INESPERADO"
    BOM_INESPERADO = "BOM_INESPERADO"
    LINEA_DEMASIADO_LARGA = "LINEA_DEMASIADO_LARGA"
    TOKEN_DEMASIADO_LARGO = "TOKEN_DEMASIADO_LARGO"


_CATALOGO: dict[CodigoErrorLexico, tuple[str, str]] = {
    CodigoErrorLexico.CARACTER_INVALIDO: (
        "Carácter inválido '{detalle}'",
        "Quita el símbolo o usa solo letras, dígitos, llaves, ;, ,, / y notas (C4, F#3, Bb2).",
    ),
    CodigoErrorLexico.CARACTER_NO_RECONOCIDO: (
        "Carácter no reconocido '{detalle}'",
        "BachScript no admite ese símbolo en el código fuente.",
    ),
    CodigoErrorLexico.SIMBOLO_INESPERADO: (
        "Símbolo inesperado '{detalle}'",
        "Revisa delimitadores permitidos: llaves, ;, , y / en el compás.",
    ),
    CodigoErrorLexico.TOKEN_INVALIDO: (
        "Token inválido '{detalle}'",
        "La secuencia no forma un token válido.",
    ),
    CodigoErrorLexico.SECUENCIA_INVALIDA_CARACTERES: (
        "Secuencia inválida de caracteres '{detalle}'",
        "Separa notas, números, nombres y símbolos correctamente.",
    ),
    CodigoErrorLexico.IDENTIFICADOR_MAL_FORMADO: (
        "Identificador mal formado '{detalle}'",
        "Los nombres empiezan con letra o _ y siguen con letras, dígitos o _.",
    ),
    CodigoErrorLexico.IDENTIFICADOR_INICIADO_CON_NUMERO: (
        "Identificador iniciado con número '{detalle}'",
        "Un nombre no puede empezar con dígito (usa Coral1, no 1Coral).",
    ),
    CodigoErrorLexico.NUMERO_INVALIDO: (
        "Número inválido '{detalle}'",
        "Solo se permiten enteros (TEMPO 72, MEASURE 1, TIME 4/4).",
    ),
    CodigoErrorLexico.NUMERO_MAL_FORMADO: (
        "Número mal formado '{detalle}'",
        "Escribe un entero sin letras pegadas (ej. 72, no 72x).",
    ),
    CodigoErrorLexico.NUMERO_DECIMAL_INVALIDO: (
        "Número decimal inválido '{detalle}'",
        "BachScript no admite decimales; usa solo enteros.",
    ),
    CodigoErrorLexico.OVERFLOW_NUMERICO_LEXICO: (
        "Overflow numérico léxico: '{detalle}' es demasiado grande",
        "Usa un entero más pequeño.",
    ),
    CodigoErrorLexico.NOTA_MAL_FORMADA: (
        "Nota musical mal formada '{detalle}'",
        "Una nota es A–G + alteración opcional (# o b) + octava: C4, F#3, Bb2.",
    ),
    CodigoErrorLexico.OCTAVA_INVALIDA: (
        "Octava inválida en la nota '{detalle}' (rango permitido: 0–8)",
        "El piano llega hasta la octava 8; usa C0 a B8.",
    ),
    CodigoErrorLexico.ALTERACION_HUERFANA: (
        "Alteración '{detalle}' sin nota a la que aplicarse",
        "El sostenido # y el bemol b van pegados a la nota: F#3, Bb2.",
    ),
    CodigoErrorLexico.ALTERACION_DUPLICADA: (
        "Alteración duplicada en la nota '{detalle}'",
        "Una nota lleva como máximo una alteración: F#3 sí, F##3 no.",
    ),
    CodigoErrorLexico.COMENTARIO_MAL_FORMADO: (
        "Comentario mal formado: '/' suelto",
        "Los comentarios empiezan con // (la / sola solo es válida en TIME 4/4).",
    ),
    CodigoErrorLexico.DELIMITADOR_INVALIDO: (
        "Delimitador inválido '{detalle}'",
        "Usa llaves, ; y , según la gramática.",
    ),
    CodigoErrorLexico.BLOQUE_SIN_CERRAR: (
        "Falta la llave `}}` para cerrar un bloque `{{` abierto en la línea {linea_bloque}",
        "Añade `}}` al final de cada bloque CHORALE, MEASURE, REPEAT o CHORD.",
    ),
    CodigoErrorLexico.BLOQUE_HUERFANO: (
        "Hay una llave `}}` de cierre sin un `{{` que la abra (bloque huérfano)",
        "Elimina este `}}` o añade el `{{` correspondiente.",
    ),
    CodigoErrorLexico.ARCHIVO_VACIO: (
        "Archivo vacío o solo con espacios en blanco",
        "Escribe un programa CHORALE con su bloque.",
    ),
    CodigoErrorLexico.FIN_ARCHIVO_INESPERADO: (
        "Fin de archivo inesperado mientras se leía '{contexto}'",
        "Completa el evento o cierra los bloques abiertos.",
    ),
    CodigoErrorLexico.BOM_INESPERADO: (
        "BOM (marca UTF-8) inesperado al inicio del archivo",
        "Guarda el archivo como UTF-8 sin BOM.",
    ),
    CodigoErrorLexico.LINEA_DEMASIADO_LARGA: (
        "Línea demasiado larga ({detalle} caracteres, máximo {maximo})",
        "Divide el código en varias líneas.",
    ),
    CodigoErrorLexico.TOKEN_DEMASIADO_LARGO: (
        "Token demasiado largo",
        "Acorta identificadores o divide el código.",
    ),
}


def mensaje_error_lexico(
    codigo: CodigoErrorLexico,
    linea: int,
    columna: int,
    **formato: str | int,
) -> tuple[str, str, str]:
    plantilla, sugerencia = _CATALOGO[codigo]
    mensaje = plantilla.format(**formato) if formato else plantilla
    try:
        sugerencia_fmt = sugerencia.format(**formato) if formato else sugerencia
    except KeyError:
        sugerencia_fmt = sugerencia
    return mensaje, sugerencia_fmt, codigo.value


def listar_codigos_implementados() -> list[str]:
    return [c.value for c in CodigoErrorLexico]


_CATEGORIAS_LEXICO: dict[CodigoErrorLexico, str] = {
    CodigoErrorLexico.CARACTER_INVALIDO: "Alfabeto BachScript",
    CodigoErrorLexico.CARACTER_NO_RECONOCIDO: "Alfabeto BachScript",
    CodigoErrorLexico.SIMBOLO_INESPERADO: "Símbolos del lenguaje",
    CodigoErrorLexico.TOKEN_INVALIDO: "Tokens",
    CodigoErrorLexico.SECUENCIA_INVALIDA_CARACTERES: "Tokens",
    CodigoErrorLexico.IDENTIFICADOR_MAL_FORMADO: "Nombres de coral",
    CodigoErrorLexico.IDENTIFICADOR_INICIADO_CON_NUMERO: "Nombres de coral",
    CodigoErrorLexico.NUMERO_INVALIDO: "Números (TEMPO, MEASURE…)",
    CodigoErrorLexico.NUMERO_MAL_FORMADO: "Números (TEMPO, MEASURE…)",
    CodigoErrorLexico.NUMERO_DECIMAL_INVALIDO: "Números (TEMPO, MEASURE…)",
    CodigoErrorLexico.OVERFLOW_NUMERICO_LEXICO: "Números (TEMPO, MEASURE…)",
    CodigoErrorLexico.NOTA_MAL_FORMADA: "Notas musicales",
    CodigoErrorLexico.OCTAVA_INVALIDA: "Notas musicales",
    CodigoErrorLexico.ALTERACION_HUERFANA: "Notas musicales",
    CodigoErrorLexico.ALTERACION_DUPLICADA: "Notas musicales",
    CodigoErrorLexico.COMENTARIO_MAL_FORMADO: "Comentarios //",
    CodigoErrorLexico.DELIMITADOR_INVALIDO: "Delimitadores { } ;",
    CodigoErrorLexico.BLOQUE_SIN_CERRAR: "Bloques CHORALE / MEASURE / REPEAT",
    CodigoErrorLexico.BLOQUE_HUERFANO: "Bloques CHORALE / MEASURE / REPEAT",
    CodigoErrorLexico.ARCHIVO_VACIO: "Programa",
    CodigoErrorLexico.FIN_ARCHIVO_INESPERADO: "Programa",
    CodigoErrorLexico.BOM_INESPERADO: "Archivo fuente",
    CodigoErrorLexico.LINEA_DEMASIADO_LARGA: "Archivo fuente",
    CodigoErrorLexico.TOKEN_DEMASIADO_LARGO: "Archivo fuente",
}


def _resumen_plantilla(plantilla: str) -> str:
    return (
        plantilla.replace("{detalle}", "…")
        .replace("{linea_bloque}", "n")
        .replace("{maximo}", "64")
        .replace("{contexto}", "…")
    )


def filas_catalogo_lexico() -> list[dict[str, str]]:
    """Filas para la tabla del catálogo léxico (GUI / documentación)."""
    from bachscript_catalogo_errores import ejemplo_lexico

    filas: list[dict[str, str]] = []
    for codigo, (plantilla, sugerencia) in _CATALOGO.items():
        filas.append({
            "codigo": codigo.value,
            "categoria": _CATEGORIAS_LEXICO.get(codigo, "BachScript"),
            "descripcion": _resumen_plantilla(plantilla),
            "sugerencia": sugerencia,
            "ejemplo": ejemplo_lexico(codigo.value),
        })
    return filas
