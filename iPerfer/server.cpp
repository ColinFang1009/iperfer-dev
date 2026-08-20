#include "server.h"

#include "iPerfer.h"
#include "util.h"

#include <iostream>

void Server::run() const {
  /**
   * TODO: Implement server mode.
   *
   * High-level requirements from the assignment:
   * 1. Create a TCP listening socket.
   * 2. Set SO_REUSEADDR so repeated tests on the same port work reliably.
   * 3. Bind to g_config.port on the local machine.
   * 4. Listen for one client connection and accept it.
   * 5. Repeatedly receive data from the client as quickly as possible.
   * 6. Detect the client's end-of-transfer signal (a FIN message).
   * 7. Send an acknowledgement back to the client.
   * 8. Print:
   *      Received=X KB, Rate=Y Mbps
   * 9. Exit after handling one connection.
   *
   * Guidance:
   * - Use socket(), setsockopt(), bind(), listen(), accept(), recv(), send().
   * - The assignment says data should be read in chunks of 1000 bytes. That
   *   means your application buffer should be 1000 bytes, but recv() can still
   *   return fewer bytes than requested. That is normal in TCP.
   * - Count only actual application data bytes. If you use a 1-byte FIN marker,
   *   do not count that byte in the throughput summary.
   * - Think carefully about when to start and stop the timer. A clean choice is
   *   to start when the first data arrives and stop when the FIN is received.
   * - The server and client throughput values may differ slightly because they
   *   measure time at different endpoints.
   *
   * Common pitfalls:
   * - Forgetting htons() when storing the port in sockaddr_in
   * - Forgetting htonl(INADDR_ANY) for the bind address
   * - Assuming recv() returns exactly one application message per call
   * - Counting control bytes as data bytes
   */

  std::cerr
      << "Server mode skeleton: implement socket setup, bind/listen/accept, "
      << "recv(), FIN/ACK handling, and throughput reporting in server.cpp\n";
  std::exit(EXIT_FAILURE);
}
