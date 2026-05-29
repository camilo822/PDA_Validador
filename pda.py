"""
pda.py — Motor del Autómata de Pila (PDA)
Validador de expresiones con símbolos balanceados

Definición formal:
    M = (Q, Σ, Γ, δ, q0, Z0, F)
    Q  = { q_start, q_read, q_accept, q_reject }
    Σ  = cualquier carácter de texto
    Γ  = { (, [, {, Z }
    q0 = q_start
    Z0 = Z  (fondo de pila)
    F  = { q_accept }
"""

MATCH = {')': '(', ']': '[', '}': '{'}
OPENERS = set('([{')
CLOSERS = set(')]}')


class StepResult:
    """Resultado de un paso de ejecución del PDA."""

    def __init__(self, step, symbol, state, stack, action, accepted=None):
        self.step = step          # número de paso
        self.symbol = symbol      # símbolo leído (o 'ε' al final)
        self.state = state        # estado actual
        self.stack = list(stack)  # copia de la pila en ese instante
        self.action = action      # descripción de la transición
        self.accepted = accepted  # None = en proceso, True/False = final


class PDA:
    """
    Autómata de Pila Determinístico para validar expresiones balanceadas.

    Estados:
        q_start  → estado inicial, inicializa Z0
        q_read   → estado de lectura y procesamiento
        q_accept → aceptación (pila vacía al final)
        q_reject → rechazo (mismatch o pila vacía antes de tiempo)
    """

    STATES = ['q_start', 'q_read', 'q_accept', 'q_reject']
    INITIAL_STATE = 'q_start'
    ACCEPT_STATE = 'q_accept'
    REJECT_STATE = 'q_reject'
    BOTTOM = 'Z'

    def __init__(self, expression: str):
        self.expression = expression
        self.stack = []
        self.state = self.INITIAL_STATE
        self.trace: list[StepResult] = []

    def run(self) -> list[StepResult]:
        """Ejecuta el PDA completo y retorna la traza de pasos."""
        self.stack = [self.BOTTOM]
        self.state = 'q_read'
        self.trace = []

        # Paso 0: inicialización
        self.trace.append(StepResult(
            step=0,
            symbol='ε',
            state=self.state,
            stack=self.stack,
            action=f'Inicio. Pila inicializada con Z (fondo). Expresión: "{self.expression}"'
        ))

        # Procesar cada símbolo
        for i, symbol in enumerate(self.expression):
            step_num = i + 1

            if self.state == 'q_reject':
                break

            if symbol in OPENERS:
                self.stack.append(symbol)
                action = f'"{symbol}" es abridor → PUSH "{symbol}" en pila'

            elif symbol in CLOSERS:
                expected_opener = MATCH[symbol]
                if len(self.stack) <= 1:  # solo queda Z0
                    self.state = 'q_reject'
                    action = f'"{symbol}" es cerrador pero la pila está vacía → RECHAZO'
                elif self.stack[-1] != expected_opener:
                    top = self.stack[-1]
                    self.state = 'q_reject'
                    action = (f'"{symbol}" espera "{expected_opener}" en cima, '
                              f'pero encontró "{top}" → MISMATCH → RECHAZO')
                else:
                    popped = self.stack.pop()
                    action = f'"{symbol}" cierra "{popped}" → POP "{popped}" de pila'
            else:
                action = f'"{symbol}" no es símbolo de agrupación → se ignora, pila sin cambios'

            self.trace.append(StepResult(
                step=step_num,
                symbol=symbol,
                state=self.state,
                stack=self.stack,
                action=action
            ))

        # Paso final: verificar pila
        if self.state != 'q_reject':
            final_step = len(self.expression) + 1
            if self.stack == [self.BOTTOM]:
                self.state = 'q_accept'
                action = 'Fin de entrada. Pila solo tiene Z (fondo) → ACEPTADO ✓'
                accepted = True
            else:
                self.state = 'q_reject'
                unclosed = [s for s in self.stack if s != self.BOTTOM]
                action = f'Fin de entrada. Quedan sin cerrar: {unclosed} → RECHAZADO ✗'
                accepted = False

            self.trace.append(StepResult(
                step=final_step,
                symbol='ε',
                state=self.state,
                stack=self.stack,
                action=action,
                accepted=accepted
            ))
        else:
            # Marcar el último paso como rechazo
            self.trace[-1].accepted = False

        return self.trace

    @property
    def accepted(self) -> bool:
        return self.state == 'q_accept'
