#pragma once
#include <Arduino.h>

#define DEBOUNCE_MS 30

class Button {

  public:
    Button(uint8_t pin) : _pin(pin) {}

    void begin() { pinMode(_pin, INPUT_PULLUP); }

    bool wasPressed(unsigned long now) {
      bool is_pressed = digitalRead(_pin) == LOW;
      if (is_pressed == _is_pressed || isBouncing(now)) return false;

      _is_pressed = is_pressed;
      _last_change = now;
      return is_pressed;
    }

  private:
    uint8_t _pin;
    bool _is_pressed = false;
    unsigned long _last_change = 0;

    bool isBouncing(unsigned long now) {
      return now - _last_change < DEBOUNCE_MS;
    }
};
