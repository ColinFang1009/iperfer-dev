import unittest
import json
import os
import importlib.util
from mininet.net import Mininet
from test_util import points
from mininet_util import NetworkTester
from grading_rubric import Points, Config, Expected_Values

__unittest = True


class CustomTopologyTestCases(unittest.TestCase):
    """
    Tests for the custom topology section of the assignment.
    For the tests that check the basic elements and connectivity
    of the topology, we use the Python API. However, the API
    does not provide a way to inspect the throughput and delay
    of a link. For this, we run ping and iperf on the constrained
    links.
    """

    @classmethod
    def setUpClass(cls):
        print("############### Testing Custom Topology ###############\n")

        # We dynamically import the custom_topology module instead of a simple
        # static import. This is because we want to provide the tester as an
        # executable binary, but require the students to fill in the custom_topology.py
        # file. A direct static import would result in the custom_topology.py being
        # bundled into the executable we provide. Instead we want the executable
        # to pull in this module (which the students write) at runtime and use it.
        spec = importlib.util.spec_from_file_location("custom_topology", "custom_topology.py")
        custom_topology = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(custom_topology)
        cls.net = custom_topology.get_mininet_instance()
        cls.net.start()
        cls.net_tester = NetworkTester(None, cls.net)

        cls.iperf_time = Config["topology_tests"]["iperf_time"]
        cls.ping_count = Config["topology_tests"]["ping_count"]
        cls.throughput_error_threshold = Config["topology_tests"][
            "throughput_error_threshold"
        ]
        cls.latency_error_threshold = Config["topology_tests"][
            "latency_error_threshold"
        ]
        cls.expected_values = json.loads(Expected_Values["topology_tests"])

    @points(Points["test_basic_topology_elements"])
    def test_basic_topology_elements(self):
        self.assertTrue(
            isinstance(self.net, Mininet),
            "The get_mininet_instance function should return a Mininet instance.",
        )
        self.assertEqual(
            len(self.net.hosts),
            self.expected_values["hosts"],
            "Topology should have {} hosts.".format(self.expected_values["hosts"]),
        )
        self.assertEqual(
            len(self.net.switches),
            self.expected_values["switches"],
            "Topology should have {} switches.".format(
                self.expected_values["switches"]
            ),
        )
        self.assertEqual(
            len(self.net.links),
            self.expected_values["links"],
            "Topology should have {} links in total.".format(
                self.expected_values["links"]
            ),
        )

    @points(Points["test_host_to_switch_links"])
    def test_host_to_switch_links(self):
        self.verify_link_exists("h1", "s1")
        self.verify_link_exists("h2", "s1")
        self.verify_link_exists("h3", "s2")
        self.verify_link_exists("h4", "s2")
        self.verify_link_exists("h5", "s3")
        self.verify_link_exists("h6", "s3")
        self.verify_link_exists("h7", "s4")
        self.verify_link_exists("h8", "s4")
        self.verify_link_exists("h9", "s5")
        self.verify_link_exists("h10", "s5")

    @points(Points["test_constrained_link_1"])
    def test_constrained_link_1(self):
        self.verify_constrained_link(
            "h1",
            "h7",
            self.expected_values["l1"]["throughput"],
            2 * self.expected_values["l1"]["delay"],
        )

    @points(Points["test_constrained_link_2"])
    def test_constrained_link_2(self):
        self.verify_constrained_link(
            "h3",
            "h9",
            self.expected_values["l2"]["throughput"],
            2 * self.expected_values["l2"]["delay"],
        )

    @points(Points["test_constrained_link_3"])
    def test_constrained_link_3(self):
        self.verify_constrained_link(
            "h1",
            "h6",
            self.expected_values["l3"]["throughput"],
            2 * self.expected_values["l3"]["delay"],
        )

    def verify_constrained_link(self, node1, node2, bw, rtt):
        iperf_bws = self.net_tester.iperf_measurement(node1, node2, self.iperf_time)
        iperf_dst_bw = float(iperf_bws["dst"]["bw"])
        throughput_diff = abs(iperf_dst_bw - bw)
        self.assertTrue(
            throughput_diff <= self.throughput_error_threshold,
            "Throughput between nodes {} and {} is outside expected window.".format(
                node1, node2
            ),
        )
        ping_rtt = self.net_tester.ping_measurement(node1, node2, self.ping_count)
        latency_diff = abs(ping_rtt - rtt)
        self.assertTrue(
            latency_diff <= self.latency_error_threshold,
            "Latency between nodes {} and {} is outside expected window.".format(
                node1, node2
            ),
        )

    def verify_link_exists(self, node1, node2):
        link_exists = False
        for link in self.net.links:
            if (link.intf1.node.name == node1 and link.intf2.node.name == node2) or (
                link.intf1.node.name == node2 and link.intf2.node.name == node1
            ):
                link_exists = True
                break
        self.assertTrue(
            link_exists,
            "A link should be present between {} and {}.".format(node1, node2),
        )
