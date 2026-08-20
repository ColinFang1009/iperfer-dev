import sys
import os
import unittest
import test_util
from test_util import points
import subproc_util
from mininet_util import AutograderNetwork, NetworkTester, mininet_cleanup
from grading_rubric import Points, Config

__unittest = True


class IPerferTestCases(unittest.TestCase):
    """
    Test cases for iPerfer implementation. Apart from
    argument handling tests, the other tests use iperf
    to measure link throughput and compares that value
    to the value measured by the students' iPerfer
    implementation.
    """

    @classmethod
    def setUpClass(cls):
        cls.opts = test_util.get_opts()
        print("############### Testing iPerfer ###############\n")
        
        if not os.path.isdir("./iPerfer"):
            print("Run grader on top-level Assignment directory")
            sys.exit(1)
            
        cls.student_binary = "./iPerfer/iPerfer"
        if not os.path.exists(cls.student_binary):
            print("Compile iPerfer before testing!")
            sys.exit(1)

        cls.error_timeout = Config["iperfer_tests"]["error_timeout"]
        cls.iperf_time = Config["iperfer_tests"]["iperf_time"]
        cls.tolerance = Config["iperfer_tests"]["tolerance"]
        # cleanup here in case we exited somewhere else
        mininet_cleanup()
        cls.net = NetworkTester(AutograderNetwork())
        cls.net.start()

    # @points(Points["test_arg_handling1"])
    # def test_arg_handling1(self):
    #     # Check missing args
    #     pattern = "Error: missing or extra arguments"
    #     cmd = [self.student_binary, "-s", "-p"]
    #     self.run_arg_handling_test(cmd, pattern)

    # @points(Points["test_arg_handling2"])
    # def test_arg_handling2(self):
    #     # Check invalid port number
    #     pattern = "Error: port number must be in the range of [1024, 65535]"
    #     cmd = [self.student_binary, "-s", "-p", "80"]
    #     self.run_arg_handling_test(cmd, pattern)

    # @points(Points["test_arg_handling3"])
    # def test_arg_handling3(self):
    #     # Check invalid time number
    #     pattern = "Error: time argument must be greater than 0"
    #     cmd = [self.student_binary, "-c", "-h", "localhost", "-p", "8001", "-t", "-10"]
    #     self.run_arg_handling_test(cmd, pattern)

    @points(Points["test_conn1"])
    def test_conn1(self):
        src_host = "h1"
        dst_host = "h2"
        self.run_link_test(src_host, dst_host)

    @points(Points["test_conn2"])
    def test_conn2(self):
        src_host = "h1"
        dst_host = "h3"
        self.run_link_test(src_host, dst_host)

    @points(Points["test_conn3"])
    def test_conn3(self):
        src_host = "h1"
        dst_host = "h6"
        self.run_link_test(src_host, dst_host)

    @points(Points["test_conn4"])
    def test_conn4(self):
        src_host = "h2"
        dst_host = "h4"
        self.run_link_test(src_host, dst_host)

    @points(Points["test_conn5"])
    def test_conn5(self):
        src_host = "h3"
        dst_host = "h4"
        self.run_link_test(src_host, dst_host)

    @points(Points["test_conn6"])
    def test_conn6(self):
        src_host = "h3"
        dst_host = "h6"
        self.run_link_test(src_host, dst_host)

    @points(Points["test_conn7"])
    def test_conn7(self):
        src_host = "h4"
        dst_host = "h5"
        self.run_link_test(src_host, dst_host)

    def run_arg_handling_test(self, cmd, pattern):
        cmd = test_util.get_safe_cmd(cmd, net_jail=True)
        cmd_out = subproc_util.run_cmd_in_subprocess(
            cmd, self.error_timeout, check_exit_code=False
        )
        timeout = cmd_out is None
        error_msg = "Timeout during argument error handling test"
        self.assertFalse(timeout, error_msg)
        pattern_found = test_util.search_for_pattern(pattern, cmd_out)
        error_msg = "Incorrect error handling message"
        self.assertTrue(pattern_found, error_msg)

    def run_link_test(self, src_host, dst_host):
        iperfer_args = {
            "src_host": src_host,
            "dst_host": dst_host,
            "binary": self.student_binary,
            "sendtime": str(self.iperf_time),
            "port": self.opts.port,
        }
        iperf_baseline = self.net.iperf_measurement(src_host, dst_host, self.iperf_time)
        # bandwidth iperf has measured, dst is more reliable
        # and closer to the student solution typically
        iperf_dst_bw = float(iperf_baseline["dst"]["bw"])
        # XXX: Note for next year, could also extend window
        # to use iperf_dst and iperf_src,
        # making grading even more lenient
        iperf_bw = iperf_dst_bw
        lower_window = iperf_bw * (1 - self.tolerance)
        upper_window = iperf_bw * (1 + self.tolerance)
        student_output = self.net.iPerfer_measurement(**iperfer_args)
        timeout_or_bad_exit_code = student_output is None
        self.assertFalse(
            timeout_or_bad_exit_code, "iPerfer timed out or exited non-zero"
        )
        self.assertTrue(
            student_output["src"] is not None, "Client output missing or unreadable"
        )
        self.assertTrue(
            student_output["dst"] is not None, "Server output missing or unreadable"
        )
        self.assertEqual(
            student_output["src"]["bytes_unit"], "KB", "Client incorrect unit for Sent"
        )
        self.assertEqual(
            student_output["dst"]["bytes_unit"],
            "KB",
            "Server incorrect unit for Received",
        )
        self.assertEqual(
            student_output["src"]["bw_unit"], "Mbps", "Client bandwidth unit incorrect"
        )
        self.assertEqual(
            student_output["dst"]["bw_unit"], "Mbps", "Server bandwidth unit incorrect."
        )
        student_src_bytes = student_output["src"]["bytes"]
        student_dst_bytes = student_output["dst"]["bytes"]
        self.assertEqual(
            student_src_bytes,
            student_dst_bytes,
            "Sent and Received bytes are not equal",
        )

        student_src_bw = float(student_output["src"]["bw"])
        student_dst_bw = float(student_output["dst"]["bw"])
        if self.opts.verbose:
            print(
                "\n### iperf bandwidth: {} Mbps, window [{} {}]".format(
                    iperf_dst_bw, lower_window, upper_window
                )
            )
            print(
                "### Student bandwidth: client {} Mbps, server {} Mbps".format(
                    student_src_bw, student_dst_bw
                )
            )
        in_window = lower_window <= student_src_bw and upper_window >= student_src_bw
        self.assertTrue(in_window, "Client outside bandwidth window")
        in_window = lower_window <= student_dst_bw and upper_window >= student_dst_bw
        self.assertTrue(in_window, "Server outside bandwidth window")

    @classmethod
    def tearDownClass(cls):
        cls.net.stop()
