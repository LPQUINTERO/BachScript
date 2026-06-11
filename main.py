#  main.py  –  Punto de entrada del analizador BachScript
# =========================================================
#
# Pipeline:
#   1. Análisis léxico   → tabla de tokens
#   2. Análisis sintáctico → AST

import sys
from lexer import Lexer, LexerError
from parser import Parser, ParseError


# ── Código de ejemplo embebido: coral a cuatro voces ─────────────────────────

EJEMPLO = """
// ── Coral de ejemplo en Mi menor ───────────────────────────

CHORALE JesuMeineFreude {
    KEY E MINOR
    TEMPO 72
    TIME 4/4

    MEASURE 1 {
        CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 };
        CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 };
        CHORD HALF    { SOPRANO A4 ALTO F#4 TENOR D4 BASS D3 };
    }

    MEASURE 2 {
        CHORD QUARTER { SOPRANO G4 ALTO E4 TENOR C4 BASS C3 };
        REST QUARTER;
        CHORD HALF    { SOPRANO F#4 ALTO D4 TENOR B3 BASS B2 };
    }

    REPEAT 2 {
        MEASURE 3 {
            CHORD WHOLE { SOPRANO E4 ALTO B3 TENOR G3 BASS E2 } FERMATA;
        }
    } END
}
"""


# ── Despliegue de tabla de tokens ────────────────────────────────────────────

def imprimir_tabla_tokens(tokens) -> None:
    print("\n┌─────┬──────────────┬───────────────┬───────┬─────────┐")
    print("│ No. │ Token        │ Lexema        │ Línea │ Columna │")
    print("├─────┼──────────────┼───────────────┼───────┼─────────┤")

    for i, t in enumerate(tokens, start=1):
        lexema = "EOF" if t.tipo.name == "EOF" else t.valor
        print(
            f"│ {i:<3} │ {t.tipo.name:<12} │ {lexema:<13} │ "
            f"{t.linea:<5} │ {t.columna:<7} │"
        )

    print("└─────┴──────────────┴───────────────┴───────┴─────────┘")


# ── Pipeline ─────────────────────────────────────────────────────────────────

def compilar(fuente: str) -> None:
    print("=" * 56)
    print("        BachScript — Analizador Léxico-Sintáctico")
    print("=" * 56)

    try:
        # 1. ANÁLISIS LÉXICO ─────────────────────────────────
        print("\n[1/2] Análisis Léxico…")
        lexer = Lexer(fuente)
        tokens = lexer.tokenizar()

        if lexer.errores:
            for e in lexer.errores:
                print(f"      ⚠  {e}")
            print("\n❌ Análisis léxico fallido. Abortando.\n")
            sys.exit(1)

        print(f"      {len(tokens) - 1} tokens generados sin contar EOF")
        imprimir_tabla_tokens(tokens)

        # 2. ANÁLISIS SINTÁCTICO ─────────────────────────────
        print("\n[2/2] Análisis Sintáctico…")
        parser = Parser(tokens)
        ast = parser.parsear()

        if parser.errores:
            for e in parser.errores:
                print(f"      ⚠  {e}")
            print("\n❌ Análisis sintáctico fallido. Abortando.\n")
            sys.exit(1)

        print("      AST construido exitosamente:\n")
        ast.imprimir()

        print("\nAnálisis completado sin errores.\n")

    except (LexerError, ParseError) as e:
        print(f"\n❌ {e}\n")
        sys.exit(1)


# ── Entrada principal ────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) == 2:
        archivo = sys.argv[1]
        try:
            with open(archivo, encoding="utf-8") as f:
                fuente = f.read()
        except FileNotFoundError:
            print(f"No se encontró el archivo: {archivo}")
            sys.exit(1)
    else:
        fuente = EJEMPLO

    compilar(fuente)
