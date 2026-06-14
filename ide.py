"""ide.py – BachScript IDE (customtkinter, interfaz moderna)

Cáscara gráfica sobre el analizador léxico-sintáctico de BachScript.
No reimplementa nada: el editor llama al mismo lexer y parser que la
línea de comandos. El resaltado de sintaxis incluso reutiliza el lexer
real para clasificar cada token.

Requiere customtkinter (pip install customtkinter) solo para la interfaz;
el analizador en sí (main.py) no necesita ninguna dependencia externa.

    python ide.py
"""

import io
import os
import re
import sys
import contextlib
import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bach_token import TokenType, KEYWORDS
from lexer import Lexer
from parser import Parser
from lexer_errors import filas_catalogo_lexico
from parser_errors import filas_catalogo_sintactico
from bachscript_lenguaje import CATEGORIAS, ESTRUCTURA_PROGRAMA


# ── Paleta ─────────────────────────────────────────────────────────────────────

BG_EDITOR = "#1e1e1e"
BG_PANEL  = "#1a1a1a"
TXT       = "#d4d4d4"
TENUE     = "#858585"
OK        = "#89d185"
ERR       = "#f44747"
LINEA_ERR = "#3d1515"

C_ESTRUCTURA = "#569cd6"
C_ENCABEZADO = "#c586c0"
C_VOCES      = "#4ec9b0"
C_EVENTO     = "#dcdcaa"
C_DURACION   = "#ce9178"
C_NOTA       = "#b5cea8"
C_COMENT     = "#6a9955"

_TAG_POR_TIPO = {
    TokenType.CHORALE: "estructura", TokenType.MEASURE: "estructura",
    TokenType.REPEAT: "estructura", TokenType.END: "estructura",
    TokenType.KEY: "encabezado", TokenType.TEMPO: "encabezado",
    TokenType.TIME: "encabezado", TokenType.MAJOR: "encabezado",
    TokenType.MINOR: "encabezado",
    TokenType.SOPRANO: "voces", TokenType.ALTO: "voces",
    TokenType.TENOR: "voces", TokenType.BASS: "voces",
    TokenType.CHORD: "evento", TokenType.REST: "evento",
    TokenType.FERMATA: "evento",
    TokenType.WHOLE: "duracion", TokenType.HALF: "duracion",
    TokenType.QUARTER: "duracion", TokenType.EIGHTH: "duracion",
    TokenType.SIXTEENTH: "duracion",
    TokenType.NOTA: "nota",
}

FUENTE_MONO = ("Consolas", 13)
FUENTE_MONO_S = ("Consolas", 11)


# ── Canvas de números de línea ────────────────────────────────────────────────

class NumeroLinea(tk.Canvas):
    """Números de línea sincronizados con el editor."""

    def __init__(self, master, editor: tk.Text, **kwargs):
        super().__init__(master, width=48, bg=BG_PANEL, highlightthickness=0, **kwargs)
        self._editor = editor
        self._after_id = None
        for seq in ("<KeyRelease>", "<ButtonRelease>", "<MouseWheel>",
                    "<Button-4>", "<Button-5>", "<Configure>"):
            editor.bind(seq, self._programar, add="+")

    def _programar(self, _=None):
        if self._after_id:
            self.after_cancel(self._after_id)
        self._after_id = self.after_idle(self._redibujar)

    def _redibujar(self):
        self._after_id = None
        self.delete("all")
        self.create_line(46, 0, 46, self.winfo_height(), fill="#3c3c3c")
        fuente = self._editor.cget("font")
        i = self._editor.index("@0,0")
        while True:
            info = self._editor.dlineinfo(i)
            if info is None:
                break
            y, h = info[1], info[3]
            num = i.split(".")[0]
            self.create_text(40, y + h // 2, anchor="e", text=num,
                             fill=TENUE, font=fuente)
            siguiente = self._editor.index(f"{i}+1line")
            if siguiente == i:
                break
            i = siguiente

    def refrescar(self):
        self.after_idle(self._redibujar)


# ── IDE principal ─────────────────────────────────────────────────────────────

