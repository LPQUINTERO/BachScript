#  parser_errors.py  –  Catálogo de errores sintácticos (BachScript)
# ==================================================================

from __future__ import annotations

from enum import Enum


class CodigoErrorSintactico(str, Enum):
    TOKEN_INESPERADO = "TOKEN_INESPERADO"
    TOKEN_FALTANTE = "TOKEN_FALTANTE"
    TOKEN_FUERA_DE_LUGAR = "TOKEN_FUERA_DE_LUGAR"
    FIN_ARCHIVO_INESPERADO = "FIN_ARCHIVO_INESPERADO"
    CODIGO_DESPUES_DEL_PROGRAMA = "CODIGO_DESPUES_DEL_PROGRAMA"

    LLAVE_SIN_CERRAR = "LLAVE_SIN_CERRAR"
    LLAVE_SIN_ABRIR = "LLAVE_SIN_ABRIR"
    LLAVE_INESPERADA = "LLAVE_INESPERADA"

    IDENTIFICADOR_ESPERADO = "IDENTIFICADOR_ESPERADO"
    NUMERO_ESPERADO = "NUMERO_ESPERADO"
    NOTA_ESPERADA = "NOTA_ESPERADA"
    NOTA_SIN_OCTAVA = "NOTA_SIN_OCTAVA"
    TONALIDAD_CON_OCTAVA = "TONALIDAD_CON_OCTAVA"
    MODO_ESPERADO = "MODO_ESPERADO"
    DURACION_ESPERADA = "DURACION_ESPERADA"

    VOZ_ESPERADA = "VOZ_ESPERADA"
    ORDEN_VOCES_INVALIDO = "ORDEN_VOCES_INVALIDO"
    VOZ_FALTANTE = "VOZ_FALTANTE"
    VOZ_DUPLICADA = "VOZ_DUPLICADA"

    ENCABEZADO_INCOMPLETO = "ENCABEZADO_INCOMPLETO"
    ENCABEZADO_FUERA_DE_LUGAR = "ENCABEZADO_FUERA_DE_LUGAR"
    COMPAS_MAL_FORMADO = "COMPAS_MAL_FORMADO"

    EVENTO_INVALIDO = "EVENTO_INVALIDO"
    EVENTO_INCOMPLETO = "EVENTO_INCOMPLETO"
    ACORDE_MAL_FORMADO = "ACORDE_MAL_FORMADO"
    MEASURE_MAL_FORMADO = "MEASURE_MAL_FORMADO"
    REPEAT_MAL_FORMADO = "REPEAT_MAL_FORMADO"
    END_FALTANTE = "END_FALTANTE"

    PALABRA_RESERVADA_FUERA_CONTEXTO = "PALABRA_RESERVADA_FUERA_CONTEXTO"
    PALABRA_RESERVADA_SUGERIDA = "PALABRA_RESERVADA_SUGERIDA"
    ORDEN_TOKENS_INVALIDO = "ORDEN_TOKENS_INVALIDO"

    CORAL_MAL_FORMADO = "CORAL_MAL_FORMADO"
    BLOQUE_MAL_FORMADO = "BLOQUE_MAL_FORMADO"

    ERROR_RECUPERACION_SINTACTICA = "ERROR_RECUPERACION_SINTACTICA"


