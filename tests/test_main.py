import ipaddress

from netbuddy.main import build_argument_parser

def test_scan_converts_subnet():
    args = build_argument_parser().parse_args(["scan", "192.168.1.0/24"])
    assert args.subnet == ipaddress.ip_network("192.168.1.0/24")

