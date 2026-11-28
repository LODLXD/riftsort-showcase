#include <unity.h>

#include <string>

#include "line_buffer.h"

namespace {

// Sends a text character by character and returns the last result
LineBuffer::Result send(LineBuffer& buffer, const std::string& text) {
  LineBuffer::Result last = LineBuffer::Result::kNone;
  for (char c : text) last = buffer.push(c);
  return last;
}

void test_simple_line() {
  LineBuffer buffer;
  TEST_ASSERT_EQUAL(LineBuffer::Result::kLine, send(buffer, "PING\n"));
  TEST_ASSERT_EQUAL_STRING("PING", buffer.line());
}

void test_carriage_return_is_ignored() {
  LineBuffer buffer;
  TEST_ASSERT_EQUAL(LineBuffer::Result::kLine, send(buffer, "ROTATE 3\r\n"));
  TEST_ASSERT_EQUAL_STRING("ROTATE 3", buffer.line());
}

void test_nothing_without_line_end() {
  LineBuffer buffer;
  TEST_ASSERT_EQUAL(LineBuffer::Result::kNone, send(buffer, "HOME"));
}

void test_several_lines_in_a_row() {
  LineBuffer buffer;
  send(buffer, "HOME\n");
  TEST_ASSERT_EQUAL(LineBuffer::Result::kLine, send(buffer, "FEED\n"));
  TEST_ASSERT_EQUAL_STRING("FEED", buffer.line());
}

void test_exact_max_length_is_allowed() {
  LineBuffer buffer;
  const std::string line(LineBuffer::kMaxLength, 'A');
  TEST_ASSERT_EQUAL(LineBuffer::Result::kLine, send(buffer, line + "\n"));
  TEST_ASSERT_EQUAL_STRING(line.c_str(), buffer.line());
}

void test_too_long_line_is_discarded() {
  LineBuffer buffer;
  const std::string line(LineBuffer::kMaxLength + 1, 'A');
  TEST_ASSERT_EQUAL(LineBuffer::Result::kTooLong, send(buffer, line + "\n"));
  TEST_ASSERT_EQUAL_STRING("", buffer.line());
}

void test_no_leftover_command_after_overflow() {
  LineBuffer buffer;
  // The rest beyond the limit must not arrive as a separate "EJECT" command
  send(buffer, std::string(LineBuffer::kMaxLength, 'X') + "EJECT\n");
  TEST_ASSERT_EQUAL(LineBuffer::Result::kLine, send(buffer, "PING\n"));
  TEST_ASSERT_EQUAL_STRING("PING", buffer.line());
}

void test_empty_line() {
  LineBuffer buffer;
  TEST_ASSERT_EQUAL(LineBuffer::Result::kLine, send(buffer, "\n"));
  TEST_ASSERT_EQUAL_STRING("", buffer.line());
}

}  // namespace

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_simple_line);
  RUN_TEST(test_carriage_return_is_ignored);
  RUN_TEST(test_nothing_without_line_end);
  RUN_TEST(test_several_lines_in_a_row);
  RUN_TEST(test_exact_max_length_is_allowed);
  RUN_TEST(test_too_long_line_is_discarded);
  RUN_TEST(test_no_leftover_command_after_overflow);
  RUN_TEST(test_empty_line);
  return UNITY_END();
}
