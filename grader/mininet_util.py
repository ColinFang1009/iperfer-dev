import subprocess
import time
import signal
import re
import subproc_util
from test_util import get_safe_cmd
from mininet.clean import Cleanup
from mininet.net import Mininet
from mininet.link import TCLink
from mininet.topo import Topo

class NetworkTester:
    """Wrapper around mininet topology for sending commands across hosts."""

    def inspect_ping_output(self, output):
        """
        Inspect the output of the ping command and return
        the 'minimum' observed rtt value.
        """
        regex = re.compile(
            r"rtt min/avg/max/mdev = (\d+\.\d+)/\d+\.\d+/\d+\.\d+/\d+\.\d+ ms"
        )
        result = regex.search(output)
        if not result:
            return None
        return float(result.group(1))

    def inspect_iperf_output(self, output):
        regex = re.compile(r"\s(\d*[\.\d]*)\s(\wbits/sec)")
        result = regex.search(output)
        if not result:
            return None
        ret = {"bw": float(result.group(1)), "bw_unit": result.group(2)}
        return ret

    def inspect_iPerfer_output(self, output):
        try:
            regex = re.compile(r"\w*=(\d*.\d*)\s(\w*), Rate=(\d*.\d*)\s(\w*)")
            result = regex.search(output)
            if not result:
                return None
            ret = {
                "bytes": int(result.group(1)),
                "bytes_unit": result.group(2),
                "bw": float(result.group(3)),
                "bw_unit": result.group(4),
            }
            return ret
        except ValueError:
            # Couldn't parse bytes to int
            return None

    def ping_measurement(self, src_host, dst_host, count):
        """Get ping measurement of minimum RTT between src and dst."""
        try:
            src_host = self.net[src_host]
            dst_host = self.net[dst_host]
            src_proc_cmd = ["ping", "-c", str(count), dst_host.IP()]
            src_proc = src_host.popen(
                src_proc_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            src_str, _ = src_proc.communicate()
            if isinstance(src_str, bytes):
                src_str = src_str.decode("utf-8")

            return self.inspect_ping_output(src_str)
        except subprocess.CalledProcessError as e:
            print("Running ping failed")
            raise e

    def iperf_measurement(self, src_host, dst_host, seconds):
        """Get iperf measurement of bandwidth between src and dst."""
        try:
            src_host = self.net[src_host]
            dst_host = self.net[dst_host]
            # -m means use Mbits, -l is for buffer size (use same as us, 1K)
            dst_proc_cmd = ["iperf", "-s", "-f", "m"]
            dst_proc = dst_host.popen(
                dst_proc_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            # Wait for server to startup
            time.sleep(0.5)
            src_proc_cmd = ["iperf", "-c", dst_host.IP(), "-t", str(seconds), "-f", "m"]
            src_proc = src_host.popen(
                src_proc_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            src_str, _ = src_proc.communicate()
            if isinstance(src_str, bytes):
                src_str = src_str.decode("utf-8")
            # Wait for client to cleanup connection to server before
            # sigint the server, not a big deal if we don't,
            # but otherwise the client prints a warning message
            time.sleep(0.5)
            dst_proc.send_signal(signal.SIGINT)
            # stdout is a file, so loop through and get output of server
            dst_str = [
                line.decode("utf-8") if isinstance(line, bytes) else line
                for line in dst_proc.stdout
            ]
            dst_str = "".join(dst_str)
            ret = {
                "src": self.inspect_iperf_output(src_str),
                "dst": self.inspect_iperf_output(dst_str),
            }
            return ret
        except subprocess.CalledProcessError as e:
            print("Running iperf benchmark failed")
            raise e

    # XXX: Could be written better for more use cases/more processes
    def iPerfer_measurement(self, src_host, dst_host, binary, sendtime, port):
        """Run the student iPerfer client and server with a timeout."""
        try:
            leeway = 5  # extra seconds before timeout
            src_host = self.net[src_host]
            dst_host = self.net[dst_host]
            dst_flags = get_safe_cmd([binary, "-s", "-p", port])
            src_flags = get_safe_cmd(
                [binary, "-c", "-h", dst_host.IP(), "-p", port, "-t", sendtime]
            )
            # print("\nRunning server with {}\n".format(" ".join(dst_flags)))
            dst_proc = dst_host.popen(
                dst_flags, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            # Wait for server to start up before starting client, shouldn't
            # take more than 1 second
            time.sleep(1)
            # print("\nRunning client with {}\n".format(" ".join(src_flags)))
            src_proc = src_host.popen(
                src_flags, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            successful = subproc_util.time_procs(
                [src_proc, dst_proc], int(sendtime) + leeway
            )
            if not successful:
                return None
            src_str, _ = src_proc.communicate()
            dst_str, _ = dst_proc.communicate()
            # print("\n---server output---\n")
            # print(dst_str)
            # print("\n---client output---\n")
            # print(src_str)
            if isinstance(src_str, bytes):
                src_str = src_str.decode("utf-8")
            if isinstance(dst_str, bytes):
                dst_str = dst_str.decode("utf-8")
            ret = {
                "src": self.inspect_iPerfer_output(src_str),
                "dst": self.inspect_iPerfer_output(dst_str),
            }
            return ret
        except subprocess.CalledProcessError as e:
            print("Running student iPerfer raised exception {}".format(e))
            return None

    def __init__(self, topo, net=None):
        if net is not None:
            self.net = net
        else:
            self.topo = topo
            self.net = Mininet(
                topo=topo,
                link=TCLink,
                autoPinCpus=True,
                autoSetMacs=True,
                autoStaticArp=True,
            )

    def start(self):
        self.net.start()

    def stop(self):
        self.net.stop()


class AutograderNetwork(Topo):
    """Mininet topology to be used for testing solution."""

    h1s1 = {"bw": 20, "delay": "1ms"}
    h2s1 = {"bw": 20, "delay": "2ms"}
    s1s2 = {"bw": 18, "delay": "2ms"}
    h3s2 = {"bw": 17, "delay": "3ms"}
    h4s2 = {"bw": 16, "delay": "4ms"}
    s2s3 = {"bw": 15, "delay": "2ms"}
    h5s3 = {"bw": 14, "delay": "5ms"}
    h6s3 = {"bw": 13, "delay": "6ms"}

    def __init__(self, **opts):
        """Initialize the toplogy."""
        Topo.__init__(self, **opts)
        h1 = self.addHost("h1")
        h2 = self.addHost("h2")
        h3 = self.addHost("h3")
        h4 = self.addHost("h4")
        h5 = self.addHost("h5")
        h6 = self.addHost("h6")
        s1 = self.addSwitch("s1")
        s2 = self.addSwitch("s2")
        s3 = self.addSwitch("s3")

        self.addLink(h1, s1, bw=self.h1s1["bw"], delay=self.h1s1["delay"])
        self.addLink(h2, s1, bw=self.h2s1["bw"], delay=self.h2s1["delay"])

        self.addLink(s1, s2, bw=self.s1s2["bw"], delay=self.s1s2["delay"])
        self.addLink(h3, s2, bw=self.h3s2["bw"], delay=self.h3s2["delay"])
        self.addLink(h4, s2, bw=self.h4s2["bw"], delay=self.h4s2["delay"])

        self.addLink(s2, s3, bw=self.s2s3["bw"], delay=self.s2s3["delay"])
        self.addLink(h5, s3, bw=self.h5s3["bw"], delay=self.h5s3["delay"])
        self.addLink(h6, s3, bw=self.h6s3["bw"], delay=self.h6s3["delay"])


def mininet_cleanup():
    Cleanup.cleanup()
