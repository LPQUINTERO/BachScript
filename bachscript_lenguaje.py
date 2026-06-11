#  bachscript_lenguaje.py  –  Referencia del lenguaje BachScript
# ==============================================================

"""
Documentación de palabras reservadas y estructura del lenguaje
para el panel de ayuda de la GUI.
"""

ESTRUCTURA_PROGRAMA = """
ESTRUCTURA DE UN PROGRAMA
─────────────────────────
CHORALE <nombre> {
    // 1. Encabezado (KEY, TEMPO, TIME)
    // 2. Compases (MEASURE) con acordes (CHORD) y silencios (REST)
    // 3. Repeticiones (REPEAT … END)
}
"""

CATEGORIAS: list[dict] = [
    {
        "titulo": "Estructura",
        "color": "#4FC3F7",
        "items": [
            ("CHORALE", "nombre", "Abre el programa. Ej: CHORALE JesuMeineFreude { ... }"),
            ("MEASURE", "n { eventos }", "Compás numerado. Ej: MEASURE 1 { CHORD ... }"),
            ("REPEAT", "n { compases } END", "Repite n veces. Ej: REPEAT 2 { MEASURE 3 { ... } } END"),
            ("END", "", "Obligatorio al cerrar REPEAT (después de })"),
        ],
    },
    {
        "titulo": "Encabezado",
        "color": "#FFB74D",
        "items": [
            ("KEY", "nota MAJOR|MINOR", "Tonalidad sin octava. Ej: KEY E MINOR, KEY Bb MAJOR"),
            ("TEMPO", "número", "Pulsaciones por minuto. Ej: TEMPO 72"),
            ("TIME", "n/m", "Compás. Ej: TIME 4/4, TIME 3/4"),
        ],
    },
    {
        "titulo": "Voces (orden SATB obligatorio)",
        "color": "#81C784",
        "items": [
            ("SOPRANO", "nota", "Voz aguda. Ej: SOPRANO B4"),
            ("ALTO", "nota", "Contralto. Ej: ALTO G4"),
            ("TENOR", "nota", "Tenor. Ej: TENOR E4"),
            ("BASS", "nota", "Bajo. Ej: BASS E3"),
        ],
    },
    {
        "titulo": "Eventos",
        "color": "#CE93D8",
        "items": [
            ("CHORD", "dur { voces } [FERMATA]", "Acorde a 4 voces. Ej: CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 };"),
            ("REST", "duración", "Silencio. Ej: REST QUARTER;"),
            ("FERMATA", "", "Calderón sobre el acorde (opcional, después de })"),
        ],
    },
    {
        "titulo": "Duraciones",
        "color": "#F48FB1",
        "items": [
            ("WHOLE", "", "Redonda (4 tiempos)"),
            ("HALF", "", "Blanca (2 tiempos)"),
            ("QUARTER", "", "Negra (1 tiempo)"),
            ("EIGHTH", "", "Corchea (1/2 tiempo)"),
            ("SIXTEENTH", "", "Semicorchea (1/4 tiempo)"),
        ],
    },
    {
        "titulo": "Notas musicales",
        "color": "#90CAF9",
        "items": [
            ("A–G", "", "Letra de la nota (Do=C, Re=D, Mi=E, Fa=F, Sol=G, La=A, Si=B)"),
            ("#", "", "Sostenido, pegado a la nota. Ej: F#3"),
            ("b", "", "Bemol, pegado a la nota. Ej: Bb2"),
            ("0–8", "", "Octava (rango del piano). Obligatoria en CHORD, prohibida en KEY"),
        ],
    },
    {
        "titulo": "Símbolos",
        "color": "#90A4AE",
        "items": [
            ("{ }", "", "Delimitan bloques (CHORALE, MEASURE, REPEAT, CHORD)"),
            ("/", "", "Separador del compás en TIME 4/4"),
            (";", "", "Opcional al final de cada evento"),
            ("//", "", "Comentario hasta fin de línea (# ya no comenta: es sostenido)"),
        ],
    },
]

ERRORES_SINTACTICOS = """
ERRORES DEL COMPILADOR (BachScript)
──────────────────────────────────
Cada error en la salida lleva un código, p. ej. [END_FALTANTE].

Ejemplos frecuentes:
  DURACION_ESPERADA     — CHORD/REST sin WHOLE|HALF|QUARTER|…
  ORDEN_VOCES_INVALIDO  — voces fuera del orden SATB
  VOZ_FALTANTE          — acorde con menos de cuatro voces
  NOTA_SIN_OCTAVA       — SOPRANO B en lugar de SOPRANO B4
  TONALIDAD_CON_OCTAVA  — KEY E4 MINOR en lugar de KEY E MINOR
  COMPAS_MAL_FORMADO    — TIME 44 en lugar de TIME 4/4
  END_FALTANTE          — REPEAT sin END tras }
"""

EJEMPLOS_AST = """
EJEMPLO DE JERARQUÍA EN EL AST
─────────────────────────────
PROGRAMA  CORAL 'JesuMeineFreude'
├── ENCABEZADO
│   ├── KEY  E MINOR
│   ├── TEMPO  ♩ = 72
│   └── TIME  4/4
└── ELEMENTOS
    ├── MEASURE  1
    │   ├── CHORD  QUARTER
    │   │   ├── SOPRANO  B4
    │   │   ├── ALTO     G4
    │   │   ├── TENOR    E4
    │   │   └── BASS     E3
    │   └── REST  QUARTER
    └── REPEAT  ×2
        └── MEASURE  3
            └── CHORD  WHOLE  𝄐 FERMATA
"""
