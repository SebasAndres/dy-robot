#include <Arduino.h>

#include "boards/board.h"
#include "commands.h"
#include "links/active_link.h"

Robot robot(BOARD);
ActiveLink active_link;
Link& pc = active_link;

void setup(){
  pc.begin();
  robot.begin();
}

void loop(){
  unsigned long now = millis();

  char key;
  if (pc.receive(key)) handleCommand(robot, key);
  if (robot.wasButtonPressed(now)) pc.send("button pressed");

  robot.step(now);
  robot.draw();
}
