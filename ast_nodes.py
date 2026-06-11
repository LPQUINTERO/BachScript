#  ast_nodes.py  –  Nodos del Árbol Sintáctico Abstracto (AST)
# =============================================================
#
# Se conserva la clase base y la forma de impresión visual del AST
# de GameScript, con nodos nuevos para el dominio musical.

from __future__ import annotations
from dataclasses import dataclass, field


# ── Nodo base ────────────────────────────────────────────────────────────────

class NodoAST:
    """Clase base para todos los nodos del AST."""

    def imprimir(self, prefijo: str = "", es_ultimo: bool = True) -> None:
        """Imprime el árbol de forma visual en consola."""
        conector = "└── " if es_ultimo else "├── "
        print(prefijo + conector + self._etiqueta())

        hijos = self._hijos()
        for i, hijo in enumerate(hijos):
            nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")
            hijo.imprimir(nuevo_prefijo, i == len(hijos) - 1)

    def _etiqueta(self) -> str:
        return self.__class__.__name__

    def _hijos(self) -> list[NodoAST]:
        return []


# ── Programa ─────────────────────────────────────────────────────────────────

@dataclass
class NodoPrograma(NodoAST):
    coral: str | None
    encabezados: list[NodoAST]
    elementos: list[NodoAST]

    def _etiqueta(self) -> str:
        return f"PROGRAMA  CORAL '{self.coral}'" if self.coral else "PROGRAMA"

    def _hijos(self) -> list[NodoAST]:
        hijos: list[NodoAST] = []
        if self.encabezados:
            hijos.append(_GrupoAST("ENCABEZADO", self.encabezados))
        if self.elementos:
            hijos.append(_GrupoAST("ELEMENTOS", self.elementos))
        return hijos


# ── Encabezado ───────────────────────────────────────────────────────────────

@dataclass
class NodoTonalidad(NodoAST):
    nota: str       # E, F#, Bb...
    modo: str       # MAJOR | MINOR

    def _etiqueta(self) -> str:
        return f"KEY  {self.nota} {self.modo}"


@dataclass
class NodoTempo(NodoAST):
    valor: int      # negras por minuto

    def _etiqueta(self) -> str:
        return f"TEMPO  ♩ = {self.valor}"


@dataclass
class NodoCompas(NodoAST):
    numerador: int
    denominador: int

    def _etiqueta(self) -> str:
        return f"TIME  {self.numerador}/{self.denominador}"


# ── Elementos ────────────────────────────────────────────────────────────────

@dataclass
class NodoMeasure(NodoAST):
    numero: int
    eventos: list[NodoAST]

    def _etiqueta(self) -> str:
        return f"MEASURE  {self.numero}"

    def _hijos(self) -> list[NodoAST]:
        return list(self.eventos)


@dataclass
class NodoRepeat(NodoAST):
    veces: int
    elementos: list[NodoAST]

    def _etiqueta(self) -> str:
        return f"REPEAT  ×{self.veces}"

    def _hijos(self) -> list[NodoAST]:
        return list(self.elementos)


# ── Eventos ──────────────────────────────────────────────────────────────────

@dataclass
class NodoAcorde(NodoAST):
    duracion: str               # WHOLE | HALF | QUARTER | EIGHTH | SIXTEENTH
    soprano: str                # nota con octava: B4
    alto: str
    tenor: str
    bajo: str
    fermata: bool = False

    def _etiqueta(self) -> str:
        sufijo = "  𝄐 FERMATA" if self.fermata else ""
        return f"CHORD  {self.duracion}{sufijo}"

    def _hijos(self) -> list[NodoAST]:
        return [
            _EtiquetaAST(f"SOPRANO  {self.soprano}"),
            _EtiquetaAST(f"ALTO     {self.alto}"),
            _EtiquetaAST(f"TENOR    {self.tenor}"),
            _EtiquetaAST(f"BASS     {self.bajo}"),
        ]


@dataclass
class NodoSilencio(NodoAST):
    duracion: str

    def _etiqueta(self) -> str:
        return f"REST  {self.duracion}"


# ── Nodos auxiliares ─────────────────────────────────────────────────────────

@dataclass
class _GrupoAST(NodoAST):
    titulo: str
    elementos: list[NodoAST]

    def _etiqueta(self) -> str:
        return self.titulo

    def _hijos(self) -> list[NodoAST]:
        return list(self.elementos)


@dataclass
class _EtiquetaAST(NodoAST):
    texto: str

    def _etiqueta(self) -> str:
        return self.texto
