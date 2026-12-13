from database.repository import (
    get_device_by_ip,
    get_all_devices
)

import json


devices = get_all_devices()

print("Registered devices:", len(devices))


device = get_device_by_ip("10.0.0.11")

print(json.dumps(device, indent=4))