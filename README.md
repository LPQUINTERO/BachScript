# BachScript

Analizador léxico-sintáctico para **BachScript**, un lenguaje para describir arreglos de acordes a cuatro voces (corales SATB, al estilo de los corales de Bach). Proyecto de la materia *Lenguajes y Autómatas I* — Instituto Tecnológico de Tepic.

Hereda la arquitectura de [GameScript](https://github.com/LPQUINTERO/GameScript): lexer con AFDs implementados a mano, parser descendente recursivo con modo pánico, AST con impresión visual y catálogos de errores con códigos y sugerencias. No incluye análisis semántico.

## Requisitos

- Python 3.10 o superior (sin dependencias externas).

## Uso

```bash
# Analizar el ejemplo embebido
python main.py

# Analizar un archivo .bs
python main.py ejemplo.bs
```

`main.py` ejecuta el pipeline en dos fases y despliega los resultados:

1. **Análisis léxico** → tabla de tokens (token, lexema, línea, columna)
2. **Análisis sintáctico** → AST impreso en forma de árbol

### IDE gráfico

```bash
pip install customtkinter   # solo para el IDE; el analizador no lo necesita
python ide.py
```

Abre el editor gráfico (customtkinter): editor con resaltado de sintaxis, números de línea, botón **▶ Compilar (F5)** y paneles de **Terminal**, **Tokens**, **Símbolos** (lexemas únicos con sus posiciones, identificadores y palabras reservadas), **AST**, **Catálogo** (tablas de errores léxicos y sintácticos, con doble clic para cargar el ejemplo y analizarlo) y **Ayuda**. Los errores en Terminal son clicables y saltan a la línea en el editor. El resaltado de sintaxis reutiliza el lexer real para clasificar cada token.

> El IDE usa `customtkinter` solo para la apariencia. El analizador (`main.py`) sigue sin dependencias externas.

## El lenguaje

| Categoría | Palabras clave |
|---|---|
| Estructura | `CHORALE`, `MEASURE`, `REPEAT`, `END` |
| Encabezado | `KEY`, `TEMPO`, `TIME`, `MAJOR`, `MINOR` |
| Voces (orden SATB) | `SOPRANO`, `ALTO`, `TENOR`, `BASS` |
| Eventos | `CHORD`, `REST`, `FERMATA` |
| Duraciones | `WHOLE`, `HALF`, `QUARTER`, `EIGHTH`, `SIXTEENTH` |

Las **notas musicales** son tokens propios: letra `A`–`G` + alteración opcional (`#` sostenido, `b` bemol) + octava `0`–`8`. Ejemplos: `C4`, `F#3`, `Bb2`. En `KEY` la nota va **sin** octava (`KEY E MINOR`); dentro de `CHORD` la octava es **obligatoria** (`SOPRANO B4`).

Los comentarios son con `//` — a diferencia de GameScript, el `#` no comenta: es el sostenido.

### Ejemplo

```text
// Coral en Mi menor
CHORALE JesuMeineFreude {
    KEY E MINOR
    TEMPO 72
    TIME 4/4

    MEASURE 1 {
        CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 }
        REST QUARTER
        CHORD HALF    { SOPRANO A4 ALTO F#4 TENOR D4 BASS D3 }
    }

    REPEAT 2 {
        MEASURE 2 {
            CHORD WHOLE { SOPRANO E4 ALTO B3 TENOR G3 BASS E2 } FERMATA
        }
    } END
}
```

### Reglas sintácticas notables

- Todo acorde lleva exactamente **cuatro voces en orden SATB**: soprano, alto, tenor, bajo. El orden incorrecto, las voces duplicadas o faltantes son errores sintácticos con código propio (`ORDEN_VOCES_INVALIDO`, `VOZ_DUPLICADA`, `VOZ_FALTANTE`).
- `REPEAT` cierra con `END` obligatorio después de la `}` (`END_FALTANTE`).
- El compás se escribe con diagonal: `TIME 4/4` (`COMPAS_MAL_FORMADO`).
- El encabezado (`KEY`/`TEMPO`/`TIME`) va antes del primer `MEASURE`.

## Estructura del proyecto

| Archivo | Descripción |
|---|---|
| `main.py` | Punto de entrada por línea de comandos |
| `ide.py` | IDE gráfico (customtkinter) sobre el lexer y el parser |
| `lexer.py` / `bach_token.py` | Análisis léxico (4 AFDs) y definición de tokens |
| `parser.py` / `ast_nodes.py` | Parser descendente recursivo y nodos del AST |
| `bachscript_lenguaje.py` | Referencia del lenguaje |
| `bachscript_catalogo_errores.py` | Ejemplos inválidos por código de error |
| `lexer_errors.py` / `parser_errors.py` | Catálogos de errores con sugerencias |
| `ejemplo*.bs` | Programas de ejemplo, válidos y con errores intencionales |

## Archivos de ejemplo

- `ejemplo.bs` — coral válido a cuatro voces
- `ejemplo_errores_lexicos.bs` — errores léxicos (octava inválida, `F##3`, `#` suelto…)
- `ejemplo_errores_sintacticos.bs` — errores sintácticos (orden SATB, voz faltante, `END` faltante…)
- `ejemploMal.bs` — errores de ambos tipos
