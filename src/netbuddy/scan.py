import paramiko
import socket
import pathlib
from platformdirs import user_config_dir
import yaml

def scan(network, username: str, password: str):
    devices = {}
    device_count = 1
    print("Scanning...")
    host_ips = list(network.hosts())
    for ip in host_ips:
        if test_ssh_reachability(str(ip)) == False:
            pass
        else:
            print(f"{ip} found on port 22")
            show_version_output = connect_to_network_device(str(ip), username, password).lower()
            type = get_device_type(show_version_output)
            devices[f"device{device_count}"] = {
                "device_type": type,
                "host": str(ip)
            }
            device_count += 1
    print(f"saving device scan")
    write_devices_to_yaml(devices)
    


def test_ssh_reachability(ip: str) -> bool:
    try:
        if socket.create_connection((ip, 22), timeout=0.1):
            return True
    except ConnectionRefusedError:
        print(f"{ip} found, but is not reachable on port 22")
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

def print_devices(dict_of_devices):
    for device in dict_of_devices:
        print(device)

def write_devices_to_yaml(dict_of_devices):
    device_yaml_file_path = "devices.yaml"
    yaml_directory_path = pathlib.Path(user_config_dir("netbuddy")) / device_yaml_file_path
    with open (yaml_directory_path, "w", encoding="utf-8") as file:
        yaml.safe_dump(dict_of_devices, file, default_flow_style=False)

# def load_username(self) -> None:
#     with open(self.yaml_file_path, "r", encoding="utf-8") as file:
#         data = yaml.safe_load(file)
#         if data == None or "username" not in data:
#             print("Credential data corrupted, please run `netbuddy set-credentials` to re-set credentials")
#             sys.exit(2)
#     self.username = data["username"]