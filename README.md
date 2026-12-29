# dy-robot :robot:

Un robot de escritorio con ojos animados, luz, sonido y un botón, que reacciona a lo que pasa en la PC.

> En desarrollo: el robot, el control por teclado y la lectura de notificaciones funcionan. El agente que elige el ánimo todavía es un esqueleto.

<img src='diagram.png'>

## Cómo funciona

```
notificaciones, sistema ──► brain/ (Python) ◄──USB──► firmware/ (Arduino) ──► ojos, luz, sonido
                               elige el ánimo          lo expresa
```

| Carpeta | Contenido |
|---|---|
| [`firmware/`](firmware) | Programa del Arduino, en C++ con PlatformIO |
| [`brain/`](brain) | Programa de la PC, en Python |

## Hardware

| Parte | Pin del Arduino UNO |
|---|---|
| Pantalla OLED SSD1306 128x64 (I2C) | SDA a A4, SCL a A5, VCC a 3.3V |
| LED rojo, con resistencia de 220 a 330 Ω | 13 |
| Buzzer pasivo, con resistencia de 220 a 330 Ω | 8 |
| Botón, conectado a GND | 2 |

## Uso

Requisitos: Linux, [PlatformIO](https://platformio.org) y [uv](https://docs.astral.sh/uv/).

1. Cargar el firmware:

   ```bash
   cd firmware
   pio run -t upload
   ```

2. Controlar el robot con el teclado:

   ```bash
   cd brain
   uv run robot-keyboard
   ```

## Comandos

La PC manda una letra por el puerto serie, a 9600 baudios.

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

El Arduino manda `button pressed` al apretar el botón.

## Agregar una expresión

1. Definirla en `firmware/src/expressions.h`.
2. Asignarle una letra en `firmware/src/commands.h`.
3. Agregarla a `Mood` en `brain/src/dy_robot/robot.py`.
