# importing the models module from the netaudit package.
# For Python to find netaudit.models, three things have to be true:
# 1. src/ is on sys.path. The .pth file that pip install -e wrote adds it a startup
# 2. netaudit is a package. The __init__.py in src/netaudit/ marks it as one.
# 3. models.py exists in that folder. Python looks for models.py there and runs it, which defines Device
# I never reinstalled the netaudit package after creating the models.py module. The .pth makes the whole src/ folder searchabe, so any new file inside the package
# is found automatically.  
from netaudit.models import Device
from pydantic import ValidationError
import pytest

def test_port_defaults_to_22():
    device = Device(name="r1", host="10.0.0.1", device_type="cisco_ios")
    assert device.port == 22


"""
ValidationError is an exception class, the kind of object Python raises when something goes wrong, like ValueError or KeyError. Pydantic raises it when data doesn't match a model's fields.
Its message names each bad field and what was wrong with it.
Why it comes from pydantic: Pydantic does the validating, so it defines and raises its own error type.
the line 'from pydantic import ValidationError' pulls the class out of Pydantic into your test file, so your code can use it like any of its own names.
Our test uses it to say 'this call should fail with Pydantic's validation error.'
"""
def test_invalid_port_is_rejected():
    with pytest.raises(ValidationError):
        Device(name="r1", host="10.0.0.1", device_type="cisco_ios", port="abc")