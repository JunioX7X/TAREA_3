# Generador de Escenarios de Prueba para Tarea 3

def generar_escenario_1():
    """Escenario 1: Ejemplo del enunciado (Deadlock garantizado)"""
    with open('escenario_1_deadlock.txt', 'w') as f:
        f.write("""r1,r2,r3
0,p1,r1
1,p2,r2
2,p3,r3
3,p1,r2
4,p2,r3
5,p3,r1
10,p1""")
    print("✓ Escenario 1 creado: escenario_1_deadlock.txt")
    print("  Descripción: 3 procesos, 3 recursos - Deadlock en tiempo 5")


def generar_escenario_2():
    """Escenario 2: Sin deadlock (ejecución exitosa)"""
    with open('escenario_2_sin_deadlock.txt', 'w') as f:
        f.write("""r1,r2,r3
0,p1,r1
1,p2,r2
2,p1,r3
3,p1
5,p2,r1
6,p2
8,p3,r2
10,p3""")
    print("✓ Escenario 2 creado: escenario_2_sin_deadlock.txt")
    print("  Descripción: Procesos terminan antes de crear deadlock")


def generar_escenario_3():
    """Escenario 3: Cinco procesos compitiendo por dos recursos"""
    with open('escenario_3_cinco_procesos.txt', 'w') as f:
        f.write("""r1,r2
0,p1,r1
1,p2,r2
2,p3,r1
3,p4,r2
4,p5,r1
5,p1,r2
6,p2,r1
7,p3,r2
8,p4,r1
9,p5,r2
15,p1
20,p2
25,p3""")
    print("✓ Escenario 3 creado: escenario_3_cinco_procesos.txt")
    print("  Descripción: 5 procesos (P1-P5) compitiendo por 2 recursos (R1-R2)")


def generar_escenario_4():
    """Escenario 4: Deadlock complejo con múltiples ciclos"""
    with open('escenario_4_multiple_deadlock.txt', 'w') as f:
        f.write("""r1,r2,r3,r4
0,p1,r1
1,p2,r2
2,p3,r3
3,p4,r4
4,p1,r2
5,p2,r3
6,p3,r4
7,p4,r1
12,p1
13,p2""")
    print("✓ Escenario 4 creado: escenario_4_multiple_deadlock.txt")
    print("  Descripción: 4 procesos, 4 recursos - Ciclo completo")


def generar_escenario_5():
    """Escenario 5: Alta contención (muchos procesos, pocos recursos)"""
    with open('escenario_5_alta_contencion.txt', 'w') as f:
        contenido = "r1,r2\n"
        # 8 procesos compitiendo por solo 2 recursos
        for i in range(1, 9):
            tiempo = i - 1
            recurso = 'r1' if i % 2 == 1 else 'r2'
            contenido += f"{tiempo},p{i},{recurso}\n"

        # Segunda ronda de solicitudes
        for i in range(1, 9):
            tiempo = i + 7
            recurso = 'r2' if i % 2 == 1 else 'r1'
            contenido += f"{tiempo},p{i},{recurso}\n"

        # Algunos terminan
        contenido += "20,p1\n"
        contenido += "22,p2\n"
        contenido += "25,p3\n"

        f.write(contenido)
    print("✓ Escenario 5 creado: escenario_5_alta_contencion.txt")
    print("  Descripción: 8 procesos compitiendo por 2 recursos")


def generar_escenario_6():
    """Escenario 6: Caso extremo - un solo recurso"""
    with open('escenario_6_un_recurso.txt', 'w') as f:
        contenido = "r1\n"
        for i in range(1, 6):
            contenido += f"{i - 1},p{i},r1\n"
        contenido += "10,p1\n"
        contenido += "11,p2\n"
        contenido += "12,p3\n"
        f.write(contenido)
    print("✓ Escenario 6 creado: escenario_6_un_recurso.txt")
    print("  Descripción: 5 procesos compitiendo por 1 único recurso")


def generar_escenario_7():
    """Escenario 7: Deadlock parcial (solo algunos procesos bloqueados)"""
    with open('escenario_7_deadlock_parcial.txt', 'w') as f:
        f.write("""r1,r2,r3
0,p1,r1
1,p2,r2
2,p3,r3
3,p4,r3
4,p1,r2
5,p2,r1
8,p3
10,p4""")
    print("✓ Escenario 7 creado: escenario_7_deadlock_parcial.txt")
    print("  Descripción: P1 y P2 en deadlock, P3 y P4 terminan normalmente")


def generar_todos_escenarios():
    """Genera todos los escenarios de prueba"""
    print("=" * 60)
    print("GENERANDO ESCENARIOS DE PRUEBA")
    print("=" * 60)
    print()

    generar_escenario_1()
    print()
    generar_escenario_2()
    print()
    generar_escenario_3()
    print()
    generar_escenario_4()
    print()
    generar_escenario_5()
    print()
    generar_escenario_6()
    print()
    generar_escenario_7()

    print()
    print("=" * 60)
    print(" Todos los escenarios han sido generados")
    print("=" * 60)
    print("\nArchivos creados:")
    print("  1. escenario_1_deadlock.txt - Deadlock garantizado")
    print("  2. escenario_2_sin_deadlock.txt - Sin deadlock")
    print("  3. escenario_3_cinco_procesos.txt - 5 procesos, 2 recursos")
    print("  4. escenario_4_multiple_deadlock.txt - Ciclo completo")
    print("  5. escenario_5_alta_contencion.txt - 8 procesos, 2 recursos")
    print("  6. escenario_6_un_recurso.txt - 1 solo recurso")
    print("  7. escenario_7_deadlock_parcial.txt - Deadlock parcial")


if __name__ == "__main__":
    generar_todos_escenarios()

    print("\n" + "=" * 60)
    print("ANÁLISIS ESPERADO DE CADA ESCENARIO")
    print("=" * 60)
    print()
    print("ESCENARIO 1: Deadlock clásico")
    print("  - P1 → R2 → P2 → R3 → P3 → R1 → P1")
    print("  - Todos los procesos bloqueados")
    print()
    print("ESCENARIO 2: Sin deadlock")
    print("  - Los procesos terminan antes de crear ciclos")
    print("  - Liberan recursos para otros procesos")
    print()
    print("ESCENARIO 3: Alta probabilidad de deadlock")
    print("  - 5 procesos compitiendo por 2 recursos")
    print("  - Múltiples solicitudes cruzadas")
    print()
    print("ESCENARIO 4: Deadlock en cadena")
    print("  - Ciclo de 4 procesos y 4 recursos")
    print("  - P1→P2→P3→P4→P1")
    print()
    print("ESCENARIO 5: Starvation")
    print("  - 8 procesos, solo 2 recursos")
    print("  - Algunos procesos pueden nunca obtener recursos")
    print()
    print("ESCENARIO 6: Serialización forzada")
    print("  - Solo 1 recurso disponible")
    print("  - Procesos deben ejecutar secuencialmente")
    print()
    print("ESCENARIO 7: Deadlock parcial")
    print("  - P1 y P2 en deadlock mutuo")
    print("  - P3 y P4 completan exitosamente")