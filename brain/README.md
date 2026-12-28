# dy-robot: brain

| Comando | Qué hace |
|---|---|
| `uv run robot-keyboard` | Manda al robot las letras que escribís |
| `uv run robot-agent` | Corre el agente que elige el ánimo (en desarrollo) |
| `uv run robot-hooks add` | Agrega los hooks del robot a Claude Code |
| `uv run robot-hooks remove` | Saca los hooks del robot |
| `uv run pytest` | Corre los tests |

| Módulo | Responsabilidad |
|---|---|
| `robot.py` | Conexión con el Arduino |
| `keyboard.py` | Control manual |
| `controller.py` | Ciclo del agente: observar, reaccionar, elegir, aprender |
| `reactions.py` | Qué expresión breve provoca cada hook de Claude Code, y cuánto dura |
| `agent.py` | Decide qué es relevante y qué ánimo mostrar |
| `environment/` | Lo que el agente observa: notificaciones, hora, sistema, clima, calendario |
| `claude_hook.py` | Convierte los hooks de Claude Code en notificaciones |
| `hooks_setup.py` | Agrega y saca los hooks en la configuración de Claude Code |

Las notificaciones se leen con `busctl` y solo se guardan en memoria.

## Clima y calendario

Son opcionales. Se configuran en `brain/.env` (ignorado por git) y se cargan con `uv run --env-file .env robot-agent`:

```bash
ROBOT_LATITUDE=...
ROBOT_LONGITUDE=...
ROBOT_CALENDAR_URL=...  # dirección secreta en formato iCal, de la configuración de Google Calendar
```

El clima viene de [Open-Meteo](https://open-meteo.com), que recibe esas coordenadas.

## Hooks de Claude Code

Llegan al agente como notificaciones de la app `Claude Code`, sin mostrar nada en pantalla.

`uv run robot-hooks add` agrega a `~/.claude/settings.json` un hook por cada evento de `reactions.py`, y `uv run robot-hooks remove` los saca. Los demás hooks no se tocan, y la versión anterior queda en `settings.json.robot-backup`.

Hay que volver a correr `add` si se agrega un evento a `reactions.py` o se mueve el repositorio.
