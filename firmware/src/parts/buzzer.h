#pragma once
#include <Arduino.h>

struct Note {
  unsigned int frequency;
  unsigned int duration_ms;
};

struct Melody {
  const Note* notes;
  uint8_t length;
};

template <size_t N>
constexpr Melody melodyOf(const Note (&notes)[N]) {
  return {notes, (uint8_t)N};
}

class Buzzer {

  public:
    Buzzer(uint8_t pin) : _pin(pin) {}

    void begin() { pinMode(_pin, OUTPUT); }

    void play(const Melody& melody) {
      noTone(_pin);
      _melody = melody;
      _next_note = 0;
      _note_duration = 0;
    }

    void step(unsigned long now) {
      if (isFinished() || isPlayingNote(now)) return;

      const Note& note = _melody.notes[_next_note++];
      tone(_pin, note.frequency, note.duration_ms);
      _note_started = now;
      _note_duration = note.duration_ms;
    }

  private:
    uint8_t _pin;
    Melody _melody = {nullptr, 0};
    uint8_t _next_note = 0;
    unsigned long _note_started = 0;
    unsigned int _note_duration = 0;

    bool isFinished() { return _next_note >= _melody.length; }

    bool isPlayingNote(unsigned long now) {
      return now - _note_started < _note_duration;
    }
};
