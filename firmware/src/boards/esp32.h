#pragma once

// Screen: SDA on 21, SCL on 22
// Pins 6 to 11 belong to the flash memory, and 0, 2, 5, 12 and 15 affect the boot
const Board BOARD = {
  /* light_pin  */ 13,
  /* buzzer_pin */ 26,
  /* button_pin */ 27,
};
