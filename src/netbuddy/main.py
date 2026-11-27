import argparse
from netbuddy import credential_manager
import ipaddress
from netbuddy import scan

def main():
    parser = build_argument_parser()
    args = parser.parse_args()
    cred_man = credential_manager.CredentialManager()
    cred_man.check_credentials(args.command)
    match args.command:
        case "scan":
            scan.scan(args.subnet, cred_man.username, cred_man.password)
        case "set-credentials":
            cred_man.set_credentials()
        case "delete-credentials":
            cred_man.delete_credentials()
        case "credential-status":
            cred_man.get_credential_status()
        case "credential-info":
            cred_man.get_credential_info()
            

def build_argument_parser() -> argparse.ArgumentParser:
    argument_parser = argparse.ArgumentParser(
        prog="netbuddy",
        description="Network device scanner."
    )
    subparsers = argument_parser.add_subparsers(
        dest="command", 
        required=True
    )
    scan = subparsers.add_parser(
        "scan", 
        help="Scan a subnet for devices."
    )
    scan.add_argument(
        "subnet",
        type=ipaddress.ip_network, 
        help="Subnet to scan, e.g. 192.168.1.0/24"
    )
    subparsers.add_parser(
        "set-credentials",
        help="Sets SSH credentials that will be used to log in to network devices"
    )
    subparsers.add_parser(
        "delete-credentials",
        help="Deletes SSH credentials"
    )
    subparsers.add_parser(
        "credential-status",
        help="Returns current credential status for the set username"
    )
    subparsers.add_parser(
        "credential-info",
        help="Returns current username and password"
    )
    return argument_parser

if __name__ == "__main__":
    main()