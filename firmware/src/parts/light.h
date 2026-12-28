#pragma once
#include <Arduino.h>

struct LightLook {
  unsigned int on_ms;
  unsigned int off_ms;
};

class Light {

  public:
    Light(uint8_t pin) : _pin(pin) {}

    void begin() { pinMode(_pin, OUTPUT); }

    void show(const LightLook& look) { _look = look; }

    void step(unsigned long now) { digitalWrite(_pin, isOnAt(now)); }

  private:
    uint8_t _pin;
    LightLook _look = {0, 1000};

    bool isOnAt(unsigned long now) {
      unsigned long period = (unsigned long)_look.on_ms + _look.off_ms;
      return now % period < _look.on_ms;
    }
};
