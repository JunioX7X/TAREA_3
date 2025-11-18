import sys
from collections import defaultdict, deque
from typing import Dict, List, Set, Tuple
import time as time_module


class ResourceAllocationGraph:
    """
    Grafo de Asignación de Recursos para detectar deadlocks
    """

    def __init__(self):
        # Nodos del grafo
        self.processes: Set[str] = set()
        self.resources: Set[str] = set()

        # Aristas del grafo
        # solicita[proceso] = lista de recursos que solicita
        self.solicita: Dict[str, List[str]] = defaultdict(list)
        # asignado[recurso] = proceso al que está asignado (o None)
        self.asignado: Dict[str, str] = {}

        # Cola de espera por recurso
        self.cola_espera: Dict[str, List[str]] = defaultdict(list)

        # Métricas
        self.tiempo_llegada: Dict[str, int] = {}
        self.tiempo_inicio_espera: Dict[str, Dict[str, int]] = defaultdict(dict)
        self.tiempo_finalizacion: Dict[str, int] = {}
        self.recursos_por_proceso: Dict[str, List[str]] = defaultdict(list)

    def agregar_recurso(self, recurso: str):
        """Agrega un recurso al sistema"""
        self.resources.add(recurso)
        self.asignado[recurso] = None

    def agregar_proceso(self, proceso: str, tiempo: int):
        """Agrega un nuevo proceso al sistema"""
        if proceso not in self.processes:
            self.processes.add(proceso)
            self.tiempo_llegada[proceso] = tiempo
            print(f"  ✓ Proceso {proceso} llega al sistema")

    def solicitar_recurso(self, proceso: str, recurso: str, tiempo: int):
        """Un proceso solicita un recurso"""
        self.agregar_proceso(proceso, tiempo)

        if recurso not in self.resources:
            print(f"  ✗ ERROR: Recurso {recurso} no existe")
            return

        # Si el recurso está libre, asignarlo
        if self.asignado[recurso] is None:
            self.asignado[recurso] = proceso
            self.recursos_por_proceso[proceso].append(recurso)
            print(f"  ✓ Recurso {recurso} asignado a {proceso}")
        else:
            # El recurso está ocupado, agregar a cola de espera
            self.solicita[proceso].append(recurso)
            self.cola_espera[recurso].append(proceso)
            self.tiempo_inicio_espera[proceso][recurso] = tiempo
            print(f"   Proceso {proceso} espera por {recurso} (ocupado por {self.asignado[recurso]})")
            # Crear arista P → R (solicitud)

    def liberar_proceso(self, proceso: str, tiempo: int):
        """Un proceso termina y libera todos sus recursos"""
        if proceso not in self.processes:
            print(f"  ✗ ERROR: Proceso {proceso} no existe")
            return

        self.tiempo_finalizacion[proceso] = tiempo

        # Liberar todos los recursos asignados a este proceso
        recursos_liberados = []
        for recurso, proc_asignado in self.asignado.items():
            if proc_asignado == proceso:
                recursos_liberados.append(recurso)

        print(f"  ✓ Proceso {proceso} termina y libera recursos: {recursos_liberados}")

        for recurso in recursos_liberados:
            self.asignado[recurso] = None

            # Asignar recurso al siguiente proceso en cola
            if self.cola_espera[recurso]:
                siguiente_proceso = self.cola_espera[recurso].pop(0)
                self.asignado[recurso] = siguiente_proceso
                self.solicita[siguiente_proceso].remove(recurso)
                self.recursos_por_proceso[siguiente_proceso].append(recurso)
                print(f"    → Recurso {recurso} ahora asignado a {siguiente_proceso}")

        # Eliminar proceso del grafo
        self.processes.discard(proceso)
        if proceso in self.solicita:
            del self.solicita[proceso]

    def detectar_ciclo(self) -> Tuple[bool, List[str]]:
        """
        Detecta si existe un ciclo en el grafo (deadlock)
        Usa DFS para detectar ciclos
        """
        # Construir grafo de dependencias entre procesos
        grafo = defaultdict(list)

        # Para cada proceso que solicita un recurso
        for proceso, recursos_solicitados in self.solicita.items():
            for recurso in recursos_solicitados:
                # Si el recurso está asignado a otro proceso
                if self.asignado[recurso] and self.asignado[recurso] != proceso:
                    # Crear arista: proceso → proceso_que_tiene_recurso
                    grafo[proceso].append(self.asignado[recurso])

        # DFS para detectar ciclo
        visitado = set()
        en_pila = set()
        camino = []

        def dfs(nodo, ruta):
            if nodo in en_pila:
                # Encontramos un ciclo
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

        # Revisar todos los nodos
        for proceso in list(grafo.keys()):
            if proceso not in visitado:
                hay_ciclo, ciclo = dfs(proceso, [])
                if hay_ciclo:
                    return True, ciclo

        return False, []

    def imprimir_estado(self):
        """Imprime el estado actual del sistema"""
        print("\n  Estado actual del sistema:")
        print(f"  Procesos activos: {sorted(self.processes)}")
        print(f"  Recursos asignados:")
        for recurso in sorted(self.resources):
            if self.asignado[recurso]:
                print(f"    {recurso} → {self.asignado[recurso]}")
            else:
                print(f"    {recurso} → (libre)")

        if self.solicita:
            print(f"  Procesos esperando:")
            for proceso, recursos in self.solicita.items():
                print(f"    {proceso} espera: {recursos}")

    def calcular_metricas(self):
        """Calcula métricas de rendimiento"""
        # Procesos completados
        completados = len(self.tiempo_finalizacion)

        # Tiempo de espera promedio
        tiempos_espera = []
        for proceso, recursos_dict in self.tiempo_inicio_espera.items():
            if proceso in self.tiempo_finalizacion:
                for recurso, tiempo_inicio in recursos_dict.items():
                    tiempo_fin_espera = self.tiempo_finalizacion[proceso]
                    tiempo_espera = tiempo_fin_espera - tiempo_inicio
                    tiempos_espera.append(tiempo_espera)

        tiempo_espera_promedio = sum(tiempos_espera) / len(tiempos_espera) if tiempos_espera else 0

        # Turnaround time promedio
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


