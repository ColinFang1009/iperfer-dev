#include "client.h"

#include "iPerfer.h"
#include "util.h"

#include <iostream>

void Client::run() const {
  /**
   * TODO: Implement client mode.
   *
   * High-level requirements from the assignment:
   * 1. Create a TCP socket.
   * 2. Resolve the server hostname from g_config.hostname.
   * 3. Connect to the server at g_config.port.
   * 4. Repeatedly send 1000-byte chunks for roughly g_config.duration_seconds.
   * 5. After the data phase, send a short "FIN" message to tell the server
   *    that no more application data is coming.
   * 6. Wait for an acknowledgement from the server.
   * 7. Print:
   *      Sent=X KB, Rate=Y Mbps
   *
   * Guidance:
   * - Use the POSIX socket API directly:
   *     socket(), getaddrinfo() or gethostbyname(), connect(), send(), recv()
   * - TCP is stream-oriented, so one call to send() may send fewer than the
   *   bytes you asked for. A robust solution should loop until the full buffer
   *   has been written.
   * - The assignment says the reported rate should use measured elapsed time,
   *   not just the integer value from -t. That means you should start timing
   *   when you begin sending and stop timing after the acknowledgement arrives.
   * - Count only the application data bytes toward X. Do not include the FIN
   *   byte or acknowledgement byte in the throughput summary.
   * - 1 KB = 1000 bytes and 1 Mb = 1,000,000 bits for this assignment.
   *
   * Suggested decomposition:
   * - helper to connect to the server
   * - helper to send an entire buffer
   * - timing loop for the 1000-byte data chunks
   * - final reporting logic
   */

  std::cerr
      << "Client mode skeleton: implement socket creation, connect(), send(), "
      << "FIN/ACK handling, and throughput reporting in client.cpp\n";
  std::exit(EXIT_FAILURE);
}
