from mininet.net import Mininet
from mininet.cli import CLI
from mininet.topo import Topo
from mininet.link import TCLink

class TestTopo(Topo):
    def build(self):
        # Create hosts
        host1 = self.addHost('h1')
        host2 = self.addHost('h2')
        # Create switch
        switch = self.addSwitch('s1')
        # Add links with 10Mbps bandwidth
        self.addLink(host1, switch, bw=10)
        self.addLink(host2, switch, bw=10)

if __name__ == '__main__':
    topo = TestTopo()
    net = Mininet(topo=topo, link=TCLink)
    net.start()
    # Invoke the CLI
    CLI(net)
