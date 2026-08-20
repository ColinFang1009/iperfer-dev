#include "client.h"
#include "iPerfer.h"
#include "server.h"
#include "util.h"

#include <cstdlib>
#include <iostream>
#include <string>

IPerferConfig g_config;

namespace {

[[noreturn]] void print_usage() {
  std::cout << "Usage server: ./iPerfer -s -p <listen_port>\n";
  std::cout << "Usage client: ./iPerfer -c -h <hostname> -p <server_port> -t <time>\n";
  std::exit(EXIT_FAILURE);
}

int parse_int(const char* value) {
  char* end = nullptr;
  const long parsed = std::strtol(value, &end, 10);
  require(end != value && *end == '\0', "Error: missing or extra arguments");
  return static_cast<int>(parsed);
}

void parse_args(int argc, char** argv) {
  if (argc == 4 && std::string(argv[1]) == "-s" && std::string(argv[2]) == "-p") {
    g_config.is_server = true;
    g_config.port = parse_int(argv[3]);
  } else if (argc == 8 && std::string(argv[1]) == "-c" &&
             std::string(argv[2]) == "-h" && std::string(argv[4]) == "-p" &&
             std::string(argv[6]) == "-t") {
    g_config.is_server = false;
    g_config.hostname = argv[3];
    g_config.port = parse_int(argv[5]);
    g_config.duration_seconds = parse_int(argv[7]);
  } else if (argc == 1) {
    fail("Error: missing or extra arguments");
  } else {
    print_usage();
  }

  if (g_config.port < 1024 || g_config.port > 65535) {
    fail("Error: port number must be in the range of [1024, 65535]");
  }

  if (!g_config.is_server && g_config.duration_seconds <= 0) {
    fail("Error: time argument must be greater than 0");
  }
}

}  // namespace

int main(int argc, char** argv) {
  parse_args(argc, argv);

  if (g_config.is_server) {
    Server server;
    server.run();
  } else {
    Client client;
    client.run();
  }

  return 0;
}
