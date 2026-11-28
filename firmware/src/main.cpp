// Riftsort drive controller (ESP32-S3)
//
// Milestone 1: receives lines over USB and answers PING.
// The state machine and the commands from docs/protocol.md follow in
// milestone 2, motors and sensors from milestone 3.

#include <Arduino.h>

#include "line_buffer.h"

namespace {

LineBuffer input;

void reply(const char* text) {
  Serial.print(text);
  Serial.print('\n');
}

void handle(const char* line) {
  if (strcmp(line, "PING") == 0) {
    reply("PONG");
    return;
  }
  // All other commands arrive with the state machine (milestone 2)
  reply("ERR UNKNOWN_COMMAND");
}

}  // namespace

void setup() {
  // OPEN: disable the motor drivers here first thing (ENABLE pins) as soon
  // as the pinout is settled (hardware/pinout.md). Until then the firmware
  // does not drive a single output.
  Serial.begin(115200);
  reply("STATE BOOT");
  reply("STATE NOT_HOMED");
}

void loop() {
  while (Serial.available() > 0) {
    switch (input.push(static_cast<char>(Serial.read()))) {
      case LineBuffer::Result::kLine:
        handle(input.line());
        break;
      case LineBuffer::Result::kTooLong:
        reply("ERR LINE_TOO_LONG");
        break;
      case LineBuffer::Result::kNone:
        break;
    }
  }
}
