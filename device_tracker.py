class DeviceTracker:

    def __init__(self):
        self.devices = {}

    def register_device(self, ip, mac, timestamp):

        if ip not in self.devices:
            self.devices[ip] = {
                "ip": ip,
                "mac": mac,
                "packets_sent": 0,
                "packets_received": 0,
                "bytes_sent": 0,
                "bytes_received": 0,
                "unique_destinations": set(),
                "first_seen": timestamp,
                "last_seen": timestamp
            }

        self.devices[ip]["last_seen"] = timestamp

    def update(self, packet):

        src = packet["source_ip"]
        dst = packet["destination_ip"]
        size = packet["packet_size"]
        timestamp = packet["timestamp"]

        self.register_device(
            src, packet["source_mac"], timestamp
        )

        self.register_device(
            dst, packet["destination_mac"], timestamp
        )

        self.devices[src]["packets_sent"] += 1
        self.devices[src]["bytes_sent"] += size
        self.devices[src]["unique_destinations"].add(dst)

        self.devices[dst]["packets_received"] += 1
        self.devices[dst]["bytes_received"] += size

    def get_devices(self):

        return [
            {
                **device,
                "unique_destinations": len(
                    device["unique_destinations"]
                )
            }
            for device in self.devices.values()
        ]