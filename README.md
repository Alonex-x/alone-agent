# alone-agent

Orquestador mínimo y **educativo** en Python, pensado para automatizar tareas
personales sencillas (organizar carpetas, limpiar temporales, hacer
respaldos, etc.). Recibe un objetivo en lenguaje natural, lo divide en pasos
concretos según un plan predefinido, ejecuta cada paso y registra todo en
una base de datos SQLite local.

Este proyecto usa **únicamente la biblioteca estándar de Python** (no
requiere instalar dependencias externas para funcionar), lo que lo hace
fácil de leer, modificar y extender.

## Estructura del proyecto

```
alone-agent/
├── src/
│   ├── config.py         # Constantes y diccionario de planes (PLANS)
│   ├── memory.py         # Capa de persistencia SQLite (tasks, decisions, plans)
│   ├── orchestrator.py   # Lógica de planificación y ejecución de pasos
│   └── main.py           # Punto de entrada, bucle interactivo en terminal
├── tests/
│   ├── test_memory.py       # Pruebas de la capa de persistencia
│   └── test_orchestrator.py # Pruebas de la lógica del orquestador
└── README.md
```

## Cómo ejecutarlo

Requiere Python 3.10 o superior. Desde la raíz del proyecto:

```bash
python src/main.py
```

Verás un prompt `>` donde puedes escribir objetivos, por ejemplo:

```
> organizar descargas
[Ejecutando] mover imágenes a Imágenes
[Ejecutando] borrar archivos .torrent
[Ejecutando] eliminar duplicados

[Resumen] Objetivo: organizar descargas
  [OK] mover imágenes a Imágenes
  [OK] borrar archivos .torrent
  [OK] eliminar duplicados
Total: 3 completados, 0 fallidos
```

Escribe `salir` (o presiona `Ctrl+C`) para terminar el programa.

## Cómo añadir planes personalizados

Edita el diccionario `PLANS` en `src/config.py` y agrega una nueva entrada
con el objetivo (en minúsculas) como clave y una lista de pasos como valor:

```python
PLANS = {
    "organizar descargas": [...],
    "mi nuevo objetivo": [
        "paso uno",
        "paso dos",
    ],
}
```

También es posible guardar planes personalizados directamente en la base de
datos usando `Memory.save_plan(objetivo, pasos)`, sin tocar el código fuente;
el orquestador los busca automáticamente si el objetivo no está en `PLANS`.

## Sobre los "pasos" y su ejecución

Por ahora, cada paso se ejecuta mediante un **placeholder**
(`_execute_step` en `orchestrator.py`): simplemente imprime el nombre del
paso y espera 1 segundo, simulando trabajo real. Esto permite probar todo
el flujo del orquestador (planificación, ejecución, persistencia, resumen)
sin riesgo de modificar archivos reales del sistema.

En el futuro, estos placeholders se reemplazarán por llamadas reales a:
- Scripts Python externos (mediante importación o `subprocess`).
- Comandos de terminal (mediante el módulo `subprocess`).
- APIs u otras herramientas externas.

## Persistencia (SQLite)

La base de datos (`alone_agent.db` por defecto) contiene tres tablas,
creadas automáticamente al iniciar el programa si no existen:

- **tasks**: cada paso ejecutado, con su objetivo, estado (`COMPLETED` o
  `FAILED`) y fecha/hora en formato ISO 8601.
- **decisions**: qué plan fue elegido para cada objetivo, con fecha/hora.
  Sirve para mostrar un historial cuando el usuario repite un objetivo.
- **plans**: planes personalizados guardados en tiempo de ejecución
  (alternativa a editar `config.py` directamente).

## Logging

Todos los eventos relevantes (inicio del programa, planes elegidos,
errores en pasos, etc.) se registran usando el módulo `logging` con el
formato `[timestamp] NIVEL - mensaje`, nivel `INFO` por defecto. Los logs se
muestran en consola y también se guardan en `alone_agent.log`.

## Ejecutar las pruebas

Requiere `pytest` instalado (`pip install pytest`):

```bash
pytest tests/
```

Las pruebas de `memory.py` usan una base de datos SQLite **en memoria**
(`:memory:`), por lo que no generan archivos en disco y cada test parte de
un estado limpio.


## Upgrade to Pro

Need more power? The **Pro version** unlocks advanced capabilities: web dashboards, real-time monitoring, scheduled alerts, batch operations, and professional export formats.

[Browse Pro tools on Gumroad](https://alone997.gumroad.com/)

---

*Part of the [Nexus Ecosystem](https://github.com/Alonex-x/Alonex-x).*

