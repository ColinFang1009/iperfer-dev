#ifndef IPERFER_H
#define IPERFER_H

#include <string>

/**
 * Configuration derived from command-line arguments.
 *
 * Students do not need to change this struct for the assignment.
 * The goal is to keep argument parsing fixed and let students focus
 * on socket setup, data transfer, and measurement.
 */
struct IPerferConfig {
  bool is_server = false;
  int port = 0;
  std::string hostname;
  int duration_seconds = 0;
};

extern IPerferConfig g_config;

#endif
