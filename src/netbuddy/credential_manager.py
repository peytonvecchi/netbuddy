import getpass
import keyring
import pathlib
import sys
import yaml
from platformdirs import user_config_dir

class CredentialManager:

    def __init__(self):
        self.service = "netbuddy"
        self.yaml_file_name = "credential_username.yaml"
        self.yaml_directory_path = pathlib.Path(user_config_dir(self.service))
        self.yaml_file_path = self.yaml_directory_path / self.yaml_file_name
        self.username = ""
        self.password = ""

    def check_credentials(self, command: str) -> None:
        try:
            self.load_username()
            self.load_password()
        except FileNotFoundError:
            if command != "set-credentials":
                print("You currently have no credentials set to SSH into your network devices. Run `netbuddy set-credentials` to set your credentials.")
                sys.exit(1)
        except Exception as e:
            print(f"check_credentials() error: {e}")

    def set_credentials(self) -> None:
        if self.password != "":
            print("Deleting prior credentials...")
            self.delete_credentials()
        username = input("please enter the username you use to SSH to your devices: ")
        password = getpass.getpass(prompt=f"please enter your password for {username}: ")
        self.username = username
        keyring.set_password(self.service, username, password)
        self.write_username_to_yaml()
        print(f"credentials set for {self.username}")

    def write_username_to_yaml(self) -> None:
        data = {"username": self.username}
        self.yaml_file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.yaml_file_path, "w", encoding="utf-8") as file:
            yaml.safe_dump(data, file, default_flow_style=False, sort_keys=False)

    def load_username(self) -> None:
        with open(self.yaml_file_path, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
            if data == None or "username" not in data:
                print("Credential data corrupted, please run `netbuddy set-credentials` to re-set credentials")
                sys.exit(2)
        self.username = data["username"]

    def get_credential_status(self) -> None:
        print(f"credential username and password set for: {self.username}\n", end="")

    def get_credential_info(self) -> None:
        user_input = input("WARNING: This will display your credential username and password in plaintext in the terminal. Would you like to continue? (y/N) ").lower()
        if user_input == "y" or user_input == "ye" or user_input == "yes":
            print(f"username: {self.username}\npassword: {self.password}")
        else:
            sys.exit(0)

    def load_password(self) -> None:
       self.password = keyring.get_password(self.service, self.username)

    def delete_credentials(self) -> None:
        keyring.delete_password(self.service, self.username)
        self.yaml_file_path.unlink()
        print(f"Credentials deleted for {self.username}")
