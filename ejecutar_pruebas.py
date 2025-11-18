"""
Script para ejecutar y analizar todos los escenarios de prueba
Genera un reporte comparativo de rendimiento
"""

import sys
import os
from typing import List, Dict
import time

# Importar las funciones del programa principal
# (Asumiendo que está en el mismo directorio)

class ResourceAllocationGraph:
    """Copia de la clase del programa principal"""
    def __init__(self):
        from collections import defaultdict
        self.processes = set()
        self.resources = set()
        self.solicita = defaultdict(list)
        self.asignado = {}
        self.cola_espera = defaultdict(list)
        self.tiempo_llegada = {}
        self.tiempo_inicio_espera = defaultdict(dict)
        self.tiempo_finalizacion = {}
        self.recursos_por_proceso = defaultdict(list)

    def agregar_recurso(self, recurso):
        self.resources.add(recurso)
        self.asignado[recurso] = None

    def agregar_proceso(self, proceso, tiempo):
        if proceso not in self.processes:
            self.processes.add(proceso)
            self.tiempo_llegada[proceso] = tiempo

    def solicitar_recurso(self, proceso, recurso, tiempo):
        from collections import defaultdict
        self.agregar_proceso(proceso, tiempo)

        if recurso not in self.resources:
            return

        if self.asignado[recurso] is None:
            self.asignado[recurso] = proceso
            self.recursos_por_proceso[proceso].append(recurso)
        else:
            self.solicita[proceso].append(recurso)
            self.cola_espera[recurso].append(proceso)
            self.tiempo_inicio_espera[proceso][recurso] = tiempo

    def liberar_proceso(self, proceso, tiempo):
        if proceso not in self.processes:
            return

        self.tiempo_finalizacion[proceso] = tiempo

        recursos_liberados = []
        for recurso, proc_asignado in self.asignado.items():
            if proc_asignado == proceso:
                recursos_liberados.append(recurso)

        for recurso in recursos_liberados:
            self.asignado[recurso] = None

            if self.cola_espera[recurso]:
                siguiente_proceso = self.cola_espera[recurso].pop(0)

                # Evitar error si el recurso no aparece en la lista solicita
                if recurso in self.solicita[siguiente_proceso]:
                    self.solicita[siguiente_proceso].remove(recurso)

                self.asignado[recurso] = siguiente_proceso
                self.recursos_por_proceso[siguiente_proceso].append(recurso)

        self.processes.discard(proceso)
        if proceso in self.solicita:
            del self.solicita[proceso]

    def detectar_ciclo(self):
        from collections import defaultdict
        grafo = defaultdict(list)

        for proceso, recursos_solicitados in self.solicita.items():
            for recurso in recursos_solicitados:
                if self.asignado[recurso] and self.asignado[recurso] != proceso:
                    grafo[proceso].append(self.asignado[recurso])

        visitado = set()
        en_pila = set()

        def dfs(nodo, ruta):
            if nodo in en_pila:
                idx = ruta.index(nodo)
                return True, ruta[idx:]

            if nodo in visitado:
                return False, []

            visitado.add(nodo)
            en_pila.add(nodo)
            ruta.append(nodo)

            for vecino in grafo[nodo]:
                hay_ciclo, ciclo = dfs(vecino, ruta[:])
                if hay_ciclo:
                    return True, ciclo

            en_pila.remove(nodo)
            return False, []

        for proceso in list(grafo.keys()):
            if proceso not in visitado:
                hay_ciclo, ciclo = dfs(proceso, [])
                if hay_ciclo:
                    return True, ciclo

        return False, []

    def calcular_metricas(self):
        completados = len(self.tiempo_finalizacion)

        tiempos_espera = []
        for proceso, recursos_dict in self.tiempo_inicio_espera.items():
            if proceso in self.tiempo_finalizacion:
                for recurso, tiempo_inicio in recursos_dict.items():
                    tiempo_fin_espera = self.tiempo_finalizacion[proceso]
                    tiempo_espera = tiempo_fin_espera - tiempo_inicio
                    tiempos_espera.append(tiempo_espera)

        tiempo_espera_promedio = sum(tiempos_espera) / len(tiempos_espera) if tiempos_espera else 0

        turnaround_times = []
        for proceso, tiempo_fin in self.tiempo_finalizacion.items():
            if proceso in self.tiempo_llegada:
                turnaround = tiempo_fin - self.tiempo_llegada[proceso]
                turnaround_times.append(turnaround)

        turnaround_promedio = sum(turnaround_times) / len(turnaround_times) if turnaround_times else 0

        return {
            'procesos_completados': completados,
            'tiempo_espera_promedio': tiempo_espera_promedio,
            'turnaround_promedio': turnaround_promedio,
            'procesos_bloqueados': len(self.processes)
        }


