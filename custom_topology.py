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
        h1 = self.addHost('h1')
        h2 = self.addHost('h2')
        h3 = self.addHost('h3')
        h4 = self.addHost('h4')
        h5 = self.addHost('h5')
        h6 = self.addHost('h6')
        h7 = self.addHost('h7')
        h8 = self.addHost('h8')
        h9 = self.addHost('h9')
        h10 = self.addHost('h10')

        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        s3 = self.addSwitch('s3')
        s4 = self.addSwitch('s4')
        s5 = self.addSwitch('s5')

        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s2)
        self.addLink(h4, s2)
        self.addLink(h5, s3)
        self.addLink(h6, s3)
        self.addLink(h7, s4)
        self.addLink(h8, s4)
        self.addLink(h9, s5)
        self.addLink(h10, s5)


        self.addLink(s1, s4, bw=20, delay='100ms') # L1
        self.addLink(s2, s5, bw=40, delay='120ms') # L2
        self.addLink(s1, s3, bw=30, delay='160ms') # L3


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
    net = Mininet(topo=topo, link=TCLink, autoSetMacs=True,
            autoStaticArp=True)

    return net

    # raise NotImplementedError("TODO: return a Mininet instance for this topology")