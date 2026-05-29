"""
examples.py — Batería de pruebas automáticas para el PDA
Ejecutar: python examples.py
"""

from pda import PDA


TESTS = [
    # (expresión, esperado, descripción)
    ("()",              True,  "Par simple de paréntesis"),
    ("[]",              True,  "Par simple de corchetes"),
    ("{}",              True,  "Par simple de llaves"),
    ("({[]})",          True,  "Anidamiento completo"),
    ("(a + [b * {c}])", True,  "Con variables e ignorables"),
    ("[](){}",          True,  "Múltiples pares consecutivos"),
    ("((()))",          True,  "Paréntesis triplemente anidados"),
    ("{[()()]}",        True,  "Mixto con múltiples hijos"),
    ("",                True,  "Cadena vacía (ε)"),
    ("hola mundo",      True,  "Sin símbolos de agrupación"),

    ("(",               False, "Solo abre, no cierra"),
    (")",               False, "Solo cierra sin abrir"),
    ("([)]",            False, "Cruce de tipos"),
    ("{(})",            False, "Llave cierra paréntesis"),
    ("(((",             False, "Tres aperturas sin cierre"),
    ("}}",              False, "Doble cierre sin apertura"),
    ("([{}]",           False, "Falta cerrar paréntesis externo"),
    ("][",              False, "Orden invertido"),
]


def run_tests():
    passed = 0
    failed = 0
    print("\n" + "=" * 65)
    print("  BATERÍA DE PRUEBAS — VALIDADOR PDA")
    print("=" * 65)
    print(f"  {'#':<4} {'Esperado':<10} {'Obtenido':<10} {'OK':<5} Descripción")
    print("  " + "-" * 60)

    for i, (expr, expected, desc) in enumerate(TESTS, 1):
        pda = PDA(expr)
        pda.run()
        result = pda.accepted
        ok = result == expected
        status = "✅" if ok else "❌"
        exp_str = "ACEPTA" if expected else "RECHAZA"
        got_str = "ACEPTA" if result else "RECHAZA"
        expr_display = f'"{expr}"' if expr else "(vacía)"
        print(f"  {i:<4} {exp_str:<10} {got_str:<10} {status}    {desc} — {expr_display}")

        if ok:
            passed += 1
        else:
            failed += 1

    print("=" * 65)
    print(f"  Resultado: {passed}/{len(TESTS)} pruebas pasadas", end="")
    if failed == 0:
        print("¡Todas correctas!")
    else:
        print(f"{failed} fallidas")
    print()


if __name__ == "__main__":
    run_tests()
