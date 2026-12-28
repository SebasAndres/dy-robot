#include <Arduino.h>

#include "commands.h"

Robot robot;

void setup(){
  Serial.begin(9600);
  robot.begin();
}

void loop(){
  unsigned long now = millis();

  if (Serial.available()) handleCommand(robot, Serial.read());
  if (robot.wasButtonPressed(now)) Serial.println("button pressed");

  robot.step(now);
  robot.draw();
}
