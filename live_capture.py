import paramiko
from scapy.all import PcapReader, IP, Ether, TCP, UDP
from datetime import datetime
from getpass import getpass
from device_tracker import DeviceTracker
from feature_extractor import FeatureExtractor
from intrusion_detector import IntrusionDetector
import time

detector = IntrusionDetector()
extractor = FeatureExtractor(window_size=5)
tracker = DeviceTracker()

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


def process_packet(packet):

    if IP not in packet:
        return None

    protocol = "OTHER"

    if TCP in packet:
        protocol = "TCP"

        if 1883 in (packet[TCP].sport, packet[TCP].dport):
            protocol = "MQTT/TCP"

    elif UDP in packet:
        protocol = "UDP"

    elif packet[IP].proto == 1:
        protocol = "ICMP"

    return {
        "timestamp": datetime.fromtimestamp(
            float(packet.time)
        ).isoformat(),
        "source_ip": packet[IP].src,
        "destination_ip": packet[IP].dst,
        "source_mac": packet[Ether].src if Ether in packet else None,
        "destination_mac": packet[Ether].dst if Ether in packet else None,
        "packet_size": len(packet),
        "protocol": protocol,
        "protocol_code": packet[IP].proto
    }


def start_capture():
    
    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()

    try:
        ssh.connect(
            VM_IP,
            username=USERNAME,
            password=getpass("GNS3 VM password: ")
        )

        _, check, _ = ssh.exec_command(
            f"test -r '{PCAP_PATH}'"
        )

        if check.channel.recv_exit_status() != 0:
            print("Capture file not found or unreadable.")
            print("Start broker-link capture in GNS3.")
            return

        _, stdout, stderr = ssh.exec_command(
            f"tail -c +1 -f '{PCAP_PATH}'"
        )

        print("\nLive intrusion detection started\n")

        start_time = time.time()

        with PcapReader(stdout) as reader:

            for packet in reader:

                # Ignore previously captured packets
                if float(packet.time) < start_time:
                    continue

                data = process_packet(packet)

                if not data:
                    continue

                tracker.update(data)
                results = extractor.update(data)

                for result in results:

                    ip = result["device_ip"]
                    features = result["features"]

                    if ip == "10.0.0.100":
                        continue

                    prediction = detector.predict(
                        ip, features
                    )

                    name = DEVICE_NAMES.get(
                        ip, "Unknown Device"
                    )

                    print(
                        f"{name} ({ip}) | "
                        f"{prediction['status']} | "
                        f"Probability: "
                        f"{prediction['probability']}",
                        flush=True
                    )

                    if prediction["prediction"] == 1:
                        print(
                            f"WARNING: Intrusion detected "
                            f"from {ip}!",
                            flush=True
                        )

    except KeyboardInterrupt:
        print("\nCapture stopped")

    except Exception as error:
        print("Error:", error)

    finally:
        ssh.close()


if __name__ == "__main__":
    start_capture()
