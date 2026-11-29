import paramiko
import socket

def scan(network, username: str, password: str):
    print("Scanning...")
    host_ips = list(network.hosts())
    for ip in host_ips:
        if test_ssh_reachability(str(ip)) == False:
            pass
        else:
            show_version_output = connect_to_network_device(str(ip), username, password).lower()
            device_type = get_device_type(show_version_output)
            print(f"{ip}: {device_type}")


def test_ssh_reachability(ip: str) -> bool:
    try:
        if socket.create_connection((ip, 22), timeout=0.05):
            return True
    except ConnectionRefusedError:
        print(f"{ip} is not reachable on port 22")
    except TimeoutError:
        print(f"{ip} timed out")
    except Exception as e:
        print(f"test_ssh_reachability() error: {e}")
    return False

def connect_to_network_device(ip, username, password):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            hostname=ip,
            port=22,
            username=username,
            password=password,
        )
        _, stdout, _ = client.exec_command("show version")
        output = stdout.read().decode("utf-8")
        return output
    finally:
        client.close()

def get_device_type(show_version_output: str) -> str:
    split_show_version_output = show_version_output.split()
    cisco_ios = ["ios", "ios-xe", "iosxe"]
    cisco_nxos = ["nx-os", "nxos"]
    if "cisco" in split_show_version_output:
        for version in cisco_ios:
            if version in split_show_version_output:
                return "cisco_ios"
        for version in cisco_nxos:
            if version in split_show_version_output:
                return "cisco_nxos"
    else:
        return "unknown"