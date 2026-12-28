#pragma once
#include "parts/button.h"
#include "expressions.h"

#define LIGHT_PIN 13
#define BUZZER_PIN 8
#define BUTTON_PIN 2

class Robot {

  public:
    void begin() {
      _eyes.begin();
      _light.begin();
      _buzzer.begin();
      _button.begin();
      show(NEUTRAL);
      _buzzer.play(GREETING);
    }

    void show(const Expression& expression) {
      _eyes.show(expression.eyes);
      _light.show(expression.light);
      _buzzer.play(expression.sound);
    }

    void blink()     { _eyes.blink(); }
    void winkLeft()  { _eyes.winkLeft(); }
    void winkRight() { _eyes.winkRight(); }

    bool wasButtonPressed(unsigned long now) { return _button.wasPressed(now); }

    void step(unsigned long now) {
      _eyes.step(now);
      _light.step(now);
      _buzzer.step(now);
    }

    void draw() { _eyes.draw(); }

  private:
    Eyes _eyes;
    Light _light = Light(LIGHT_PIN);
    Buzzer _buzzer = Buzzer(BUZZER_PIN);
    Button _button = Button(BUTTON_PIN);
};
