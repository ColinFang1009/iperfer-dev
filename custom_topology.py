from mininet.link import TCLink
from mininet.net import Mininet
from mininet.topo import Topo


class CustomTopology(Topo):
    def __init__(self, **opts):
        super().__init__(**opts)

        """
        TODO: Build the custom topology required in Part 3 of README.org.

        What you need to do:
        1. Add the required hosts using the exact names from the assignment
           figure, for example:
               h1 = self.addHost("h1")
        2. Add the required switches using the exact names from the figure,
           for example:
               s1 = self.addSwitch("s1")
        3. Add the unconstrained host-to-switch links. These links do not need
           bandwidth or delay arguments.
        4. Add the constrained switch-to-switch links using TCLink parameters
           such as:
               self.addLink(s1, s2, bw=20, delay="50ms")

        Important details:
        - The grader expects exact host and switch names, including case.
        - The host links are unconstrained.
        - The inter-switch links are the ones with specific bandwidth and delay.
        - `assignment1_topology.py` shows the basic Mininet API style used in
          this course and is a good reference when filling this in.
        """
        # Create hosts
        host1 = self.addHost('h1')
        host2 = self.addHost('h2')
        # Create switch
        switch = self.addSwitch('s1')
        # Add links with 10Mbps bandwidth
        self.addLink(host1, switch, bw=10)
        self.addLink(host2, switch, bw=10)

        # raise NotImplementedError(
        #     "TODO: add hosts, switches, and links for the custom topology"
        # )


def get_mininet_instance():
    """
    Return a Mininet instance without starting the network.

    The grader imports this function directly, so keep the function name the
    same and return a Mininet object.

    Suggested pattern:
        topo = CustomTopology()
        return Mininet(
            topo=topo,
            link=TCLink,
            autoSetMacs=True,
            autoStaticArp=True,
        )

    Do not call net.start() here. The testing code will start the network.
    """
    topo = CustomTopology()
    net = Mininet(topo=topo, link=TCLink)

    return net
    # raise NotImplementedError("TODO: return a Mininet instance for this topology")

if __name__ == "__main__":
    net = get_mininet_instance()
    net.start()
    # invoke the CLI so that you can test your topology manually
    CLI(net)
