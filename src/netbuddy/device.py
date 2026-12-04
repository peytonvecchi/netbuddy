class Device:
    def __init__(self, device_type, host):
        self.device_type=device_type
        self.host=host

    def __repr__(self):
        return f"Device: {self.device_type} @ {self.host}"