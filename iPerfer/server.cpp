#include "server.h"

#include "iPerfer.h"
#include "util.h"

#include <iostream>

#include <sys/types.h>
#include <sys/socket.h>
#include <netdb.h>
#include <unistd.h>
#include <cstring>
#include <vector>
#include <chrono>
#include <iomanip>

// anonymous namespace to keep helper functions private to this file
namespace{

//input: port, output: listening socket
// Note: Set SO_REUSEADDR so repeated tests on the same port work reliably.
// Common pitfalls:
//   * - Forgetting htons() when storing the port in sockaddr_in
//   * - Forgetting htonl(INADDR_ANY) for the bind address
int create_listening_socket(int port) {
  int sock = socket(AF_INET, SOCK_STREAM, 0);
  require(sock >= 0, "Error: could not create socket");

  // set SO_REUSEADDR so repeated tests on the same port work reliably
  int optval = 1;
  if (setsockopt(sock, SOL_SOCKET, SO_REUSEADDR, &optval, sizeof(optval)) == -1) {
    close(sock);
    fail("Error: could not set SO_REUSEADDR");
  }

  // struct the address to bind to
  struct sockaddr_in addr;
  std::memset(&addr, 0, sizeof(addr));
  addr.sin_family = AF_INET;
  addr.sin_addr.s_addr = htonl(INADDR_ANY); // bind to all interfaces
  addr.sin_port = htons(port); // convert port to network byte order

  // bind the socket to the address
  //int bind(int sockfd, struct sockaddr *my_addr, int addrlen);
  int bind_status = bind(sock, reinterpret_cast<struct sockaddr*>(&addr), sizeof(addr));
  if (bind_status == -1) {
    close(sock);
    fail("Error: could not bind to port");
  }

  // listen for incoming connections
  // int listen(int sockfd, int backlog); 
  int listen_status = listen(sock, 1); // backlog of 1 since we only handle one connection
  if (listen_status == -1) {
    close(sock);
    fail("Error: could not listen on socket");
  }

  return sock;
}


}



using Clock = std::chrono::steady_clock;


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

  // Step 1-3, Create a listening socket
  int listen_sock = create_listening_socket(g_config.port);
  require(listen_sock >= 0, "Error: could not create listening socket");

  // Step 4, Connect to a client - accept() blocks until a client connects
  // In this assignment, we only need to handle one client connection, so we can
  // close the listening socket after accept() returns.
  int conn_sock = accept(listen_sock, nullptr, nullptr);
  if (conn_sock < 0) {
    close(listen_sock);
    fail("Error: could not accept connection");
  }

  // Step 5, Repeatedly receive data from the client as quickly as possible.
  std::vector<char> buffer(kChunkSize);
  Clock::time_point start_time;
  bool timing_started = false;

  int bytes_received = 0;
  while (true) {
    int received = recv(conn_sock, buffer.data(), buffer.size(), 0);
    if (received < 0) {
      close(conn_sock);
      close(listen_sock);
      fail("Error: failed to receive data from client");
    } else if (received == 0) {
      // Client closed the connection without sending a FIN marker.
      fail("Error: client closed connection without sending FIN");
    } 

    if (!timing_started) {
      start_time = Clock::now();
      timing_started = true;
    }
    bytes_received += received;
    

    // Step 6, Detect the client's end-of-transfer signal (a FIN message).
    // FIN marker should be the last byte of the last chunk received. If the last byte is the FIN marker, we can break out of the loop.
    if (received > 0 && buffer[received - 1] == kFinByte) {
      bytes_received -= 1; // Don't count the FIN marker as data
      break;
    }
  }

  Clock::time_point end_time = Clock::now();

  // Step 7, Send an acknowledgement back to the client.
  char ack = kAckByte;
  if (send(conn_sock, &ack, sizeof(ack), 0) < 0) {
    close(conn_sock); 
    close(listen_sock);
    fail("Error: failed to send acknowledgement to client");
  }

  // Step 8, Print: Received=X KB, Rate=Y Mbps
  double duration = -1.0;
  if (timing_started) {
    duration = std::chrono::duration<double>(end_time - start_time).count();
  }
  if (duration <= 0.0) {
    duration = 1e-6; // Avoid division by zero, treat as 1 second if no timing
  }

  double rate_mbps = bytes_to_megabits_per_second(bytes_received, duration);

  std::cout << "Received=" << bytes_received / 1000 << " KB, Rate=" << std::fixed
            << std::setprecision(3) << rate_mbps << " Mbps\n";



  // CLEANUP
  // Close the listening socket since we only handle one connection
  close(listen_sock);
  // Close the connection socket
  close(conn_sock);
  

  // std::cerr
  //     << "Server mode skeleton: implement socket setup, bind/listen/accept, "
  //     << "recv(), FIN/ACK handling, and throughput reporting in server.cpp\n";
  // std::exit(EXIT_FAILURE);
}
