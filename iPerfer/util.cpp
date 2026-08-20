#include "util.h"

#include <cstdlib>
#include <iostream>

[[noreturn]] void fail(const std::string& message) {
  std::cerr << message << '\n';
  std::exit(EXIT_FAILURE);
}

void require(bool condition, const std::string& message) {
  if (!condition) {
    fail(message);
  }
}

double bytes_to_megabits_per_second(std::uint64_t bytes, double seconds) {
  require(seconds > 0.0, "measured time must be positive");
  return (static_cast<double>(bytes) * 8.0) / (seconds * 1000.0 * 1000.0);
}
