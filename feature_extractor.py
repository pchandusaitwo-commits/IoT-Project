from collections import defaultdict
from datetime import datetime


class FeatureExtractor:

    def __init__(self, window_size=5):

        self.window_size = window_size
        self.windows = defaultdict(list)
        self.known_destinations = defaultdict(set)
        self.window_start = None

    def update(self, packet):

        timestamp = datetime.fromisoformat(
            packet["timestamp"]
        ).timestamp()

        if self.window_start is None:
            self.window_start = timestamp

        results = []

        if timestamp - self.window_start >= self.window_size:
            results = self.extract_features()
            self.windows.clear()
            self.window_start = timestamp

        src = packet["source_ip"]
        dst = packet["destination_ip"]

        is_new = dst not in self.known_destinations[src]

        self.known_destinations[src].add(dst)

        self.windows[src].append({
            **packet,
            "is_new_destination": int(is_new)
        })

        return results

    def extract_features(self):

        results = []

        for ip, packets in self.windows.items():

            count = len(packets)

            if count == 0:
                continue

            total_bytes = sum(
                p["packet_size"] for p in packets
            )

            destinations = {
                p["destination_ip"] for p in packets
            }

            latest = packets[-1]

            features = {
                "packet_size": latest["packet_size"],
                "packets_per_second": count / self.window_size,
                "bytes_per_second": total_bytes / self.window_size,
                "unique_destinations": len(destinations),
                "failed_delivery_ratio": None,
                "mean_packet_size": total_bytes / count,
                "protocol_code": latest["protocol_code"],
                "is_new_destination": latest["is_new_destination"]
            }

            results.append({
                "device_ip": ip,
                "features": features
            })

        return results