def leer_archivo_configuracion(nombre_archivo: str) -> List[Tuple]:
    """Lee el archivo de configuración y retorna las acciones"""
    acciones = []

    try:
        with open(nombre_archivo, 'r') as f:
            lineas = f.readlines()

            # Primera línea: recursos
            recursos = [r.strip() for r in lineas[0].strip().split(',')]
            acciones.append(('recursos', recursos))

            # Resto de líneas: acciones
            for linea in lineas[1:]:
                linea = linea.strip()
                if not linea:
                    continue

                partes = [p.strip() for p in linea.split(',')]
                tiempo = int(partes[0])
                proceso = partes[1]

                if len(partes) == 2:
                    # Proceso termina
                    acciones.append(('terminar', tiempo, proceso))
                else:
                    # Proceso solicita recurso
                    recurso = partes[2]
                    acciones.append(('solicitar', tiempo, proceso, recurso))

        return acciones

    except FileNotFoundError:
        print(f"ERROR: Archivo '{nombre_archivo}' no encontrado")
        return []
    except Exception as e:
        print(f"ERROR al leer archivo: {e}")
        return []


def simular_sistema(acciones: List[Tuple]):
    """Simula el sistema de asignación de recursos"""
    print("=" * 70)
    print("SIMULACIÓN DE SISTEMA DE ASIGNACIÓN DE RECURSOS (SIN CONTROL)")
    print("=" * 70)

    grafo = ResourceAllocationGraph()

    # Procesar primera acción (recursos)
    if acciones[0][0] == 'recursos':
        recursos = acciones[0][1]
        print(f"\n Recursos del sistema: {recursos}")
        for recurso in recursos:
            grafo.agregar_recurso(recurso)
        acciones = acciones[1:]

    # Simular acciones paso a paso
    for accion in acciones:
        tipo = accion[0]

        if tipo == 'solicitar':
            _, tiempo, proceso, recurso = accion
            print(f"\n Tiempo {tiempo}: Proceso {proceso} solicita {recurso}")
            grafo.solicitar_recurso(proceso, recurso, tiempo)

        elif tipo == 'terminar':
            _, tiempo, proceso = accion
            print(f"\n Tiempo {tiempo}: Proceso {proceso} termina")
            grafo.liberar_proceso(proceso, tiempo)

        # Detectar deadlock después de cada acción
        hay_ciclo, ciclo = grafo.detectar_ciclo()
        if hay_ciclo:
            print(f"\n   ¡DEADLOCK DETECTADO! ")
            print(f"  Ciclo encontrado: {' → '.join(ciclo + [ciclo[0]])}")

        # Mostrar estado
        grafo.imprimir_estado()

    # Métricas finales
    print("\n" + "=" * 70)
    print("MÉTRICAS FINALES")
    print("=" * 70)
    metricas = grafo.calcular_metricas()
    print(f"Procesos completados: {metricas['procesos_completados']}")
    print(f"Procesos bloqueados: {metricas['procesos_bloqueados']}")
    print(f"Tiempo de espera promedio: {metricas['tiempo_espera_promedio']:.2f}")
    print(f"Turnaround time promedio: {metricas['turnaround_promedio']:.2f}")

    return grafo, metricas


