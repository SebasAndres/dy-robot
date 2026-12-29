#pragma once
#include <Arduino.h>

struct Board {
  uint8_t light_pin;
  uint8_t buzzer_pin;
  uint8_t button_pin;
};

#if defined(ARDUINO_ARCH_AVR)
  #include "uno.h"
#elif defined(CONFIG_IDF_TARGET_ESP32)
  #include "esp32.h"
#else
  #error "Unknown board: add its pins in src/boards/"
#endif
