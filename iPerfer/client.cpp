#include "client.h"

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


namespace{

  // Resolve the server and open a connected TCP socket to it.
  int connect_to_server(const std::string& host, int port) {

    int status;
    struct addrinfo hints;
    struct addrinfo* servinfo;  // will point to the results
    
    int sockfd;
    struct addrinfo* p;
    
    std::memset(&hints, 0, sizeof(hints));
    hints.ai_family = AF_UNSPEC; // Allow IPv4 or IPv6
    hints.ai_socktype = SOCK_STREAM; // TCP socket

    const std::string port_str = std::to_string(port);
    status = getaddrinfo(host.c_str(), port_str.c_str(), &hints, &servinfo);
    if (status != 0) {
      fail(std::string("Error: could not resolve host: ") + gai_strerror(status));
    }

    // Loop through all the results and connect to the first we can
    for (p = servinfo; p != nullptr; p = p->ai_next){
      sockfd = socket(p->ai_family, p->ai_socktype, p->ai_protocol);
      if (sockfd == -1) {
        continue; // try next
      }

      if (connect(sockfd, p->ai_addr, p->ai_addrlen) == -1) {
        close(sockfd);
        continue; // try next
      }
      break; // once we get here, we must have connected successfully
    }

    if (p == NULL) {
        fail("Error: could not connect to server");
    }

    freeaddrinfo(servinfo); // all done with this structure
    require(sockfd >= 0, "Error: could not connect to server");
    return sockfd;
  }
  
  // Helper: Send an entire buffer over a socket
  // BEEJ's guide 7.4
  int sendall(int s, char *buf, int *len)
  {
      int total = 0;        // how many bytes we've sent
      int bytesleft = *len; // how many we have left to send
      int n;

      while(total < *len) {
          n = send(s, buf+total, bytesleft, 0);
          if (n == -1) { break; }
          total += n;
          bytesleft -= n;
      }

      *len = total; // return number actually sent here

      return n==-1?-1:0; // return -1 on failure, 0 on success
  } 

} // anonymous namespace to keep helper functions private to this file

using Clock = std::chrono::steady_clock;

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
  
  // Connect to the server
  const int sock = connect_to_server(g_config.hostname, g_config.port);

  // chunk size is 1000 bytes, defined as kChunkSize in util.h
  std::vector<char> chunk(kChunkSize, 0);
  int bytes_sent = 0;
  int *len = new int(kChunkSize);

  // Start timing
  auto start_time = Clock::now();
  auto end_time = start_time + std::chrono::seconds(g_config.duration_seconds);

  while (Clock::now() < end_time) {
    // Send the chunk
    int status = sendall(sock, chunk.data(), len);
    if (status == -1) {
      close(sock);
      fail("Error: failed to send data to server");
    }
    bytes_sent += *len;
  }

  // Send FIN byte
  char fin = kFinByte;
  if (send(sock, &fin, sizeof(fin), 0) == -1) {
    close(sock);
    fail("Error: failed to send FIN to server");
  }

  // Wait for ACK
  char ack;
  int received = recv(sock, &ack, sizeof(ack), 0);
  // stop timing after receiving ACK
  auto stop_time = Clock::now();

  close(sock);
  if (received != 1 || ack != kAckByte) {
    fail("Error: did not receive acknowledgement from server");
  }

  double elapsed_seconds = std::chrono::duration<double>(stop_time - start_time).count();
  double rate_mbps = bytes_to_megabits_per_second(bytes_sent, elapsed_seconds);
  std::cout << "Sent=" << bytes_sent / 1000 << " KB, Rate=" << std::fixed
            << std::setprecision(3) << rate_mbps << " Mbps\n";

  // std::cerr
  //     << "Client mode skeleton: implement socket creation, connect(), send(), "
  //     << "FIN/ACK handling, and throughput reporting in client.cpp\n";
  // std::exit(EXIT_FAILURE);
}
