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
| `robot.py` | Ánimos del robot, y envío y recepción de mensajes |
| `links/` | Conexión con el robot: puerto serie o ROS 2 |
| `keyboard.py` | Control manual |
| `controller.py` | Ciclo del agente: observar, reaccionar, elegir, aprender |
| `reactions.py` | Qué expresión breve provoca cada hook de Claude Code o evento del robot, y cuánto dura |
| `agent.py` | Decide qué es relevante y qué ánimo mostrar |
| `environment/` | Lo que el agente observa: notificaciones, eventos del robot, hora, sistema, clima, calendario |
| `claude_hook.py` | Convierte los hooks de Claude Code en notificaciones |
| `hooks_setup.py` | Agrega y saca los hooks en la configuración de Claude Code |

Las notificaciones se leen con `busctl` y solo se guardan en memoria.

## Logs

`robot-agent` muestra los ánimos y las reacciones. Con `ROBOT_LOG_LEVEL=DEBUG` también muestra las esperas, de qué apps llegan notificaciones (nunca su contenido) y las recompensas:

```bash
ROBOT_LOG_LEVEL=DEBUG uv run robot-agent
```

## Conexión con el robot

| Variable | Valores |
|---|---|
| `ROBOT_LINK` | `serial` (por defecto) o `ros` |
| `ROBOT_PORT` | Puerto serie, por ejemplo `/dev/ttyUSB0`. Si falta, se busca la placa |

Tiene que coincidir con el entorno cargado en la placa: `uno` y `esp32` usan `serial`, y `esp32_ros` usa `ros`.

### ROS 2

Requisitos: ROS 2 Jazzy, que usa Python 3.12, y Docker para el agente de micro-ROS. Para compilar `esp32_ros` también hacen falta `git`, `cmake` y PlatformIO instalado con su instalador oficial o su extensión de VS Code. La primera compilación tarda varios minutos.

1. Crear el entorno de Python con acceso a los paquetes de ROS 2 (una sola vez):

   ```bash
   uv venv --clear --python /usr/bin/python3.12 --system-site-packages
   ```

2. Correr el agente, que conecta la placa con ROS 2. Mientras corre, ocupa el puerto serie:

   ```bash
   docker run -it --rm -v /dev:/dev -v /dev/shm:/dev/shm --privileged --net=host \
     microros/micro-ros-agent:jazzy serial --dev /dev/ttyUSB0 -b 115200
   ```

3. En otra terminal, correr el robot:

   ```bash
   source /opt/ros/jazzy/setup.bash
   ROBOT_LINK=ros uv run robot-keyboard
   ```

También se puede probar sin `brain/`:

```bash
ros2 topic pub --once /robot/command std_msgs/msg/String "{data: h}"
ros2 topic echo /robot/event
```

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

`uv run robot-hooks add` agrega a `~/.claude/settings.json` un hook por cada evento de `CLAUDE_REACTIONS`, en `reactions.py`, y `uv run robot-hooks remove` los saca. Los demás hooks no se tocan, y la versión anterior queda en `settings.json.robot-backup`.

Hay que volver a correr `add` si se agrega un evento a `CLAUDE_REACTIONS` o se mueve el repositorio.