_SUGERENCIAS: dict[CodigoErrorSintactico, str] = {
    CodigoErrorSintactico.TOKEN_INESPERADO: "Revisa el orden: encabezado (KEY/TEMPO/TIME) → MEASURE/REPEAT dentro de CHORALE { }.",
    CodigoErrorSintactico.TOKEN_FALTANTE: "Completa el evento según la plantilla: CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 }",
    CodigoErrorSintactico.TOKEN_FUERA_DE_LUGAR: "Esa palabra reservada no puede ir en esta línea del bloque.",
    CodigoErrorSintactico.FIN_ARCHIVO_INESPERADO: "Cierra con } y END si usaste REPEAT.",
    CodigoErrorSintactico.CODIGO_DESPUES_DEL_PROGRAMA: "Solo debe haber un CHORALE { … } como programa principal.",
    CodigoErrorSintactico.LLAVE_SIN_CERRAR: "Cada CHORALE, MEASURE, REPEAT y CHORD abre con { y cierra con }.",
    CodigoErrorSintactico.LLAVE_SIN_ABRIR: "Tras CHORALE Nombre, MEASURE n o REPEAT n escribe { antes del cuerpo.",
    CodigoErrorSintactico.LLAVE_INESPERADA: "Elimina la } extra o abre el { que falta.",
    CodigoErrorSintactico.IDENTIFICADOR_ESPERADO: "Escribe el nombre del coral (JesuMeineFreude, Coral1…).",
    CodigoErrorSintactico.NUMERO_ESPERADO: "Escribe un entero: TEMPO 72, MEASURE 1, REPEAT 2.",
    CodigoErrorSintactico.NOTA_ESPERADA: "Escribe una nota: C4, F#3, Bb2 (letra A–G + alteración opcional + octava).",
    CodigoErrorSintactico.NOTA_SIN_OCTAVA: "Dentro de CHORD la nota lleva octava: SOPRANO B4, no SOPRANO B.",
    CodigoErrorSintactico.TONALIDAD_CON_OCTAVA: "En KEY la nota va sin octava: KEY E MINOR, no KEY E4 MINOR.",
    CodigoErrorSintactico.MODO_ESPERADO: "Después de la nota escribe MAJOR o MINOR: KEY E MINOR.",
    CodigoErrorSintactico.DURACION_ESPERADA: "Usa WHOLE, HALF, QUARTER, EIGHTH o SIXTEENTH: CHORD QUARTER { … }",
    CodigoErrorSintactico.VOZ_ESPERADA: "Dentro de CHORD van las cuatro voces: SOPRANO, ALTO, TENOR, BASS.",
    CodigoErrorSintactico.ORDEN_VOCES_INVALIDO: "Las voces van en orden SATB: SOPRANO, luego ALTO, luego TENOR, luego BASS.",
    CodigoErrorSintactico.VOZ_FALTANTE: "Un acorde coral lleva exactamente cuatro voces; falta una.",
    CodigoErrorSintactico.VOZ_DUPLICADA: "Cada voz aparece una sola vez por acorde.",
    CodigoErrorSintactico.ENCABEZADO_INCOMPLETO: "KEY nota MAJOR|MINOR, TEMPO número, TIME n/m.",
    CodigoErrorSintactico.ENCABEZADO_FUERA_DE_LUGAR: "KEY, TEMPO y TIME van al inicio del CHORALE, antes de los MEASURE.",
    CodigoErrorSintactico.COMPAS_MAL_FORMADO: "El compás se escribe con dos números y diagonal: TIME 4/4, TIME 3/4.",
    CodigoErrorSintactico.EVENTO_INVALIDO: "Dentro de MEASURE solo van CHORD y REST.",
    CodigoErrorSintactico.EVENTO_INCOMPLETO: "Ej.: CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 };",
    CodigoErrorSintactico.ACORDE_MAL_FORMADO: "CHORD duración { SOPRANO nota ALTO nota TENOR nota BASS nota } [FERMATA]",
    CodigoErrorSintactico.MEASURE_MAL_FORMADO: "MEASURE número { eventos } — ej. MEASURE 1 { CHORD … }",
    CodigoErrorSintactico.REPEAT_MAL_FORMADO: "REPEAT número { MEASURE … } END",
    CodigoErrorSintactico.END_FALTANTE: "Tras el } del REPEAT escribe END en la siguiente línea.",
    CodigoErrorSintactico.PALABRA_RESERVADA_FUERA_CONTEXTO: "Revisa la gramática en la referencia del lenguaje.",
    CodigoErrorSintactico.PALABRA_RESERVADA_SUGERIDA: "Corrige el typo; las claves van en mayúsculas (CHORD, MEASURE).",
    CodigoErrorSintactico.ORDEN_TOKENS_INVALIDO: "Respeta: palabra clave → duración/número → bloque de voces.",
    CodigoErrorSintactico.CORAL_MAL_FORMADO: "CHORALE NombreCoral { encabezado y compases }",
    CodigoErrorSintactico.BLOQUE_MAL_FORMADO: "Dentro de { } van KEY/TEMPO/TIME y luego MEASURE/REPEAT.",
    CodigoErrorSintactico.ERROR_RECUPERACION_SINTACTICA: "Corrige el primer error; los siguientes pueden desaparecer.",
}


