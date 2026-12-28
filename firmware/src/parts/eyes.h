#pragma once
#include "eye.h"

#define LEFT_EYE_X_POS 24
#define RIGHT_EYE_X_POS 76

#define OPEN_TIME_MS 5000
#define BLINK_TIME_MS 70
#define WINK_TIME_MS 200

struct EyesLook {
  EyeLook left;
  EyeLook right;
  bool can_blink;
};

class Eyes {

  public:
    void begin() { screen.begin(); }

    void show(const EyesLook& look) {
      _look = look;
      _is_closing = false;
      _left.show(look.left);
      _right.show(look.right);
    }

    void blink() {
      if (!startClosing(BLINK_TIME_MS)) return;
      _left.close();
      _right.close();
    }

    void winkLeft()  { if (startClosing(WINK_TIME_MS)) _left.close(); }
    void winkRight() { if (startClosing(WINK_TIME_MS)) _right.close(); }

    void step(unsigned long now) {
      if (isMoving()) {
        _left.step();
        _right.step();
        _last_move = now;
        return;
      }

      if (shouldReopen(now)) show(_look);
      else if (shouldBlink(now)) blink();
    }

    void draw() {
      screen.firstPage();
      do {
        _left.draw();
        _right.draw();
      } while (screen.nextPage());
    }

  private:
    Eye _left = Eye(Side::Left, LEFT_EYE_X_POS);
    Eye _right = Eye(Side::Right, RIGHT_EYE_X_POS);
    EyesLook _look = {};
    unsigned long _last_move = 0;
    unsigned int _closed_time = BLINK_TIME_MS;
    bool _is_closing = false;

    bool isMoving() { return _left.isMoving() || _right.isMoving(); }

    bool hasRestedFor(unsigned long duration, unsigned long now) {
      return now - _last_move >= duration;
    }

    bool shouldReopen(unsigned long now) {
      return _is_closing && hasRestedFor(_closed_time, now);
    }

    bool shouldBlink(unsigned long now) {
      return !_is_closing && _look.can_blink && hasRestedFor(OPEN_TIME_MS, now);
    }

    bool startClosing(unsigned int duration) {
      if (!_look.can_blink) return false;

      show(_look);
      _is_closing = true;
      _closed_time = duration;
      return true;
    }
};