class IDE(ctk.CTk):
    _TITULO = "BachScript IDE"
    _EXT = ".bs"

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        ttk.Style().theme_use("clam")

        self._dir = os.path.dirname(os.path.abspath(__file__))
        self.title(self._TITULO)
        self.geometry("1280x780")
        self.minsize(940, 600)

        self._archivo: str | None = None
        self._tokens: list = []
        self._ast = None

        self._crear_barra()
        self._crear_cuerpo()
        self._crear_statusbar()
        self._configurar_tags_editor()
        self._configurar_atajos()

        self._editor.insert("1.0", _CODIGO_INICIAL)
        self._colorear()
        self._numeros.refrescar()

    # ── Barra superior ──────────────────────────────────────────────────────────

    def _crear_barra(self):
        barra = ctk.CTkFrame(self, fg_color="#2a2a2a", height=52, corner_radius=0)
        barra.pack(fill="x")
        barra.pack_propagate(False)

        izq = ctk.CTkFrame(barra, fg_color="transparent")
        izq.pack(side="left", padx=12, pady=8)
        ctk.CTkLabel(izq, text="BachScript", text_color="white",
                     font=("Consolas", 15, "bold")).pack(side="left", padx=(0, 16))
        for texto, cmd, ancho in (("Nuevo", self._nuevo, 78), ("Abrir", self._abrir, 78),
                                  ("Guardar", self._guardar, 86),
                                  ("Guardar como", self._guardar_como, 120),
                                  ("Ejemplos", self._menu_ejemplos, 92)):
            ctk.CTkButton(izq, text=texto, width=ancho, height=30,
                          font=("Segoe UI", 11), command=cmd).pack(side="left", padx=3)
        self._indicador = ctk.CTkLabel(izq, text="●", text_color="#555555",
                                       font=("Consolas", 18))
        self._indicador.pack(side="left", padx=(12, 4))
        ctk.CTkButton(izq, text="▶  Compilar  (F5)", width=150, height=30,
                      font=("Segoe UI", 11, "bold"), fg_color="#0e7a3f",
                      hover_color="#0a5e30", command=self._compilar).pack(side="left", padx=4)

    def _menu_ejemplos(self):
        menu = tk.Menu(self, tearoff=0, bg=BG_PANEL, fg=TXT,
                       activebackground="#0e639c", activeforeground="white")
        ejemplos = sorted(f for f in os.listdir(self._dir) if f.endswith(self._EXT))
        if not ejemplos:
            menu.add_command(label="(no hay archivos .bs)", state="disabled")
        for nombre in ejemplos:
            menu.add_command(label=nombre,
                             command=lambda n=nombre: self._cargar_archivo(os.path.join(self._dir, n)))
        menu.tk_popup(self.winfo_pointerx(), self.winfo_pointery())

    # ── Cuerpo: editor + paneles ────────────────────────────────────────────────

    def _crear_cuerpo(self):
        cont = ctk.CTkFrame(self, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=6, pady=4)

        izq = ctk.CTkFrame(cont, fg_color="#3c3c3c", corner_radius=6)
        izq.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self._editor = tk.Text(izq, bg=BG_EDITOR, fg=TXT, insertbackground="white",
                               insertwidth=2, font=FUENTE_MONO, undo=True, wrap="none",
                               relief="flat", bd=0, padx=6, pady=4,
                               selectbackground="#264f78")
        self._numeros = NumeroLinea(izq, self._editor)
        sb = ctk.CTkScrollbar(izq, command=self._on_scroll_editor)
        sb.pack(side="right", fill="y", padx=(0, 2), pady=2)
        self._editor.configure(yscrollcommand=sb.set)
        self._numeros.pack(side="left", fill="y", padx=(2, 0), pady=2)
        self._editor.pack(side="left", fill="both", expand=True, padx=(0, 2), pady=2)
        self._editor.bind("<KeyRelease>", self._on_edicion)
        self._editor.bind("<ButtonRelease>", lambda _: self._actualizar_cursor())

        der = ctk.CTkFrame(cont, fg_color="transparent", width=520)
        der.pack(side="right", fill="both", expand=True, padx=(4, 0))
        self._tabs = ctk.CTkTabview(der, fg_color=BG_PANEL)
        self._tabs.pack(fill="both", expand=True)
        self._tab_terminal = self._panel_texto(self._tabs.add("Terminal"))
        self._tabla_tokens = self._panel_tokens(self._tabs.add("Tokens"))
        self._panel_simbolos(self._tabs.add("Símbolos"))
        self._tab_ast = self._panel_texto(self._tabs.add("AST"))
        self._panel_catalogo(self._tabs.add("Catálogo"))
        self._panel_ayuda(self._tabs.add("Ayuda"))
        self._tabs.set("Terminal")

    def _panel_texto(self, parent) -> tk.Text:
        txt = tk.Text(parent, bg=BG_PANEL, fg=TXT, font=FUENTE_MONO_S, wrap="none",
                      relief="flat", bd=0, padx=8, pady=6, state="disabled",
                      insertbackground="white")
        sb = ctk.CTkScrollbar(parent, command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        return txt

    def _panel_tokens(self, parent) -> ttk.Treeview:
        s = ttk.Style()
        s.configure("Tok.Treeview", background=BG_PANEL, foreground=TXT,
                    fieldbackground=BG_PANEL, borderwidth=0, rowheight=22,
                    font=FUENTE_MONO_S)
        s.configure("Tok.Treeview.Heading", background="#2d2d2d", foreground="#4FC3F7",
                    borderwidth=0, font=("Consolas", 11, "bold"))
        s.map("Tok.Treeview", background=[("selected", "#0e639c")])
        cols = ("no", "tipo", "lexema", "linea", "col")
        tabla = ttk.Treeview(parent, columns=cols, show="headings", style="Tok.Treeview")
        for c, t, w in (("no", "No.", 44), ("tipo", "Token", 130),
                        ("lexema", "Lexema", 130), ("linea", "Línea", 60),
                        ("col", "Columna", 70)):
            tabla.heading(c, text=t)
            tabla.column(c, width=w, anchor="center")
        sb = ctk.CTkScrollbar(parent, command=tabla.yview)
        tabla.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        tabla.pack(side="left", fill="both", expand=True)
        return tabla

    def _treeview_aux(self, parent, columnas) -> ttk.Treeview:
        cols = tuple(c[0] for c in columnas)
        tabla = ttk.Treeview(parent, columns=cols, show="headings", style="Tok.Treeview")
        for cid, texto, w in columnas:
            tabla.heading(cid, text=texto)
            tabla.column(cid, width=w, anchor="w")
        sb = ctk.CTkScrollbar(parent, command=tabla.yview)
        tabla.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        tabla.pack(side="left", fill="both", expand=True)
        return tabla

    # ── Panel: Símbolos (tabla de símbolos) ──────────────────────────────────────

    def _panel_simbolos(self, parent):
        tabs = ctk.CTkTabview(parent, fg_color=BG_PANEL)
        tabs.pack(fill="both", expand=True)

        fid = tabs.add("Identificadores")
        self._lbl_ids = tk.Label(fid, text="  Identificadores únicos: 0", bg=BG_PANEL,
                                 fg=TENUE, font=("Segoe UI", 9), anchor="w")
        self._lbl_ids.pack(fill="x")
        self._tabla_ids = self._treeview_aux(
            fid, (("lexema", "Lexema", 160), ("linea", "Primera línea", 100),
                  ("col", "Columna", 80), ("reps", "Repeticiones", 100)))

        fkw = tabs.add("Palabras reservadas")
        tabla_kw = self._treeview_aux(fkw, (("kw", "Palabra reservada", 260),))
        for p in sorted(KEYWORDS.keys()):
            tabla_kw.insert("", "end", values=(p,))

    def _actualizar_simbolos(self):
        self._tabla_ids.delete(*self._tabla_ids.get_children())
        vistos: dict[str, list] = {}
        for t in self._tokens:
            if t.tipo == TokenType.ID:
                if t.valor not in vistos:
                    vistos[t.valor] = [t.linea, t.columna, 1]
                else:
                    vistos[t.valor][2] += 1
        self._lbl_ids.config(text=f"  Identificadores únicos: {len(vistos)}")
        for nombre, (ln, col, reps) in vistos.items():
            self._tabla_ids.insert("", "end", values=(nombre, ln, col, reps))

    # ── Panel: Catálogo de errores ───────────────────────────────────────────────

    def _panel_catalogo(self, parent):
        ctk.CTkLabel(parent, text="Doble clic en una fila para cargar el ejemplo y analizarlo.",
                     text_color=TENUE, font=("Segoe UI", 10), anchor="w").pack(fill="x", pady=(2, 4))
        tabs = ctk.CTkTabview(parent, fg_color=BG_PANEL)
        tabs.pack(fill="both", expand=True)
        self._llenar_catalogo(self._tabla_catalogo(tabs.add("Léxico")), filas_catalogo_lexico())
        self._llenar_catalogo(self._tabla_catalogo(tabs.add("Sintáctico")), filas_catalogo_sintactico())

    def _tabla_catalogo(self, parent) -> ttk.Treeview:
        tabla = self._treeview_aux(
            parent, (("codigo", "Código", 175), ("descripcion", "Cuándo ocurre", 230),
                     ("ejemplo", "Ejemplo inválido", 240)))
        tabla.bind("<Double-1>", self._catalogo_doble_clic)
        return tabla

    def _llenar_catalogo(self, tabla: ttk.Treeview, filas: list[dict]):
        tabla._ejemplos = {}
        for fila in filas:
            codigo = fila["codigo"]
            ej = fila.get("ejemplo", "")
            tabla._ejemplos[codigo] = ej
            ej_corto = ej.replace("\n", " ↵ ")
            if len(ej_corto) > 70:
                ej_corto = ej_corto[:67] + "…"
            tabla.insert("", "end", iid=codigo,
                         values=(codigo, fila.get("descripcion", ""), ej_corto))

    def _catalogo_doble_clic(self, event):
        tabla = event.widget
        sel = tabla.selection()
        if not sel:
            return
        ejemplo = getattr(tabla, "_ejemplos", {}).get(sel[0], "")
        if not ejemplo.strip():
            messagebox.showinfo("Catálogo", "Este código no tiene un ejemplo cargable.")
            return
        self._editor.delete("1.0", "end")
        self._editor.insert("1.0", ejemplo)
        self._archivo = None
        self.title(self._TITULO)
        self._colorear()
        self._numeros.refrescar()
        self._compilar()

    def _panel_ayuda(self, parent):
        txt = tk.Text(parent, bg=BG_PANEL, fg=TXT, font=FUENTE_MONO_S, wrap="word",
                      relief="flat", bd=0, padx=10, pady=8, spacing1=2, spacing3=2)
        sb = ctk.CTkScrollbar(parent, command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        txt.tag_configure("titulo", foreground="#569cd6",
                          font=("Consolas", 12, "bold"), spacing1=8)
        txt.tag_configure("kw", foreground="#dcdcaa", font=("Consolas", 11, "bold"))
        txt.tag_configure("arg", foreground=TENUE)
        txt.insert("end", ESTRUCTURA_PROGRAMA.strip() + "\n\n")
        for grupo in CATEGORIAS:
            txt.insert("end", grupo["titulo"] + "\n", "titulo")
            for kw, args, desc in grupo["items"]:
                txt.insert("end", f"  {kw} ", "kw")
                if args:
                    txt.insert("end", f"{args}", "arg")
                txt.insert("end", f"\n      {desc}\n")
            txt.insert("end", "\n")
        txt.configure(state="disabled")

    # ── Statusbar ───────────────────────────────────────────────────────────────

    def _crear_statusbar(self):
        barra = tk.Frame(self, bg="#007acc", height=24)
        barra.pack(fill="x", side="bottom")
        barra.pack_propagate(False)
        self._lbl_status = tk.Label(barra, text="  Listo", bg="#007acc", fg="white",
                                    font=("Segoe UI", 9), anchor="w")
        self._lbl_status.pack(side="left")
        self._lbl_cursor = tk.Label(barra, text="Ln 1, Col 1", bg="#007acc",
                                    fg="white", font=("Segoe UI", 9))
        self._lbl_cursor.pack(side="right", padx=10)
        self._barra_status = barra

    def _status(self, texto: str, color: str = "#007acc"):
        self._barra_status.config(bg=color)
        self._lbl_status.config(text=f"  {texto}", bg=color)
        self._lbl_cursor.config(bg=color)

    # ── Edición / resaltado ─────────────────────────────────────────────────────

    def _configurar_tags_editor(self):
        self._editor.tag_configure("estructura", foreground=C_ESTRUCTURA)
        self._editor.tag_configure("encabezado", foreground=C_ENCABEZADO)
        self._editor.tag_configure("voces", foreground=C_VOCES)
        self._editor.tag_configure("evento", foreground=C_EVENTO)
        self._editor.tag_configure("duracion", foreground=C_DURACION)
        self._editor.tag_configure("nota", foreground=C_NOTA)
        self._editor.tag_configure("com", foreground=C_COMENT,
                                   font=("Consolas", 13, "italic"))
        self._editor.tag_configure("error_line", background=LINEA_ERR)

    _TAGS_SINTAXIS = ("estructura", "encabezado", "voces", "evento",
                      "duracion", "nota", "com")

    def _on_edicion(self, _=None):
        self._colorear()
        self._actualizar_cursor()

    def _on_scroll_editor(self, *args):
        self._editor.yview(*args)
        self._numeros.refrescar()

    def _colorear(self):
        for tag in self._TAGS_SINTAXIS:
            self._editor.tag_remove(tag, "1.0", "end")
        texto = self._editor.get("1.0", "end-1c")
        for num, linea in enumerate(texto.split("\n"), 1):
            i = linea.find("//")
            if i != -1:
                self._editor.tag_add("com", f"{num}.{i}", f"{num}.end")
        for t in Lexer(texto).tokenizar():
            if not t.valor or t.tipo == TokenType.EOF:
                continue
            tag = _TAG_POR_TIPO.get(t.tipo)
            if tag:
                ini = f"{t.linea}.{t.columna - 1}"
                fin = f"{t.linea}.{t.columna - 1 + len(t.valor)}"
                self._editor.tag_add(tag, ini, fin)

    def _actualizar_cursor(self):
        linea, col = self._editor.index("insert").split(".")
        self._lbl_cursor.config(text=f"Ln {linea}, Col {int(col) + 1}")

    # ── Compilar (2 fases) ──────────────────────────────────────────────────────

    def _compilar(self):
        codigo = self._editor.get("1.0", "end-1c")
        self._editor.tag_remove("error_line", "1.0", "end")
        self._status("Analizando…")
        self.update_idletasks()

        lexer = Lexer(codigo)
        self._tokens = lexer.tokenizar()
        err_lex = lexer.errores
        parser = Parser(self._tokens)
        self._ast = parser.parsear()
        err_sin = parser.errores

        self._pintar_terminal(err_lex, err_sin)
        self._marcar_lineas_error(err_lex + err_sin)
        self._llenar_tokens()
        self._actualizar_simbolos()
        self._llenar_ast()

        total = len(err_lex) + len(err_sin)
        if total:
            self._indicador.configure(text_color="#FF6B6B")
            self._status(f"{total} error(es) — revisa la pestaña Terminal", ERR)
        else:
            self._indicador.configure(text_color="#81C784")
            n = sum(1 for t in self._tokens if t.tipo.name not in ("EOF", "ERROR"))
            self._status(f"Análisis exitoso — {n} tokens generados", "#107c10")
        self._tabs.set("Terminal")

    # ── Pintado de paneles ──────────────────────────────────────────────────────

    def _esc(self, txt: tk.Text):
        txt.config(state="normal")
        txt.delete("1.0", "end")
        return txt

    def _fin(self, txt: tk.Text):
        txt.config(state="disabled")

    def _pintar_terminal(self, err_lex, err_sin):
        t = self._esc(self._tab_terminal)
        for nombre, etiqueta, errores in (
            ("Léxico", "[1/2]", err_lex),
            ("Sintáctico", "[2/2]", err_sin),
        ):
            if errores:
                self._linea(t, f"{etiqueta} Análisis {nombre}: {len(errores)} error(es)\n", ERR)
                for e in errores:
                    self._error_clickeable(t, e, ERR)
            else:
                self._linea(t, f"{etiqueta} Análisis {nombre}: sin errores  ✓\n", OK)
            self._linea(t, "\n")

        if not (err_lex or err_sin):
            self._linea(t, "Análisis completado sin errores. ✓\n", OK)
        self._fin(t)

    def _linea(self, txt: tk.Text, texto: str, color: str = TXT):
        txt.tag_configure(color, foreground=color)
        txt.insert("end", texto, color)

    def _error_clickeable(self, txt: tk.Text, error_str: str, color: str):
        m = re.search(r"Línea (\d+)", error_str)
        linea = int(m.group(1)) if m else None
        ini = txt.index("end")
        txt.insert("end", f"  • {error_str}\n")
        fin = txt.index("end-1c")
        tag = f"e{ini.replace('.', '_')}"
        txt.tag_configure(tag, foreground=color, underline=bool(linea))
        txt.tag_add(tag, ini, fin)
        if linea is not None:
            txt.tag_bind(tag, "<Button-1>", lambda _e, l=linea: self._ir_a_linea(l))
            txt.tag_bind(tag, "<Enter>", lambda _e: txt.config(cursor="hand2"))
            txt.tag_bind(tag, "<Leave>", lambda _e: txt.config(cursor=""))

    def _marcar_lineas_error(self, errores):
        for e in errores:
            m = re.search(r"Línea (\d+)", e)
            if m:
                ln = m.group(1)
                self._editor.tag_add("error_line", f"{ln}.0", f"{ln}.end+1c")

    def _ir_a_linea(self, linea: int):
        self._editor.see(f"{linea}.0")
        self._editor.mark_set("insert", f"{linea}.0")
        self._editor.focus_set()

    def _llenar_tokens(self):
        self._tabla_tokens.delete(*self._tabla_tokens.get_children())
        for i, t in enumerate(self._tokens, start=1):
            lexema = "EOF" if t.tipo.name == "EOF" else t.valor
            self._tabla_tokens.insert("", "end",
                                      values=(i, t.tipo.name, lexema, t.linea, t.columna))

    def _llenar_ast(self):
        t = self._esc(self._tab_ast)
        if self._ast is not None:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self._ast.imprimir()
            t.insert("1.0", buf.getvalue())
        self._fin(t)

    # ── Archivos ────────────────────────────────────────────────────────────────

    def _nuevo(self):
        self._editor.delete("1.0", "end")
        self._archivo = None
        self.title(self._TITULO)
        self._colorear()
        self._status("Nuevo archivo")

    def _abrir(self):
        ruta = filedialog.askopenfilename(
            initialdir=self._dir,
            filetypes=[("BachScript", "*.bs"), ("Todos", "*.*")])
        if ruta:
            self._cargar_archivo(ruta)

    def _cargar_archivo(self, ruta: str):
        try:
            with open(ruta, encoding="utf-8") as f:
                contenido = f.read()
        except OSError as exc:
            messagebox.showerror("Abrir", f"No se pudo abrir:\n{exc}")
            return
        self._editor.delete("1.0", "end")
        self._editor.insert("1.0", contenido)
        self._archivo = ruta
        self.title(f"{self._TITULO} — {os.path.basename(ruta)}")
        self._colorear()
        self._numeros.refrescar()
        self._status(f"Abierto: {os.path.basename(ruta)}")

    def _guardar(self):
        if not self._archivo:
            return self._guardar_como()
        self._escribir_archivo(self._archivo)

    def _guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            initialdir=self._dir, defaultextension=".bs",
            initialfile=os.path.basename(self._archivo) if self._archivo else "coral.bs",
            filetypes=[("BachScript", "*.bs"), ("Todos", "*.*")])
        if not ruta:
            return
        self._archivo = ruta
        self._escribir_archivo(ruta)

    def _escribir_archivo(self, ruta: str):
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(self._editor.get("1.0", "end-1c"))
        except OSError as exc:
            messagebox.showerror("Guardar", f"No se pudo guardar:\n{exc}")
            return
        self.title(f"{self._TITULO} — {os.path.basename(ruta)}")
        self._status(f"Guardado: {os.path.basename(ruta)}")

    # ── Atajos ──────────────────────────────────────────────────────────────────

    def _configurar_atajos(self):
        self.bind_all("<Control-n>", lambda _: self._nuevo())
        self.bind_all("<Control-o>", lambda _: self._abrir())
        self.bind_all("<Control-s>", lambda _: self._guardar())
        self.bind_all("<Control-Shift-S>", lambda _: self._guardar_como())
        self.bind_all("<F5>", lambda _: self._compilar())


# ── Coral de bienvenida ───────────────────────────────────────────────────────

_CODIGO_INICIAL = """// Bienvenido a BachScript. Pulsa F5 (o ▶ Compilar) para analizar.

CHORALE JesuMeineFreude {
    KEY E MINOR
    TEMPO 72
    TIME 4/4

    MEASURE 1 {
        CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 };
        CHORD QUARTER { SOPRANO B4 ALTO G4 TENOR E4 BASS E3 };
        CHORD HALF    { SOPRANO A4 ALTO F#4 TENOR D4 BASS D3 };
    }
}
"""


if __name__ == "__main__":
    IDE().mainloop()
