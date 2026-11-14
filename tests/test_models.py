from netbuddy.models import Device
from pydantic import ValidationError
import pytest

def test_port_defaults_to_22():
    device = Device(name="r1", host="10.0.0.1", device_type="cisco_ios")
    assert device.port == 22

def test_invalid_port_is_rejected():
    with pytest.raises(ValidationError):
        Device(name="r1", host="10.0.0.1", device_type="cisco_ios", port="abc")