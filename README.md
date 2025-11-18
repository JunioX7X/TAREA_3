# Tarea Programada 3 - Sistemas Operativos
## Sistema de Detección de Deadlocks (SIN CONTROL)

### 📋 Descripción
Este programa simula un sistema de asignación de recursos sin mecanismos de control, permitiendo la detección de deadlocks mediante análisis de ciclos en el grafo de asignación.

---

## 🏗️ Estructura del Programa

### 1. **Clase ResourceAllocationGraph**
Representa el grafo de asignación de recursos y procesos.

**Componentes principales:**
- `processes`: Conjunto de procesos activos
- `resources`: Conjunto de recursos disponibles
- `solicita`: Diccionario de solicitudes pendientes (P → R)
- `asignado`: Diccionario de asignaciones actuales (R → P)
- `cola_espera`: Cola de procesos esperando por cada recurso

**Métodos principales:**
- `agregar_recurso()`: Inicializa un nuevo recurso
- `agregar_proceso()`: Registra la llegada de un proceso
- `solicitar_recurso()`: Maneja la solicitud de un recurso
- `liberar_proceso()`: Libera todos los recursos de un proceso
- `detectar_ciclo()`: Usa DFS para detectar ciclos (deadlocks)
- `calcular_metricas()`: Calcula estadísticas de rendimiento

### 2. **Funciones de Simulación**
- `leer_archivo_configuracion()`: Parsea el archivo de entrada
- `simular_sistema()`: Ejecuta la simulación paso a paso
- `generar_escenario_aleatorio()`: Crea casos de prueba

---

## 📝 Formato del Archivo de Configuración

```
r1,r2,r3
0,p1,r1
1,p2,r2
2,p3,r3
3,p1,r2
4,p2,r3
5,p3,r1
10,p1
```

**Estructura:**
- **Línea 1**: Lista de recursos separados por coma
- **Líneas siguientes**: 
  - `tiempo,proceso,recurso` → Proceso solicita recurso
  - `tiempo,proceso` → Proceso termina

---

## 🚀 Cómo Ejecutar

### Opción 1: Ejecutar con archivos de ejemplo
```bash
python deadlock_detector.py
```
Esto ejecutará automáticamente:
1. El ejemplo del enunciado (crea deadlock)
2. Un escenario aleatorio con 5 procesos

### Opción 2: Usar tu propio archivo
```python
acciones = leer_archivo_configuracion('mi_archivo.txt')
if acciones:
    grafo, metricas = simular_sistema(acciones)
```

---

## 🔍 Algoritmo de Detección de Ciclos

El programa usa **Depth-First Search (DFS)** para detectar ciclos:

1. **Construcción del grafo de dependencias:**
   - Si proceso P solicita recurso R
   - Y recurso R está asignado a proceso Q
   - Entonces: P depende de Q (P → Q)

2. **Detección de ciclo:**
   - Recorre el grafo con DFS
   - Marca nodos en la pila actual
   - Si encuentra un nodo ya en la pila → **CICLO (DEADLOCK)**

### Ejemplo del Enunciado:
```
P1 tiene R1, solicita R2
P2 tiene R2, solicita R3
P3 tiene R3, solicita R1

Grafo de dependencias:
P1 → P2 → P3 → P1  (CICLO!)
```

---

## 📊 Métricas Calculadas

1. **Procesos Completados**: Número de procesos que terminaron
2. **Procesos Bloqueados**: Procesos activos al final (pueden estar en deadlock)
3. **Tiempo de Espera Promedio**: Tiempo que los procesos esperan por recursos
4. **Turnaround Time Promedio**: Tiempo total desde llegada hasta finalización

---

## 🎯 Casos de Prueba Implementados

### Caso 1: Ejemplo del Enunciado
- 3 procesos (P1, P2, P3)
- 3 recursos (R1, R2, R3)
- **Resultado esperado**: Deadlock en tiempo 5

### Caso 2: Escenario Aleatorio
- 5 procesos (P1-P5)
- 2 recursos (R1, R2)
- Competencia aleatoria
- **Resultado**: Variable (alta probabilidad de deadlock)

---

## 📈 Salida del Programa

El programa muestra:

```
⏰ Tiempo X: Acción
  ✓ Información de éxito
  ⌛ Proceso en espera
  🚨 ¡DEADLOCK DETECTADO!
  
Estado actual del sistema:
  Procesos activos: [...]
  Recursos asignados: [...]
  Procesos esperando: [...]

MÉTRICAS FINALES
  Procesos completados: X
  Procesos bloqueados: X
  Tiempo de espera promedio: X.XX
  Turnaround time promedio: X.XX
```

---

## 🔧 Personalización

### Crear tu propio escenario:
```python
# Crear archivo .txt con formato especificado
with open('mi_escenario.txt', 'w') as f:
    f.write("r1,r2\n")
    f.write("0,p1,r1\n")
    f.write("1,p2,r2\n")
    # ... más líneas

# Ejecutar simulación
acciones = leer_archivo_configuracion('mi_escenario.txt')
grafo, metricas = simular_sistema(acciones)
```

### Generar escenario aleatorio personalizado:
```python
generar_escenario_aleatorio('mi_test.txt')
```

---

## ✅ Requerimientos Cumplidos

- ✓ Creación dinámica de procesos y recursos
- ✓ Simulación paso a paso de solicitudes y liberaciones
- ✓ Detección de ciclos (deadlocks) usando DFS
- ✓ Medición de tiempos de espera y throughput
- ✓ Lectura de archivo de configuración (no CSV)
- ✓ Escenario con 5 procesos compitiendo por 2 recursos
- ✓ Visualización clara del estado del sistema
- ✓ Ordenamiento de nodos antes de detectar ciclos

---

## 📚 Conceptos Implementados

1. **Grafo de Asignación de Recursos**
   - Nodos: Procesos y Recursos
   - Aristas: Solicitudes (P→R) y Asignaciones (R→P)

2. **Detección de Deadlock**
   - Condición: Ciclo en el grafo de dependencias
   - Algoritmo: DFS con detección de back-edges

3. **Políticas Sin Control**
   - Asignación inmediata si recurso disponible
   - Cola de espera si recurso ocupado
   - No hay prevención ni evasión de deadlocks

---

## 🎓 Autor
Tarea para Universidad Lead - Bachillerato en Ciencia de Datos
Sistemas Operativos - Tarea Programada 3

**Fecha de Entrega**: 26 de noviembre del 2025
