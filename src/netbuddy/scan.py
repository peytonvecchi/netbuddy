import paramiko
import socket

def scan(network, username: str, password: str):
    print("Scanning...")
    host_ips = list(network.hosts())
    for ip in host_ips:
        if test_ssh_reachability(str(ip)) == False:
            pass
        else:
            show_version_output = connect_to_network_device(str(ip), username, password)
            print(show_version_output)
            if "cisco" in show_version_output.lower():
                print(f"{ip} is a CISCO DEVICE")


def test_ssh_reachability(ip: str) -> bool:
    try:
        if socket.create_connection((ip, 22), timeout=0.02):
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
            timeout=10
        )
        stdin, stdout, stderr = client.exec_command("show version")
        output = stdout.read().decode("utf-8")
        return output
    finally:
        client.close()