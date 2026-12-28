#pragma once
#include <U8g2lib.h>

U8G2_SSD1306_128X64_NONAME_1_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE);

#define SCREEN_CENTER_Y 32

#define EYE_WIDTH 28
#define OPEN_HEIGHT 42
#define CLOSED_HEIGHT 4
#define EYE_STEP 14
#define ARCH_RADIUS 18

enum class Side : uint8_t { Left, Right };
enum class Shape : uint8_t { Full, Arch, Slanted };

struct EyeLook {
  uint8_t height;
  Shape shape;
};

class Eye {

  public:
    Eye(Side side, uint8_t x) : _side(side), _x(x) {}

    void show(const EyeLook& look) {
      _shape = look.shape;
      _target_height = look.height;
    }

    void close()    { _target_height = CLOSED_HEIGHT; }
    bool isMoving() { return _height != _target_height; }

    void step() {
      int distance = _target_height - _height;
      _height += constrain(distance, -EYE_STEP, EYE_STEP);
    }

    void draw() {
      screen.drawBox(_x, top(), EYE_WIDTH, _height);

      screen.setDrawColor(0);
      carveShape();
      screen.setDrawColor(1);
    }

  private:
    Side _side;
    uint8_t _x;
    uint8_t _height = OPEN_HEIGHT;
    uint8_t _target_height = OPEN_HEIGHT;
    Shape _shape = Shape::Full;

    int top()         { return SCREEN_CENTER_Y - _height / 2; }
    int right()       { return _x + EYE_WIDTH; }
    int innerCorner() { return _side == Side::Left ? right() : _x; }

    void carveShape() {
      switch (_shape) {
        case Shape::Full:    break;
        case Shape::Arch:    carveArch();  break;
        case Shape::Slanted: carveSlant(); break;
      }
    }

    void carveArch() {
      int center_x = _x + EYE_WIDTH / 2;
      int center_y = top() + _height / 3 + ARCH_RADIUS;
      screen.drawDisc(center_x, center_y, ARCH_RADIUS);
    }

    void carveSlant() {
      int lowest_y = top() + _height / 2;
      screen.drawTriangle(_x, top(), right(), top(), innerCorner(), lowest_y);
    }
};