_CATALOGO: dict[CodigoErrorSintactico, str] = {
    CodigoErrorSintactico.TOKEN_INESPERADO: "Apareció un token que no encaja en esta posición de la gramática.",
    CodigoErrorSintactico.TOKEN_FALTANTE: "Falta un token obligatorio para completar la construcción.",
    CodigoErrorSintactico.TOKEN_FUERA_DE_LUGAR: "El token es válido en el lenguaje pero no puede ir aquí.",
    CodigoErrorSintactico.FIN_ARCHIVO_INESPERADO: "El archivo terminó antes de cerrar una construcción abierta.",
    CodigoErrorSintactico.CODIGO_DESPUES_DEL_PROGRAMA: "Hay código después del final válido del programa.",

    CodigoErrorSintactico.LLAVE_SIN_CERRAR: "Falta `}` para cerrar un bloque `{`.",
    CodigoErrorSintactico.LLAVE_SIN_ABRIR: "Falta `{` para abrir el cuerpo de CHORALE, MEASURE, REPEAT o CHORD.",
    CodigoErrorSintactico.LLAVE_INESPERADA: "Hay una llave `}` de más o en posición incorrecta.",

    CodigoErrorSintactico.IDENTIFICADOR_ESPERADO: "Se esperaba el nombre del coral (identificador).",
    CodigoErrorSintactico.NUMERO_ESPERADO: "Se esperaba un valor numérico entero.",
    CodigoErrorSintactico.NOTA_ESPERADA: "Se esperaba una nota musical (C4, F#3, Bb2…).",
    CodigoErrorSintactico.NOTA_SIN_OCTAVA: "La nota de una voz debe llevar octava (B4, no B).",
    CodigoErrorSintactico.TONALIDAD_CON_OCTAVA: "La tonalidad de KEY va sin octava (E, F#, Bb).",
    CodigoErrorSintactico.MODO_ESPERADO: "Se esperaba MAJOR o MINOR después de la nota de KEY.",
    CodigoErrorSintactico.DURACION_ESPERADA: "Se esperaba una duración (WHOLE, HALF, QUARTER, EIGHTH, SIXTEENTH).",

    CodigoErrorSintactico.VOZ_ESPERADA: "Se esperaba el nombre de una voz (SOPRANO, ALTO, TENOR, BASS).",
    CodigoErrorSintactico.ORDEN_VOCES_INVALIDO: "Las voces del acorde están fuera del orden SATB.",
    CodigoErrorSintactico.VOZ_FALTANTE: "Falta una o más voces en el acorde (deben ser cuatro).",
    CodigoErrorSintactico.VOZ_DUPLICADA: "Una voz aparece más de una vez en el mismo acorde.",

    CodigoErrorSintactico.ENCABEZADO_INCOMPLETO: "Falta un argumento en KEY, TEMPO o TIME.",
    CodigoErrorSintactico.ENCABEZADO_FUERA_DE_LUGAR: "KEY, TEMPO o TIME aparece después del primer MEASURE.",
    CodigoErrorSintactico.COMPAS_MAL_FORMADO: "El compás de TIME no tiene la forma número/número.",

    CodigoErrorSintactico.EVENTO_INVALIDO: "Dentro de MEASURE apareció algo que no es CHORD ni REST.",
    CodigoErrorSintactico.EVENTO_INCOMPLETO: "Falta duración, voces o llaves en el evento.",
    CodigoErrorSintactico.ACORDE_MAL_FORMADO: "El bloque CHORD no respeta la estructura de cuatro voces.",
    CodigoErrorSintactico.MEASURE_MAL_FORMADO: "MEASURE sin número o sin bloque { }.",
    CodigoErrorSintactico.REPEAT_MAL_FORMADO: "REPEAT sin número de repeticiones o sin bloque { }.",
    CodigoErrorSintactico.END_FALTANTE: "Falta END después del `}` que cierra un REPEAT.",

    CodigoErrorSintactico.PALABRA_RESERVADA_FUERA_CONTEXTO: "Palabra reservada usada donde no corresponde.",
    CodigoErrorSintactico.PALABRA_RESERVADA_SUGERIDA: "Posible palabra reservada mal escrita.",
    CodigoErrorSintactico.ORDEN_TOKENS_INVALIDO: "Los tokens están en un orden que la gramática no permite.",

    CodigoErrorSintactico.CORAL_MAL_FORMADO: "El programa CHORALE no tiene nombre o bloque válido.",
    CodigoErrorSintactico.BLOQUE_MAL_FORMADO: "Dentro de { } hay contenido que no corresponde al bloque.",

    CodigoErrorSintactico.ERROR_RECUPERACION_SINTACTICA: "Error derivado de la recuperación de un error anterior.",
}


def sugerencia_de(codigo: CodigoErrorSintactico) -> str:
    return _SUGERENCIAS.get(codigo, "")


def descripcion_de(codigo: CodigoErrorSintactico) -> str:
    return _CATALOGO.get(codigo, "")


def listar_codigos_implementados() -> list[str]:
    return [c.value for c in CodigoErrorSintactico]


def filas_catalogo_sintactico() -> list[dict[str, str]]:
    """Filas para la tabla del catálogo sintáctico (GUI / documentación)."""
    from bachscript_catalogo_errores import ejemplo_sintactico

    filas: list[dict[str, str]] = []
    for codigo in CodigoErrorSintactico:
        filas.append({
            "codigo": codigo.value,
            "descripcion": _CATALOGO.get(codigo, ""),
            "sugerencia": _SUGERENCIAS.get(codigo, ""),
            "ejemplo": ejemplo_sintactico(codigo.value),
        })
    return filas
