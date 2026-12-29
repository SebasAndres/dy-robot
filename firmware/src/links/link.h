#pragma once

// How the robot talks to the PC. Every link carries the same commands and events
class Link {

  public:
    virtual void begin() = 0;

    // Leaves the next command in `key`. Returns false when there is none
    virtual bool receive(char& key) = 0;

    // `event` must be a string literal: links may send it later
    virtual void send(const char* event) = 0;
};
