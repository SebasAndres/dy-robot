# dy-robot :robot:

Un robot de escritorio con ojos animados, luz, sonido y un botón, que reacciona a lo que pasa en la PC.

> En desarrollo: el robot, el control por teclado y la lectura de notificaciones funcionan. El agente que elige el ánimo todavía es un esqueleto.

<img src='diagram.png'>

## Cómo funciona

```
notificaciones, sistema ──► brain/ (Python) ◄──USB──► firmware/ (placa) ──► ojos, luz, sonido
                               elige el ánimo          lo expresa
```

| Carpeta | Contenido |
|---|---|
| [`firmware/`](firmware) | Programa del Arduino UNO o la ESP32, en C++ con PlatformIO |
| [`brain/`](brain) | Programa de la PC, en Python |

## Arquitectura

Los cilindros son colas, los hexágonos son canales de comunicación y cada recuadro interno es un hilo o una tarea.

### Puerto serie (`uno` y `esp32`)

```mermaid
flowchart TB
    subgraph pc["PC · proceso robot-agent (Python)"]
        subgraph t_notif["Thread daemon: notificaciones"]
            listen["listen()<br/>parsea cada línea"]
        end
        inbox[("NotificationInbox<br/>deque, máx. 20<br/>Lock + Event")]
        subgraph t_main["Thread principal"]
            controller["Controller.step()<br/>espera novedades, hasta 10 s"]
            logic["Agent (esqueleto)<br/>y reactions"]
            sensors["Sensores: hora, sistema,<br/>clima, calendario"]
        end
        subgraph t_robot["Thread daemon: Robot._listen"]
            events["Environment<br/>evento → notificación"]
        end
        port["SerialLink<br/>pyserial"]
    end

    usb{{"USB serie · 9600 baudios"}}

    subgraph board["Placa · Arduino UNO o ESP32 (C++)"]
        subgraph loop["loop(), único hilo del programa"]
            link["SerialLink"]
            command["handleCommand()"]
            robot["Robot<br/>step() y draw()"]
        end
    end
    parts["Ojos OLED, LED, buzzer"]
    button["Botón"]

    dbus(["D-Bus de sesión<br/>escritorio y hooks de Claude Code"]) --> busctl["Subproceso<br/>busctl monitor"]
    busctl -->|stdout| listen
    listen -->|add| inbox
    inbox -->|"wait_for_news / snapshot"| controller
    sensors --> controller
    controller <--> logic
    controller -->|"letra del ánimo"| port
    port -->|"readline()"| events
    events -->|add| inbox
    port <-->|"letras / button pressed"| usb
    usb <--> link
    link -->|"receive()"| command --> robot
    robot --> parts
    button --> robot
    robot -->|"button pressed"| link
```

### ROS 2 (`esp32_ros`)

```mermaid
flowchart TB
    subgraph pc["PC · proceso robot-agent (Python)"]
        subgraph t_notif["Thread daemon: notificaciones"]
            listen["listen()<br/>parsea cada línea"]
        end
        inbox[("NotificationInbox<br/>deque, máx. 20<br/>Lock + Event")]
        subgraph t_main["Thread principal"]
            controller["Controller.step()<br/>espera novedades, hasta 10 s"]
            logic["Agent (esqueleto)<br/>y reactions"]
            sensors["Sensores: hora, sistema,<br/>clima, calendario"]
        end
        subgraph t_robot["Thread daemon: Robot._listen"]
            events["Environment<br/>evento → notificación"]
        end
        publisher["Publisher<br/>nodo robot_brain"]
        subgraph t_spin["Thread daemon: rclpy.spin"]
            subscriber["Subscription<br/>nodo robot_brain"]
        end
        pc_events[("_events<br/>SimpleQueue")]
    end

    command_topic{{"Tópico robot/command<br/>std_msgs/String"}}
    event_topic{{"Tópico robot/event<br/>std_msgs/String"}}
    uros["micro-ROS agent (Docker)"]

    subgraph board["Placa · ESP32 (C++)"]
        subgraph core0["Core 0 · tarea ros"]
            node["Nodo robot<br/>executor y ping cada 2 s"]
        end
        commands_queue[("_commands<br/>cola FreeRTOS, 16")]
        events_queue[("_events<br/>cola FreeRTOS, 16")]
        subgraph core1["Core 1 · loop()"]
            command["handleCommand()"]
            robot["Robot<br/>step() y draw()"]
        end
    end
    parts["Ojos OLED, LED, buzzer"]
    button["Botón"]

    dbus(["D-Bus de sesión<br/>escritorio y hooks de Claude Code"]) --> busctl["Subproceso<br/>busctl monitor"]
    busctl -->|stdout| listen
    listen -->|add| inbox
    inbox -->|"wait_for_news / snapshot"| controller
    sensors --> controller
    controller <--> logic
    controller -->|"letra del ánimo"| publisher
    events -->|add| inbox
    publisher --> command_topic --> uros
    uros --> event_topic --> subscriber
    subscriber -->|put| pc_events
    pc_events -->|get| events
    uros <-->|"USB serie · 115200 baudios"| node
    node -->|"una letra por elemento"| commands_queue
    commands_queue -->|"receive()"| command --> robot
    robot --> parts
    button --> robot
    robot -->|"button pressed"| events_queue
    events_queue -->|publishEvents| node
```

