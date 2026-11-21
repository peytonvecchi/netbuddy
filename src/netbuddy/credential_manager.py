import getpass
import keyring
import pathlib
import yaml

class CredentialManager:

    def __init__(self):
        self.service = "netbuddy"
        self.yaml_file_name = "username.yaml"
        self.yaml_file_path = pathlib.Path(f"src/{self.service}/data/{self.yaml_file_name}")
        self.username = ""

    def check_credentials(self) -> None:
        if not self.yaml_file_path.is_file():
            self.set_credentials()
        else:
            self.load_username_from_yaml()

    def set_credentials(self) -> None:
        username = input("please enter the username you use to SSH to your devices: ")
        password = getpass.getpass(prompt=f"please enter your password for {username}: ")
        self.username = username
        keyring.set_password(self.service, username, password)
        self.write_username_to_yaml()
        print("credentials set")

    def write_username_to_yaml(self) -> None:
        data = {"username": self.username}
        self.yaml_file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.yaml_file_path, "w", encoding="utf-8") as file:
            yaml.safe_dump(data, file, default_flow_style=False, sort_keys=False)

    def load_username_from_yaml(self) -> None:
        with open(self.yaml_file_path, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
        self.username = data["username"]

    def get_password(self) -> str:
       return keyring.get_password(self.service, self.username)

    def delete_credentials(self) -> None:
        keyring.delete_password(self.service, self.username)
        self.yaml_file_path.unlink()
        self.username = ""
        print("credentials deleted")
