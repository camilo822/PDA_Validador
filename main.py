"""
main.py — Punto de entrada del Validador PDA
Ejecuta la GUI de tkinter o el modo consola.
"""

import sys
from pda import PDA


def mode_cli():
    """Modo consola interactivo con traza detallada."""
    print("\n" + "=" * 60)
    print("  VALIDADOR DE EXPRESIONES BALANCEADAS — PDA")
    print("  Autómata de Pila Determinístico")
    print("=" * 60)
    print("  Símbolos válidos: ( ) [ ] { }")
    print("  Escribe 'salir' para terminar.\n")

    while True:
        expr = input("  Expresión: ").strip()
        if expr.lower() in ("salir", "exit", "q"):
            break
        if not expr:
            continue

        pda = PDA(expr)
        trace = pda.run()

        print(f"\n  {'Paso':<5} {'Símbolo':<10} {'Estado':<12} Acción")
        print("  " + "-" * 70)
        for step in trace:
            stack_str = " ".join(reversed(step.stack))
            print(f"  {step.step:<5} {step.symbol:<10} {step.state:<12} {step.action}")
            print(f"  {'':5} {'Pila →':<10} {stack_str}")
        print()

        if pda.accepted:
            print("RESULTADO: ACEPTADA — La expresión está correctamente balanceada.")
        else:
            print("RESULTADO: RECHAZADA — La expresión NO está balanceada.")
        print()


def mode_gui():
    """Lanza la interfaz gráfica tkinter."""
    try:
        from visualizer import launch
        launch()
    except ImportError as e:
        print(f"Error al cargar tkinter: {e}")
        print("Ejecutando en modo consola...")
        mode_cli()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        mode_cli()
    else:
        mode_gui()


if __name__ == "__main__":
    main()
