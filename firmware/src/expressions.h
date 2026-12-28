#pragma once
#include "parts/buzzer.h"
#include "parts/eyes.h"
#include "parts/light.h"

struct Expression {
  EyesLook eyes;
  LightLook light;
  Melody sound;
};

const EyeLook OPEN     = {OPEN_HEIGHT,   Shape::Full};
const EyeLook WIDE     = {58,            Shape::Full};
const EyeLook HALF     = {16,            Shape::Full};
const EyeLook CLOSED   = {CLOSED_HEIGHT, Shape::Full};
const EyeLook SMILING  = {24,            Shape::Arch};
const EyeLook GLARING  = {24,            Shape::Slanted};
const EyeLook FROWNING = {36,            Shape::Slanted};

const LightLook DARK     = {0,    1000};
const LightLook STEADY   = {1000, 0};
const LightLook FLASHING = {150,  150};
const LightLook PULSING  = {500,  500};
const LightLook FAINT    = {100,  1900};

const Note GREETING_NOTES[] = {{1568, 100}, {2093, 100}, {2637, 100}, {3136, 250}};
const Note CHEER_NOTES[]   = {{2093, 100}, {2637, 100}, {3136, 200}};
const Note GRUNT_NOTES[]   = {{420, 120}, {330, 250}};
const Note GROWL_NOTES[]   = {{420, 90}, {300, 90}, {420, 90}, {300, 90}, {240, 350}};
const Note GASP_NOTES[]    = {{1800, 60}, {2400, 60}, {3200, 150}};
const Note YAWN_NOTES[]    = {{1760, 200}, {1320, 250}, {880, 400}};
const Note HMM_NOTES[]     = {{800, 180}, {1040, 300}};
const Note LULLABY_NOTES[] = {{1568, 200}, {1047, 400}};

const Melody SILENCE = {nullptr, 0};
const Melody GREETING = melodyOf(GREETING_NOTES);
const Melody CHEER   = melodyOf(CHEER_NOTES);
const Melody GRUNT   = melodyOf(GRUNT_NOTES);
const Melody GROWL   = melodyOf(GROWL_NOTES);
const Melody GASP    = melodyOf(GASP_NOTES);
const Melody YAWN    = melodyOf(YAWN_NOTES);
const Melody HMM     = melodyOf(HMM_NOTES);
const Melody LULLABY = melodyOf(LULLABY_NOTES);

const Expression NEUTRAL    = {{OPEN,     OPEN,     true},  DARK,     SILENCE};
const Expression HAPPY      = {{SMILING,  SMILING,  true},  DARK,     CHEER};
const Expression ANNOYED    = {{GLARING,  GLARING,  true},  PULSING,  GRUNT};
const Expression ANGRY      = {{FROWNING, FROWNING, true},  STEADY,   GROWL};
const Expression SURPRISED  = {{WIDE,     WIDE,     true},  FLASHING, GASP};
const Expression TIRED      = {{HALF,     HALF,     true},  FAINT,    YAWN};
const Expression SUSPICIOUS = {{OPEN,     HALF,     true},  PULSING,  HMM};
const Expression ASLEEP     = {{CLOSED,   CLOSED,   false}, DARK,     LULLABY};
