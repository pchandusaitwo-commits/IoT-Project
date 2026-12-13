from database.connections import init_db, SessionLocal
from database.models import Device


DEVICES = [

    {
        "ip_address": "10.0.0.11",
        "device_name": "Temperature Sensor",
        "device_type": "Environmental Sensor",
        "description": "Measures and publishes temperature readings.",
        "expected_behavior": (
            "Publishes temperature telemetry approximately "
            "every 2 seconds to the MQTT broker."
        ),
        "authorized_destinations": ["10.0.0.100"],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "MEDIUM",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "False temperature readings",
            "Unauthorized communication",
            "Abnormal traffic generation"
        ]
    },

    {
        "ip_address": "10.0.0.12",
        "device_name": "Humidity Sensor",
        "device_type": "Environmental Sensor",
        "description": "Measures and publishes humidity readings.",
        "expected_behavior": (
            "Publishes humidity telemetry approximately "
            "every 3 seconds to the MQTT broker."
        ),
        "authorized_destinations": ["10.0.0.100"],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "MEDIUM",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "False humidity readings",
            "Telemetry manipulation",
            "Abnormal traffic generation"
        ]
    },

    {
        "ip_address": "10.0.0.13",
        "device_name": "Smart Light",
        "device_type": "Smart Actuator",
        "description": "Represents a connected smart lighting device.",
        "expected_behavior": (
            "Publishes lighting status approximately "
            "every 5 seconds to the MQTT broker."
        ),
        "authorized_destinations": ["10.0.0.100"],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "LOW",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "Unauthorized device control",
            "Device compromise",
            "Abnormal communication"
        ]
    },

    {
        "ip_address": "10.0.0.14",
        "device_name": "Motion Sensor",
        "device_type": "Security Sensor",
        "description": "Publishes simulated motion detection events.",
        "expected_behavior": (
            "Publishes motion telemetry approximately "
            "every 4 seconds to the MQTT broker."
        ),
        "authorized_destinations": ["10.0.0.100"],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "HIGH",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "False motion events",
            "Suppression of security events",
            "Unauthorized communication"
        ]
    },

    {
        "ip_address": "10.0.0.15",
        "device_name": "Smart Camera",
        "device_type": "Surveillance Device",
        "description": (
            "Emulated camera that publishes device telemetry. "
            "Does not transmit actual video."
        ),
        "expected_behavior": (
            "Publishes camera telemetry approximately "
            "every second to the MQTT broker."
        ),
        "authorized_destinations": ["10.0.0.100"],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "HIGH",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "Unauthorized access",
            "Device compromise",
            "Abnormal data transfer"
        ]
    },

    {
        "ip_address": "10.0.0.100",
        "device_name": "MQTT Broker",
        "device_type": "Communication Server",
        "description": "Central MQTT communication server.",
        "expected_behavior": (
            "Receives MQTT telemetry and handles "
            "communication with registered IoT devices."
        ),
        "authorized_destinations": [
            "10.0.0.11",
            "10.0.0.12",
            "10.0.0.13",
            "10.0.0.14",
            "10.0.0.15",
            "10.0.0.200"
        ],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "CRITICAL",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "Service unavailability",
            "Unauthorized MQTT connections",
            "Message manipulation",
            "Resource exhaustion"
        ]
    },

    {
        "ip_address": "10.0.0.200",
        "device_name": "Security Test Device",
        "device_type": "Security Testing Endpoint",
        "description": (
            "Authorized endpoint for controlled network "
            "security testing within the isolated lab."
        ),
        "expected_behavior": (
            "Normally publishes baseline MQTT telemetry "
            "approximately every 2 seconds. May remain "
            "inactive between authorized security tests."
        ),
        "authorized_destinations": ["10.0.0.100"],
        "authorized_protocols": ["MQTT/TCP"],
        "criticality": "LOW",
        "location": "GNS3 IoT Lab",
        "security_risks": [
            "Abnormal traffic rate",
            "Abnormal payload volume",
            "Excessive resource consumption"
        ]
    }
]


def seed_devices():

    init_db()

    with SessionLocal.begin() as session:

        for device_data in DEVICES:

            session.merge(
                Device(**device_data)
            )

    print(f"{len(DEVICES)} devices registered successfully")


if __name__ == "__main__":

    seed_devices()