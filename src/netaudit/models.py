# pydantic is a library that checks data gainst the types you declare. BaseModel is its base class. When you create a Device, BaseModel runs these steps:
# 1. Validates: each value must match its type and required fields must be present
# 2. Converts when safe: "22" becomes the integer 22
# 3. Reports clearly: a bad value raises a ValidationError naming the field and the problem
# Why we're doing this: 
# 1. Shared vocabulary: every module (collector, storage, reporting) will pass Device objects around, so they all agree what a device is
# 2. Early failure: inventory will come from a YAML file edited by hand, and typos are likely. Validation catches them when the file loads, not in the middle of a SSH connection
# 3. No secrets in the Model: credentials aren't a field, so a password can't leak into a log or a saved file through a Device.
from pydantic import BaseModel

# This Device class will inherit everything from the BaseModel class from pydantic. I only have to write the fields, and the validation, conversion, and error reporting come from BaseModel.
# Device is child class, BaseModel is parent class. This is inheritance. 
class Device(BaseModel):
    name: str
    host: str
    port: int = 22
    device_type: str