En la ESP32, las colas separan la tarea de ROS 2 de `loop()`, para que el robot se siga moviendo aunque no haya conexión.

## Hardware

| Parte | Pin del Arduino UNO | Pin de la ESP32 |
|---|---|---|
| Pantalla OLED SSD1306 128x64 (I2C), VCC a 3.3V | SDA a A4, SCL a A5 | SDA a 21, SCL a 22 |
| LED rojo, con resistencia de 220 a 330 Ω | 13 | 13 |
| Buzzer pasivo, con resistencia de 220 a 330 Ω | 8 | 26 |
| Botón, conectado a GND | 2 | 27 |

Los pines están en [`firmware/src/boards/`](firmware/src/boards). Los de la ESP32 toleran hasta 3.3V y son para una ESP32 clásica (WROOM-32), no para una S2, S3 o C3.

## Uso

Requisitos: Linux, [PlatformIO](https://platformio.org) y [uv](https://docs.astral.sh/uv/).

1. Elegir la placa y la conexión, y cargar el firmware:

   ```bash
   cd firmware
   pio run -e uno -t upload
   ```

   | Entorno | Placa | Conexión |
   |---|---|---|
   | `uno` | Arduino UNO | Puerto serie |
   | `esp32` | ESP32 | Puerto serie |
   | `esp32_ros` | ESP32 | ROS 2 |

   El Arduino UNO no tiene memoria suficiente para ROS 2.

2. Controlar el robot con el teclado:

   ```bash
   cd brain
   uv run robot-keyboard
   ```

   Para usar ROS 2, ver [ROS 2](brain/README.md#ros-2).

## Comandos

La PC manda una letra, por el puerto serie a 9600 baudios o por el tópico `robot/command`.

| Letra | Expresión | Letra | Gesto |
|---|---|---|---|
| `w` | Neutral | `b` | Parpadear |
| `h` | Contento | `l` | Guiño izquierdo |
| `n` | Molesto | `r` | Guiño derecho |
| `a` | Enojado | | |
| `u` | Sorprendido | | |
| `t` | Cansado | | |
| `x` | Desconfiado | | |
| `s` | Dormido | | |

El robot manda `button pressed` al apretar el botón, por el puerto serie o por el tópico `robot/event`.

## Agregar una expresión

1. Definirla en `firmware/src/expressions.h`.
2. Asignarle una letra en `firmware/src/commands.h`.
3. Agregarla a `Mood` en `brain/src/dy_robot/robot.py`.

## Agregar una placa o una conexión

- **Placa:** definir sus pines en `firmware/src/boards/` y agregar un entorno en `firmware/platformio.ini`.
- **Conexión:** implementar `Link` en `firmware/src/links/` y en `brain/src/dy_robot/links/`, y elegirla en `active_link.h` y en `create_link`.
