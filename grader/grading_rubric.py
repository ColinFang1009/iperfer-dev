# In this file we define the parameters used to
# grade the assignment including points for each
# test case, test parameters such as timeouts and
# tolerance values and expected values used by
# various tests. If we wish to change any of these
# values, we can just change them here. Since we plan
# to distribute the tester as an executable binary,
# any changes to these values would require the binary
# to be recompiled.


# We currently just have a flat dictionary that
# maps test cases to associated points. Later if
# we feel so, we could have a nested structure
# that groups tests under a test suite together
# or use a single specified value across multiple
# tests.
Points = {}

# We define the test configuration object in this file.
# This object captures the tuning parameters of the
# tests which includes the timeout values, allowed
# error margins, etc. See the configuration values
# for each test suite below.
Config = {}

# We also define the expected values used by various
# tests in this file. See the expected values
# for each test suite below.
Expected_Values = {}

################################################
# IPerfer Tests
################################################

Config["iperfer_tests"] = {
    # Error handling tests should fail within 3 seconds
    "error_timeout": 3,
    # Time in seconds for which iperf is run
    "iperf_time": 10,
    # The tolerance value in percentage that determines
    # the window for accepted bandwidth values.
    "tolerance": 0.2,
}

# Points for the 3 argument handling tests.
# These tests evaluate if the executable correctly
# handles incorrect arguments and incorrect number
# of arguments passed to the executable
Points["test_arg_handling1"] = 10
Points["test_arg_handling2"] = 10
Points["test_arg_handling3"] = 10

# Points for the 7 connection measurement tests.
# These tests evaluate if the iPerfer executable
# from the students' code output values are that
# are comparable to the output from the iperf tool
# within a reasonable margin of error.
Points["test_conn1"] = 10
Points["test_conn2"] = 10
Points["test_conn3"] = 10
Points["test_conn4"] = 10
Points["test_conn5"] = 10
Points["test_conn6"] = 10
Points["test_conn7"] = 10

################################################
# Custom Topology Tests
################################################

Config["topology_tests"] = {
    # Allowed error margin in Mbps for throughput measurements
    "throughput_error_threshold": 10.0,
    # Allowed error margin in ms for latency measurements
    "latency_error_threshold": 20.0,
    # Time in seconds for which iperf is run
    "iperf_time": 10,
    # The number of packets used while running ping
    "ping_count": 10,
}

Expected_Values[
    "topology_tests"
] = """
{
    "hosts": 10,
    "switches": 5,
    "links": 13,
    "l1": {
        "delay": 50,
        "throughput": 20
    },
    "l2": {
        "delay": 60,
        "throughput": 40
    },
    "l3": {
        "delay": 80,
        "throughput": 30
    }

}
"""


# Checks the basic elements of the topology
# such as the expected number of hosts, links
# and switches.
Points["test_basic_topology_elements"] = 5

# Checks the existence of expected links between
# hosts and switches.
Points["test_host_to_switch_links"] = 5

# Points for the tests that evaluate the
# latency and throughput of the constrained
# links in the topology.
Points["test_constrained_link_1"] = 10
Points["test_constrained_link_2"] = 10
Points["test_constrained_link_3"] = 10
