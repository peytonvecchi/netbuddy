from netbuddy.device import Device

def test_device_class():
    device_type = "cisco_ios"
    host = "192.168.0.1"
    device = Device(device_type=device_type, host=host)
    assert device.device_type == "cisco_ios"
    assert device.host == "192.168.0.1"