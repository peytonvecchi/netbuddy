import argparse

def main():
    print("hello world")
    parser = build_argument_parser()
    args = parser.parse_args()
    print(args)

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
        help="Subnet to scan, e.g. 192.168.1.0/24"
    )
    return argument_parser


if __name__ == "__main__":
    main()