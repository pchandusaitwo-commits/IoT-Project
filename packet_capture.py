import subprocess
import json

TSHARK_PATH = r"C:/Program Files/Wireshark/tshark.exe"

command = [
    TSHARK_PATH,
    "-r", "network_traffic.pcapng",
    "-Y", "ip",
    "-T", "fields",
    "-e", "frame.time_epoch",
    "-e", "ip.src",
    "-e", "ip.dst",
    "-e", "eth.src",
    "-e", "eth.dst",
    "-e", "frame.len",
    "-e", "_ws.col.Protocol"
]

result = subprocess.run(
    command,
    capture_output=True,
    text=True,
    check=True
)

for line in result.stdout.splitlines():

    fields = line.split("\t")

    if len(fields) != 7:
        continue

    packet = {
        "timestamp": float(fields[0]),
        "source_ip": fields[1],
        "destination_ip": fields[2],
        "source_mac": fields[3],
        "destination_mac": fields[4],
        "packet_size": int(fields[5]),
        "protocol": fields[6]
    }

    print(json.dumps(packet, indent=4))