def leer_archivo_configuracion(nombre_archivo):
    acciones = []
    try:
        with open(nombre_archivo, 'r') as f:
            lineas = f.readlines()
            recursos = [r.strip() for r in lineas[0].strip().split(',')]
            acciones.append(('recursos', recursos))

            for linea in lineas[1:]:
                linea = linea.strip()
                if not linea:
                    continue

                partes = [p.strip() for p in linea.split(',')]
                tiempo = int(partes[0])
                proceso = partes[1]

                if len(partes) == 2:
                    acciones.append(('terminar', tiempo, proceso))
                else:
                    recurso = partes[2]
                    acciones.append(('solicitar', tiempo, proceso, recurso))

        return acciones
    except:
        return []


def simular_silencioso(acciones):
    """Simula sin imprimir (para análisis rápido)"""
    grafo = ResourceAllocationGraph()

    if acciones[0][0] == 'recursos':
        recursos = acciones[0][1]
        for recurso in recursos:
            grafo.agregar_recurso(recurso)
        acciones = acciones[1:]

    deadlock_detectado = False
    ciclo_detectado = []

    for accion in acciones:
        tipo = accion[0]

        if tipo == 'solicitar':
            _, tiempo, proceso, recurso = accion
            grafo.solicitar_recurso(proceso, recurso, tiempo)

        elif tipo == 'terminar':
            _, tiempo, proceso = accion
            grafo.liberar_proceso(proceso, tiempo)

        hay_ciclo, ciclo = grafo.detectar_ciclo()
        if hay_ciclo and not deadlock_detectado:
            deadlock_detectado = True
            ciclo_detectado = ciclo

    metricas = grafo.calcular_metricas()
    metricas['deadlock'] = deadlock_detectado
    metricas['ciclo'] = ciclo_detectado

    return grafo, metricas


def ejecutar_suite_pruebas():
    """Ejecuta todos los escenarios y genera reporte comparativo"""

    escenarios = [
        ('escenario_1_deadlock.txt', 'Deadlock Garantizado'),
        ('escenario_2_sin_deadlock.txt', 'Sin Deadlock'),
        ('escenario_3_cinco_procesos.txt', '5 Procesos - 2 Recursos'),
        ('escenario_4_multiple_deadlock.txt', 'Ciclo Completo'),
        ('escenario_5_alta_contencion.txt', 'Alta Contención'),
        ('escenario_6_un_recurso.txt', 'Un Solo Recurso'),
        ('escenario_7_deadlock_parcial.txt', 'Deadlock Parcial'),
    ]

    print("="*80)
    print(" "*25 + "SUITE DE PRUEBAS COMPLETA")
    print("="*80)
    print()

    resultados = []

    for archivo, descripcion in escenarios:
        if not os.path.exists(archivo):
            print(f"  Archivo {archivo} no encontrado. Saltando...")
            continue

        print(f" Ejecutando: {descripcion}")
        print(f"   Archivo: {archivo}")

        acciones = leer_archivo_configuracion(archivo)
        if not acciones:
            print(f"    Error al leer archivo\n")
            continue

        inicio = time.time()
        grafo, metricas = simular_silencioso(acciones)
        tiempo_ejecucion = (time.time() - inicio) * 1000  # en ms

        metricas['tiempo_ejecucion'] = tiempo_ejecucion
        metricas['descripcion'] = descripcion
        metricas['archivo'] = archivo

        resultados.append(metricas)

        # Resultado breve
        estado = "🚨 DEADLOCK" if metricas['deadlock'] else "✅ SIN DEADLOCK"
        print(f"   {estado}")
        print(f"   Completados: {metricas['procesos_completados']} | "
              f"Bloqueados: {metricas['procesos_bloqueados']} | "
              f"Tiempo: {tiempo_ejecucion:.2f}ms")
        print()

    # Generar reporte comparativo
    generar_reporte(resultados)


