#pragma once
#include <Arduino.h>
#include "link.h"

#define SERIAL_BAUD_RATE 9600

class SerialLink : public Link {

  public:
    void begin() override { Serial.begin(SERIAL_BAUD_RATE); }

    bool receive(char& key) override {
      if (!Serial.available()) return false;
      key = Serial.read();
      return true;
    }

    void send(const char* event) override { Serial.println(event); }
};
