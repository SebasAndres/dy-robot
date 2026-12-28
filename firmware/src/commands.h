#pragma once
#include "robot.h"

struct ExpressionCommand {
  char key;
  const Expression& expression;
};

struct GestureCommand {
  char key;
  void (Robot::*gesture)();
};

const ExpressionCommand EXPRESSION_COMMANDS[] = {
  {'w', NEUTRAL},
  {'h', HAPPY},
  {'n', ANNOYED},
  {'a', ANGRY},
  {'u', SURPRISED},
  {'t', TIRED},
  {'x', SUSPICIOUS},
  {'s', ASLEEP},
};

const GestureCommand GESTURE_COMMANDS[] = {
  {'b', &Robot::blink},
  {'l', &Robot::winkLeft},
  {'r', &Robot::winkRight},
};

void handleCommand(Robot& robot, char key) {
  for (const ExpressionCommand& command : EXPRESSION_COMMANDS) {
    if (command.key == key) robot.show(command.expression);
  }
  for (const GestureCommand& command : GESTURE_COMMANDS) {
    if (command.key == key) (robot.*command.gesture)();
  }
}
