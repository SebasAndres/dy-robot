# dy-robot: brain

| Comando | Qué hace |
|---|---|
| `uv run robot-keyboard` | Manda al robot las letras que escribís |
| `uv run robot-agent` | Corre el agente que elige el ánimo (en desarrollo) |
| `uv run pytest` | Corre los tests |

| Módulo | Responsabilidad |
|---|---|
| `robot.py` | Conexión con el Arduino |
| `keyboard.py` | Control manual |
| `controller.py` | Ciclo del agente: observar, elegir, aprender |
| `agent.py` | Decide qué es relevante y qué ánimo mostrar |
| `environment/` | Lo que el agente observa: notificaciones, hora, sistema |

Las notificaciones se leen con `busctl` y solo se guardan en memoria.
