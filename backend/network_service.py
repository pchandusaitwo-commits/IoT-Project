import asyncio
import threading
import time
import paramiko
from database.connections import init_db
from backend.investigation_service import investigation_service

from database.repository import (
    save_intrusion,
    get_intrusions,
    get_intrusion_count
)

from collections import deque, Counter
from datetime import datetime
from scapy.all import PcapReader

from device_tracker import DeviceTracker
from feature_extractor import FeatureExtractor
from intrusion_detector import IntrusionDetector
from live_capture import process_packet

from backend.websocket_manager import manager


VM_IP = "192.168.81.128"
USERNAME = "gns3"

PCAP_PATH = (
    "/opt/gns3/projects/"
    "a5a980e1-492a-4e83-9539-f1aa7998d9f0/"
    "project-files/captures/"
    "MQTT_Broker_v2-1_eth0_to_Switch1_Ethernet1.pcap"
)

DEVICE_NAMES = {
    "10.0.0.11": "Temperature Sensor",
    "10.0.0.12": "Humidity Sensor",
    "10.0.0.13": "Smart Light",
    "10.0.0.14": "Motion Sensor",
    "10.0.0.15": "Smart Camera",
    "10.0.0.100": "MQTT Broker",
    "10.0.0.200": "Security Test Device"
}


