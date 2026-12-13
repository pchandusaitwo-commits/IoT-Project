from pydantic import BaseModel
from typing import Optional


class PacketData(BaseModel):
    timestamp: str
    source_ip: str
    destination_ip: str
    source_mac: Optional[str] = None
    destination_mac: Optional[str] = None
    packet_size: int
    protocol: str
    protocol_code: int


class IntrusionPrediction(BaseModel):
    device_ip: str
    prediction: int
    status: str
    probability: float
    features: dict


class NetworkStatistics(BaseModel):
    total_packets: int = 0
    total_bytes: int = 0
    active_devices: int = 0
    total_intrusions: int = 0
    packets_per_second: float = 0
    bytes_per_second: float = 0


class SecurityTestRequest(BaseModel):
    mode: str