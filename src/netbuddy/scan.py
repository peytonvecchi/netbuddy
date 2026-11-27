import paramiko

def scan(network, username, password):
    print("Scanning...")
    host_ips = list(network.hosts())
    for ip in host_ips:
        print(ip)