def generar_reporte(resultados):
    """Genera un reporte detallado de todos los resultados"""

    print("\n" + "="*80)
    print(" "*30 + "REPORTE COMPARATIVO")
    print("="*80)
    print()

    # Tabla de resultados
    print(f"{'Escenario':<30} {'Deadlock':<12} {'Completados':<13} {'Bloqueados':<12} {'T.Espera':<10}")
    print("-"*80)

    for resultado in resultados:
        desc = resultado['descripcion'][:28]
        deadlock = "SÍ" if resultado['deadlock'] else "NO"
        completados = resultado['procesos_completados']
        bloqueados = resultado['procesos_bloqueados']
        t_espera = resultado['tiempo_espera_promedio']

        print(f"{desc:<30} {deadlock:<12} {completados:<13} {bloqueados:<12} {t_espera:<10.2f}")

    print()
    print("="*80)
    print("ANÁLISIS ESTADÍSTICO")
    print("="*80)

    # Estadísticas generales
    total_escenarios = len(resultados)
    con_deadlock = sum(1 for r in resultados if r['deadlock'])
    sin_deadlock = total_escenarios - con_deadlock

    print(f"\nTotal de escenarios ejecutados: {total_escenarios}")
    print(f"Escenarios con deadlock: {con_deadlock} ({con_deadlock/total_escenarios*100:.1f}%)")
    print(f"Escenarios sin deadlock: {sin_deadlock} ({sin_deadlock/total_escenarios*100:.1f}%)")

    # Promedios
    if resultados:
        avg_completados = sum(r['procesos_completados'] for r in resultados) / len(resultados)
        avg_bloqueados = sum(r['procesos_bloqueados'] for r in resultados) / len(resultados)
        avg_espera = sum(r['tiempo_espera_promedio'] for r in resultados) / len(resultados)
        avg_turnaround = sum(r['turnaround_promedio'] for r in resultados) / len(resultados)

        print(f"\nPromedios generales:")
        print(f"  Procesos completados: {avg_completados:.2f}")
        print(f"  Procesos bloqueados: {avg_bloqueados:.2f}")
        print(f"  Tiempo de espera: {avg_espera:.2f}")
        print(f"  Turnaround time: {avg_turnaround:.2f}")

    # Casos de deadlock
    print("\n" + "-"*80)
    print("DETALLES DE DEADLOCKS DETECTADOS")
    print("-"*80)

    for resultado in resultados:
        if resultado['deadlock']:
            print(f"\n📍 {resultado['descripcion']}")
            if resultado['ciclo']:
                ciclo_str = ' → '.join(resultado['ciclo'] + [resultado['ciclo'][0]])
                print(f"   Ciclo: {ciclo_str}")
            print(f"   Procesos bloqueados: {resultado['procesos_bloqueados']}")

    print("\n" + "="*80)
    print(" Suite de pruebas completada")
    print("="*80)


if __name__ == "__main__":
    print("\n INICIANDO SUITE DE PRUEBAS AUTOMATIZADA\n")

    # Verificar que existan los archivos de escenarios
    print("Verificando archivos de escenarios...")

    archivos_necesarios = [
        'escenario_1_deadlock.txt',
        'escenario_2_sin_deadlock.txt',
        'escenario_3_cinco_procesos.txt',
        'escenario_4_multiple_deadlock.txt',
        'escenario_5_alta_contencion.txt',
        'escenario_6_un_recurso.txt',
        'escenario_7_deadlock_parcial.txt',
    ]

    archivos_faltantes = [f for f in archivos_necesarios if not os.path.exists(f)]

    if archivos_faltantes:
        print("\n️  Faltan los siguientes archivos:")
        for archivo in archivos_faltantes:
            print(f"   - {archivo}")
        print("\nEjecuta primero el generador de escenarios:")
        print("   python generar_escenarios.py")
        sys.exit(1)

    print("✓ Todos los archivos encontrados\n")

    # Ejecutar suite de pruebas
    ejecutar_suite_pruebas()

    print("\n TIP: Puedes modificar los escenarios manualmente")
    print("   y volver a ejecutar este script para ver los cambios.\n")