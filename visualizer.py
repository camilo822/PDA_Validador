"""
visualizer.py — Interfaz gráfica tkinter para el PDA
Muestra el diagrama de estados, la pila animada y la traza de ejecución.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from pda import PDA, StepResult


# ─── Paleta de colores ────────────────────────────────────────────────────────
BG        = "#1A1A1B"   # carbon black
PANEL     = "#242425"
ACCENT    = "#CCFF00"   # cyber lime
VIOLET    = "#8A2BE2"
CYAN      = "#00D4FF"
GRAY      = "#E0E0E0"
RED       = "#FF4444"
GREEN     = "#44FF88"
MUTED     = "#666666"
WHITE     = "#FFFFFF"
# ─────────────────────────────────────────────────────────────────────────────

FONT_MONO  = ("Courier New", 11)
FONT_TITLE = ("Courier New", 14, "bold")
FONT_BIG   = ("Courier New", 18, "bold")
FONT_SM    = ("Courier New", 9)


class PDAVisualizer:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Validador PDA — Expresiones Balanceadas")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.geometry("1100x720")

        self.trace: list[StepResult] = []
        self.current_step = 0
        self.animation_id = None

        self._build_ui()

    # ── Construcción de la interfaz ──────────────────────────────────────────

    def _build_ui(self):
        # ── Encabezado ──
        header = tk.Frame(self.root, bg=BG, pady=10)
        header.pack(fill="x", padx=20)
        tk.Label(header, text="▶ VALIDADOR DE EXPRESIONES BALANCEADAS",
                 font=FONT_TITLE, bg=BG, fg=ACCENT).pack(side="left")
        tk.Label(header, text="Autómata de Pila (PDA)",
                 font=FONT_SM, bg=BG, fg=MUTED).pack(side="left", padx=15)

        # ── Barra de entrada ──
        input_frame = tk.Frame(self.root, bg=PANEL, pady=8, padx=15)
        input_frame.pack(fill="x", padx=20, pady=(0, 10))

        tk.Label(input_frame, text="Expresión:", font=FONT_MONO,
                 bg=PANEL, fg=GRAY).pack(side="left")

        self.entry_var = tk.StringVar(value="({[a+b]})")
        self.entry = tk.Entry(input_frame, textvariable=self.entry_var,
                              font=("Courier New", 13), bg="#2A2A2B", fg=ACCENT,
                              insertbackground=ACCENT, relief="flat",
                              width=35, bd=4)
        self.entry.pack(side="left", padx=10)
        self.entry.bind("<Return>", lambda e: self._start_validation())

        self.btn_validate = tk.Button(input_frame, text="⚡ VALIDAR",
                                      font=FONT_MONO, bg=ACCENT, fg=BG,
                                      relief="flat", padx=12, cursor="hand2",
                                      command=self._start_validation)
        self.btn_validate.pack(side="left", padx=5)

        self.btn_step = tk.Button(input_frame, text="▶ SIGUIENTE PASO",
                                  font=FONT_MONO, bg=VIOLET, fg=WHITE,
                                  relief="flat", padx=12, cursor="hand2",
                                  state="disabled", command=self._next_step)
        self.btn_step.pack(side="left", padx=5)

        self.btn_auto = tk.Button(input_frame, text="⏩ AUTO",
                                  font=FONT_MONO, bg=CYAN, fg=BG,
                                  relief="flat", padx=12, cursor="hand2",
                                  state="disabled", command=self._auto_play)
        self.btn_auto.pack(side="left", padx=5)

        self.btn_reset = tk.Button(input_frame, text="↺ RESET",
                                   font=FONT_MONO, bg=PANEL, fg=MUTED,
                                   relief="flat", padx=12, cursor="hand2",
                                   command=self._reset)
        self.btn_reset.pack(side="left", padx=5)

        # ── Área principal (3 columnas) ──
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=20, pady=5)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=1)
        main.columnconfigure(2, weight=2)
        main.rowconfigure(0, weight=1)

        # Columna izquierda: diagrama de estados
        self._build_state_diagram(main)

        # Columna central: pila animada
        self._build_stack_view(main)

        # Columna derecha: traza de ejecución
        self._build_trace_view(main)

        # ── Barra de estado inferior ──
        self.status_var = tk.StringVar(value="Ingresa una expresión y presiona VALIDAR")
        status_bar = tk.Label(self.root, textvariable=self.status_var,
                              font=FONT_MONO, bg=PANEL, fg=CYAN,
                              anchor="w", pady=6, padx=15)
        status_bar.pack(fill="x", side="bottom")

        # ── Barra expresión resaltada ──
        self._build_expression_bar()

    def _build_state_diagram(self, parent):
        frame = tk.LabelFrame(parent, text=" DIAGRAMA DE ESTADOS ",
                              font=FONT_SM, bg=PANEL, fg=ACCENT,
                              bd=2, relief="groove")
        frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=5)

        self.state_canvas = tk.Canvas(frame, bg=PANEL, highlightthickness=0)
        self.state_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        self.state_canvas.bind("<Configure>", self._draw_state_diagram)

    def _build_stack_view(self, parent):
        frame = tk.LabelFrame(parent, text=" PILA (Stack) ",
                              font=FONT_SM, bg=PANEL, fg=ACCENT,
                              bd=2, relief="groove")
        frame.grid(row=0, column=1, sticky="nsew", padx=4, pady=5)

        self.stack_canvas = tk.Canvas(frame, bg=PANEL, highlightthickness=0,
                                      width=130)
        self.stack_canvas.pack(fill="both", expand=True, padx=5, pady=5)

    def _build_trace_view(self, parent):
        frame = tk.LabelFrame(parent, text=" TRAZA DE EJECUCIÓN ",
                              font=FONT_SM, bg=PANEL, fg=ACCENT,
                              bd=2, relief="groove")
        frame.grid(row=0, column=2, sticky="nsew", padx=(8, 0), pady=5)

        cols = ("Paso", "Símbolo", "Estado", "Acción")
        self.trace_tree = ttk.Treeview(frame, columns=cols, show="headings",
                                       style="PDA.Treeview")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("PDA.Treeview",
                        background=PANEL, foreground=GRAY,
                        fieldbackground=PANEL, rowheight=22,
                        font=("Courier New", 9))
        style.configure("PDA.Treeview.Heading",
                        background=BG, foreground=ACCENT,
                        font=("Courier New", 9, "bold"))
        style.map("PDA.Treeview",
                  background=[("selected", VIOLET)],
                  foreground=[("selected", WHITE)])

        widths = [45, 65, 80, 250]
        for col, w in zip(cols, widths):
            self.trace_tree.heading(col, text=col)
            self.trace_tree.column(col, width=w, anchor="center" if w < 150 else "w")

        scrollbar = ttk.Scrollbar(frame, orient="vertical",
                                  command=self.trace_tree.yview)
        self.trace_tree.configure(yscrollcommand=scrollbar.set)

        self.trace_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Tags de color
        self.trace_tree.tag_configure("accept", foreground=GREEN)
        self.trace_tree.tag_configure("reject", foreground=RED)
        self.trace_tree.tag_configure("current", background=VIOLET, foreground=WHITE)
        self.trace_tree.tag_configure("done", foreground=MUTED)

    def _build_expression_bar(self):
        frame = tk.Frame(self.root, bg=PANEL, pady=6, padx=15)
        frame.pack(fill="x", padx=20, pady=(0, 2))
        tk.Label(frame, text="Posición:", font=FONT_SM, bg=PANEL, fg=MUTED).pack(side="left")
        self.expr_label = tk.Label(frame, text="", font=("Courier New", 15),
                                   bg=PANEL, fg=GRAY)
        self.expr_label.pack(side="left", padx=10)

    # ── Diagrama de estados ──────────────────────────────────────────────────

    def _draw_state_diagram(self, event=None):
        c = self.state_canvas
        c.delete("all")
        w = c.winfo_width() or 320
        h = c.winfo_height() or 420

        states = {
            'q_read':   (w // 2, h * 0.28),
            'q_accept': (w * 0.25, h * 0.72),
            'q_reject': (w * 0.75, h * 0.72),
        }
        r = min(w, h) * 0.09
        current = getattr(self, '_current_state', 'q_read')

        labels = {
            'q_read':   'q_read\n(leyendo)',
            'q_accept': 'q_accept\n✓',
            'q_reject': 'q_reject\n✗',
        }
        colors = {
            'q_read':   CYAN,
            'q_accept': GREEN,
            'q_reject': RED,
        }

        # Flechas
        arrows = [
            ('q_read', 'q_read',   'abridor→PUSH\ncerrador→POP'),
            ('q_read', 'q_accept', 'ε, Z/Z\n(pila vacía)'),
            ('q_read', 'q_reject', 'mismatch\no pila vacía'),
        ]
        for src, dst, lbl in arrows:
            x1, y1 = states[src]
            x2, y2 = states[dst]
            if src == dst:  # auto-loop
                c.create_arc(x1 - r * 1.8, y1 - r * 1.8,
                             x1 + r * 0.4, y1 + r * 0.4,
                             start=0, extent=270, style="arc",
                             outline=MUTED, width=2)
                c.create_text(x1 + r * 1.3, y1 - r * 1.1,
                              text=lbl, font=FONT_SM, fill=MUTED, justify="center")
            else:
                dx, dy = x2 - x1, y2 - y1
                length = (dx**2 + dy**2) ** 0.5
                ux, uy = dx / length, dy / length
                sx, sy = x1 + ux * r, y1 + uy * r
                ex, ey = x2 - ux * r, y2 - uy * r
                col = GREEN if dst == 'q_accept' else (RED if dst == 'q_reject' else MUTED)
                c.create_line(sx, sy, ex, ey, fill=col, width=2, arrow="last",
                              arrowshape=(10, 12, 4))
                mx, my = (sx + ex) / 2 + uy * 15, (sy + ey) / 2 - ux * 15
                c.create_text(mx, my, text=lbl, font=FONT_SM, fill=col, justify="center")

        # Nodos
        for name, (x, y) in states.items():
            active = (name == current)
            fill = colors[name] if active else PANEL
            outline = colors[name]
            width = 3 if active else 1.5
            c.create_oval(x - r, y - r, x + r, y + r,
                          fill=fill, outline=outline, width=width)
            if name == 'q_accept':
                c.create_oval(x - r * 0.8, y - r * 0.8,
                              x + r * 0.8, y + r * 0.8,
                              outline=outline, width=1)
            fg = BG if active else colors[name]
            c.create_text(x, y, text=labels[name], font=("Courier New", 8, "bold"),
                          fill=fg, justify="center")

        # Flecha inicial
        sx, sy = states['q_read']
        c.create_line(sx, h * 0.05, sx, sy - r,
                      fill=ACCENT, width=2, arrow="last", arrowshape=(8, 10, 3))
        c.create_text(sx + 20, h * 0.1, text="inicio", font=FONT_SM, fill=ACCENT)

    # ── Pila animada ─────────────────────────────────────────────────────────

    def _draw_stack(self, stack: list[str]):
        c = self.stack_canvas
        c.delete("all")
        w = c.winfo_width() or 130
        h = c.winfo_height() or 400

        box_h = 36
        box_w = min(w - 20, 90)
        x0 = (w - box_w) // 2

        # Base de la pila
        c.create_rectangle(x0, h - 20, x0 + box_w, h - 18, fill=MUTED, outline="")

        total = len(stack)
        for i, sym in enumerate(stack):
            is_top = (i == total - 1)
            is_bottom = (sym == 'Z')
            y_top = h - 22 - (i + 1) * box_h
            y_bot = h - 22 - i * box_h

            if is_bottom:
                fill, outline, fg = "#333333", MUTED, MUTED
            elif is_top:
                fill, outline, fg = VIOLET, ACCENT, WHITE
            else:
                fill, outline, fg = "#2A2A2B", CYAN, CYAN

            c.create_rectangle(x0, y_top, x0 + box_w, y_bot,
                               fill=fill, outline=outline, width=1.5)
            c.create_text(x0 + box_w // 2, (y_top + y_bot) // 2,
                          text=sym, font=("Courier New", 14, "bold"), fill=fg)

        # Etiqueta TOP
        if total > 0:
            y_top = h - 22 - total * box_h
            c.create_text(x0 + box_w + 5, y_top + box_h // 2,
                          text="← TOP", font=FONT_SM, fill=ACCENT, anchor="w")

        # Etiqueta tamaño
        c.create_text(w // 2, 15, text=f"Tamaño: {total}", font=FONT_SM, fill=MUTED)

    # ── Lógica de validación ─────────────────────────────────────────────────

    def _start_validation(self):
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None

        expr = self.entry_var.get().strip()
        if not expr:
            messagebox.showwarning("Vacío", "Ingresa una expresión para validar.")
            return

        pda = PDA(expr)
        self.trace = pda.run()
        self.current_step = 0

        # Limpiar traza visual
        for row in self.trace_tree.get_children():
            self.trace_tree.delete(row)

        # Cargar todos los pasos en la tabla (opacos hasta que se active)
        for step in self.trace:
            stack_str = "".join(reversed(step.stack))
            tag = "done"
            if step.accepted is True:
                tag = "accept"
            elif step.accepted is False:
                tag = "reject"
            self.trace_tree.insert("", "end", iid=str(step.step),
                                   values=(step.step, step.symbol,
                                           step.state, step.action),
                                   tags=(tag,))

        self.btn_step.config(state="normal")
        self.btn_auto.config(state="normal")
        self.status_var.set(f'Expresión: "{expr}" — {len(self.trace)} pasos. Usa ▶ SIGUIENTE o ⏩ AUTO')

        # Mostrar paso 0
        self._render_step(0)

    def _render_step(self, idx: int):
        if idx >= len(self.trace):
            return

        step = self.trace[idx]
        self._current_state = step.state
        self._draw_state_diagram()
        self._draw_stack(step.stack)
        self._highlight_expression(step)

        # Resaltar fila actual en la tabla
        for s in self.trace_tree.get_children():
            tags = list(self.trace_tree.item(s, "tags"))
            if "current" in tags:
                tags.remove("current")
                self.trace_tree.item(s, tags=tags)

        iid = str(step.step)
        self.trace_tree.selection_set(iid)
        self.trace_tree.see(iid)

        # Actualizar estado
        state_color = {
            'q_read':   CYAN,
            'q_accept': GREEN,
            'q_reject': RED,
        }.get(step.state, GRAY)

        msg = f"Paso {step.step}/{len(self.trace)-1} | Estado: {step.state} | {step.action}"
        self.status_var.set(msg)

        if step.accepted is not None:
            result = "✓ ACEPTADA" if step.accepted else "✗ RECHAZADA"
            color = GREEN if step.accepted else RED
            self.status_var.set(f"{result} — {step.action}")
            self.btn_step.config(state="disabled")
            self.btn_auto.config(state="disabled")
            if self.animation_id:
                self.root.after_cancel(self.animation_id)
                self.animation_id = None

    def _highlight_expression(self, step: StepResult):
        expr = self.entry_var.get()
        parts = []
        for i, ch in enumerate(expr):
            pos = step.step - 1  # paso 0 es init, paso 1 es primer char
            if i < pos:
                parts.append(f"[{ch}]")
            elif i == pos:
                parts.append(f" ►{ch}◄ ")
            else:
                parts.append(f" {ch} ")
        self.expr_label.config(text="".join(parts))

    def _next_step(self):
        if self.current_step < len(self.trace) - 1:
            self.current_step += 1
        self._render_step(self.current_step)

    def _auto_play(self):
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
            self.btn_auto.config(text="⏩ AUTO")
            return

        self.btn_auto.config(text="⏸ PAUSA")

        def play():
            if self.current_step < len(self.trace) - 1:
                self.current_step += 1
                self._render_step(self.current_step)
                self.animation_id = self.root.after(700, play)
            else:
                self.btn_auto.config(text="⏩ AUTO")
                self.animation_id = None

        play()

    def _reset(self):
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        self.trace = []
        self.current_step = 0
        self._current_state = 'q_read'
        self.btn_step.config(state="disabled")
        self.btn_auto.config(state="normal", text="⏩ AUTO")
        for row in self.trace_tree.get_children():
            self.trace_tree.delete(row)
        self._draw_state_diagram()
        self._draw_stack(['Z'])
        self.expr_label.config(text="")
        self.status_var.set("Ingresa una expresión y presiona VALIDAR")


def launch():
    root = tk.Tk()
    app = PDAVisualizer(root)
    app._draw_state_diagram()
    app._draw_stack(['Z'])
    root.mainloop()


if __name__ == "__main__":
    launch()
