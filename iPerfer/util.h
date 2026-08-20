#ifndef IPERFER_UTIL_H
#define IPERFER_UTIL_H

#include <cstdint>
#include <string>

/**
 * The assignment requires the client and server to write/read data
 * in chunks of 1000 bytes. A 1000-byte application write does not
 * mean TCP sends one 1000-byte packet on the wire. TCP is a stream,
 * so your program must be correct even if the OS splits or combines
 * writes under the hood.
 */
constexpr std::size_t kChunkSize = 1000;

/**
 * These are simple 1-byte control messages used only by this skeleton.
 * Students may keep this convention or replace it with another valid one.
 */
constexpr char kFinByte = '\x04';
constexpr char kAckByte = '\x06';

[[noreturn]] void fail(const std::string& message);
void require(bool condition, const std::string& message);
double bytes_to_megabits_per_second(std::uint64_t bytes, double seconds);

#endif
