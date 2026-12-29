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
