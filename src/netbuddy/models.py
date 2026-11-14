from pydantic import BaseModel

class Device(BaseModel):
    name: str
    host: str
    port: int = 22
    device_type: str