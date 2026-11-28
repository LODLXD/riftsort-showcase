#include "line_buffer.h"

LineBuffer::Result LineBuffer::push(char c) {
  if (c == '\r') return Result::kNone;

  if (c == '\n') {
    const bool was_too_long = overflow_;
    buffer_[length_] = '\0';
    length_ = 0;
    overflow_ = false;
    if (was_too_long) {
      buffer_[0] = '\0';
      return Result::kTooLong;
    }
    return Result::kLine;
  }

  if (overflow_) return Result::kNone;
  if (length_ >= kMaxLength) {
    overflow_ = true;
    return Result::kNone;
  }
  buffer_[length_++] = c;
  return Result::kNone;
}