class NetworkService:

    def __init__(self):

        self.tracker = DeviceTracker()
        self.extractor = FeatureExtractor(window_size=5)
        self.detector = IntrusionDetector()

        self.packets = deque(maxlen=500)
        self.alerts = deque(maxlen=200)
        self.traffic_history = deque(maxlen=120)

        self.predictions = {}
        self.active_intrusion_devices = set()
        self.last_packet_received = {}
        self.inactivity_timeout = 15
        self.protocol_counts = Counter()

        self.total_packets = 0
        self.total_bytes = 0
        self.total_intrusions = 0

        self.packets_per_second = 0
        self.bytes_per_second = 0

        self.running = False
        self.connected = False
        self.error = None

        self.ssh = None
        self.thread = None
        self.lock = threading.RLock()

        self.previous_packets = 0
        self.previous_bytes = 0
        self.last_sample = time.monotonic()

    def load_intrusion_history(self):

        init_db()

        with self.lock:

            historical_alerts = get_intrusions(limit=200)

            self.alerts.clear()

            self.alerts.extend(
                reversed(historical_alerts)
            )

            self.total_intrusions = get_intrusion_count()

            print(
                f"Loaded {self.total_intrusions} "
                "historical intrusion events"
            )

    def start(self, password):

        if self.thread and self.thread.is_alive():
            return

        self.load_intrusion_history()

        self.running = True
        self.error = None

        self.thread = threading.Thread(
            target=self.capture,
            args=(password,),
            daemon=True
        )

        self.thread.start()

    def capture(self, password):

        ssh = paramiko.SSHClient()
        ssh.load_system_host_keys()

        try:

            ssh.connect(
                VM_IP,
                username=USERNAME,
                password=password,
                timeout=10
            )

            self.ssh = ssh

            _, check, _ = ssh.exec_command(
                f"test -r '{PCAP_PATH}'"
            )

            if check.channel.recv_exit_status() != 0:
                raise RuntimeError(
                    "GNS3 capture file is unavailable"
                )

            _, clock, _ = ssh.exec_command("date +%s.%N")
            start_time = float(clock.read().decode().strip())

            _, stdout, _ = ssh.exec_command(
            f"tail -c +1 -f '{PCAP_PATH}'"
            )


            self.connected = True

            print("Connected to GNS3 packet capture")

            with PcapReader(stdout) as reader:

                for packet in reader:

                    if not self.running:
                        break

                    
                    if float(packet.time) < start_time:
                        continue
                    data = process_packet(packet)

                    if data:
                        self.handle_packet(data)

        except Exception as error:

            if self.running:
                self.error = str(error)
                print("Capture error:", error)

        finally:

            self.running = False
            self.connected = False
            ssh.close()
            self.ssh = None

    def handle_packet(self, packet):

        with self.lock:

            now = time.monotonic()

            # Close intrusion sessions for inactive devices
            for ip in list(self.active_intrusion_devices):

                last_seen = self.last_packet_received.get(ip)

                if (
                    last_seen is None
                    or now - last_seen > self.inactivity_timeout
                ):
                    self.active_intrusion_devices.discard(ip)

            # Update device activity
            self.last_packet_received[packet["source_ip"]] = now
            self.last_packet_received[packet["destination_ip"]] = now

            # Update network statistics
            self.total_packets += 1
            self.total_bytes += packet["packet_size"]

            packet["packet_id"] = self.total_packets

            self.protocol_counts[packet["protocol"]] += 1

            self.packets.append(packet)

            self.tracker.update(packet)

            # Extract traffic features
            results = self.extractor.update(packet)

            for result in results:

                ip = result["device_ip"]

                # Exclude MQTT broker from ML evaluation
                if ip == "10.0.0.100":
                    continue

                prediction = self.detector.predict(
                    ip,
                    result["features"]
                )

                prediction["device_name"] = DEVICE_NAMES.get(
                    ip,
                    "Unknown Device"
                )

                prediction["timestamp"] = packet["timestamp"]

                self.predictions[ip] = prediction

                # Intrusion detected
                if prediction["prediction"] == 1:

                    if ip not in self.active_intrusion_devices:

                        try:

                            saved_event = save_intrusion(prediction)

                        except Exception as error:

                            print(f"Failed to save intrusion: {error}")

                        else:

                            self.active_intrusion_devices.add(ip)

                            self.total_intrusions += 1

                            self.alerts.append(saved_event)

                            # Submit event for background investigation
                            investigation_service.submit(
                                saved_event["id"]
                            )

                            print(
                                f"New intrusion detected: {ip} | "
                                f"Event ID: {saved_event['id']}"
                            )

                else:

                    self.active_intrusion_devices.discard(ip)

    def sample_traffic(self):

        with self.lock:

            now = time.monotonic()
            elapsed = now - self.last_sample

            if elapsed <= 0:
                return

            self.packets_per_second = round(
                (self.total_packets - self.previous_packets)
                / elapsed,
                2
            )

            self.bytes_per_second = round(
                (self.total_bytes - self.previous_bytes)
                / elapsed,
                2
            )

            self.traffic_history.append({
                "timestamp": datetime.now().isoformat(),
                "packets_per_second": self.packets_per_second,
                "bytes_per_second": self.bytes_per_second
            })

            self.previous_packets = self.total_packets
            self.previous_bytes = self.total_bytes
            self.last_sample = now

    def get_devices(self):

        with self.lock:

            devices = {
                device["ip"]: device
                for device in self.tracker.get_devices()
            }

            all_ips = list(dict.fromkeys(
                list(DEVICE_NAMES) + list(devices)
            ))

            results = []

            for ip in all_ips:

                device = devices.get(ip, {
                    "ip": ip,
                    "mac": None,
                    "packets_sent": 0,
                    "packets_received": 0,
                    "bytes_sent": 0,
                    "bytes_received": 0,
                    "unique_destinations": 0,
                    "first_seen": None,
                    "last_seen": None
                })

                device["name"] = DEVICE_NAMES.get(
                    ip, "Unknown Device"
                )

                prediction = self.predictions.get(ip)

                device["status"] = (
                    prediction["status"]
                    if prediction
                    else "NOT EVALUATED"
                )

                device["probability"] = (
                    prediction["probability"]
                    if prediction
                    else None
                )

                device["features"] = (
                    prediction["features"]
                    if prediction
                    else {}
                )

                last_received = self.last_packet_received.get(ip)

                device["active"] = (
                    last_received is not None
                    and time.monotonic() - last_received
                    <= self.inactivity_timeout
                )

                results.append(device)

            return results

    def get_statistics(self):

        with self.lock:

            devices = self.get_devices()

            return {
                "total_packets": self.total_packets,
                "total_bytes": self.total_bytes,
                "total_devices": len(devices),
                "discovered_devices": len(
                    self.tracker.devices
                ),
                "active_devices": sum(
                    d["active"] for d in devices
                ),
                "total_intrusions": self.total_intrusions,
                "normal_devices": sum(
                    d["status"] == "NORMAL"
                    for d in devices
                ),
                "abnormal_devices": sum(
                    d["status"] == "INTRUSION"
                    for d in devices
                ),
                "packets_per_second": self.packets_per_second,
                "bytes_per_second": self.bytes_per_second,
                "protocol_counts": dict(self.protocol_counts),
                "connected": self.connected,
                "error": self.error
            }

    def get_snapshot(self):

        with self.lock:

            return {
                "type": "network_update",
                "statistics": self.get_statistics(),
                "devices": self.get_devices(),
                "packets": list(self.packets)[-100:],
                "alerts": list(self.alerts),
                "traffic_history": list(
                    self.traffic_history
                )
            }

    async def broadcast_updates(self):
        while True:

            self.sample_traffic()

            snapshot = self.get_snapshot()

            historical_alerts = await asyncio.to_thread(
                get_intrusions,
                200
            )

            snapshot["alerts"] = list(
                reversed(historical_alerts)
            )

            await manager.broadcast(snapshot)

            await asyncio.sleep(1)

    def stop(self):

        self.running = False

        if self.ssh:
            self.ssh.close()

        if self.thread:
            self.thread.join(timeout=3)


network_service = NetworkService()