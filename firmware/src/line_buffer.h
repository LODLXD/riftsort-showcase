#pragma once

#include <cstddef>

// Collects characters from the serial port into complete lines.
//
// Deliberately free of Arduino dependencies, so the logic can be tested on
// a computer (pio test -e native). Fixed buffer size instead of String,
// because dynamic memory fragments over time on the ESP.
class LineBuffer {
 public:
  // Per docs/protocol.md: at most 64 characters per line
  static constexpr std::size_t kMaxLength = 64;

  enum class Result {
    kNone,     // line not finished yet
    kLine,     // line finished, available via line()
    kTooLong,  // line was too long and has been discarded
  };

  // Take one character. '\n' ends the line, '\r' is ignored.
  Result push(char c);

  // The last finished line, null-terminated. Valid until the next push().
  const char* line() const { return buffer_; }

 private:
  char buffer_[kMaxLength + 1] = {};
  std::size_t length_ = 0;
  // After an overflow, discard everything up to the next '\n', otherwise
  // the rest of the broken line would be read as a new command
  bool overflow_ = false;
};