def generar_escenario_aleatorio(nombre_archivo: str):
    """Genera un escenario con P1-P5 compitiendo por R1 y R2"""
    import random

    print("\n" + "=" * 70)
    print("GENERANDO ESCENARIO ALEATORIO")
    print("=" * 70)

    contenido = "r1,r2\n"

    # Hacer que los 5 procesos lleguen y soliciten recursos
    tiempo = 0
    procesos = ['p1', 'p2', 'p3', 'p4', 'p5']
    recursos = ['r1', 'r2']

    # Primera ronda: cada proceso solicita un recurso
    for proceso in procesos:
        recurso = random.choice(recursos)
        contenido += f"{tiempo},{proceso},{recurso}\n"
        tiempo += 1

    # Segunda ronda: cada proceso solicita el otro recurso
    for proceso in procesos:
        # Determinar qué recurso falta
        contenido += f"{tiempo},{proceso},{random.choice(recursos)}\n"
        tiempo += 2

    # Algunos procesos terminan
    random.shuffle(procesos)
    for i, proceso in enumerate(procesos[:3]):
        tiempo += 3
        contenido += f"{tiempo},{proceso}\n"

    with open(nombre_archivo, 'w') as f:
        f.write(contenido)

    print(f"✓ Escenario generado en '{nombre_archivo}'")
    print(f"\nContenido del archivo:")
    print(contenido)

    return nombre_archivo


# PROGRAMA PRINCIPAL
if __name__ == "__main__":
    print("TAREA PROGRAMADA 3 - SISTEMAS OPERATIVOS")
    print("Detección de Deadlocks sin Control\n")

    # Opción 1: Usar archivo de ejemplo del enunciado
    print("Creando archivo de ejemplo del enunciado...")
    with open('ejemplo_enunciado.txt', 'w') as f:
        f.write("""r1,r2,r3
0,p1,r1
1,p2,r2
2,p3,r3
3,p1,r2
4,p2,r3
5,p3,r1
10,p1""")

    acciones = leer_archivo_configuracion('ejemplo_enunciado.txt')
    if acciones:
        grafo1, metricas1 = simular_sistema(acciones)

    # Opción 2: Generar escenario aleatorio
    print("\n\n")
    archivo_aleatorio = generar_escenario_aleatorio('escenario_aleatorio.txt')
    acciones2 = leer_archivo_configuracion(archivo_aleatorio)
    if acciones2:
        grafo2, metricas2 = simular_sistema(acciones2)

    print("\n\n Simulación completada")
    print("\nArchivos generados:")
    print("  - ejemplo_enunciado.txt")
    print("  - escenario_aleatorio.txt")