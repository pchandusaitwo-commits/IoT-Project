from datetime import datetime

from sqlalchemy import select, func

from database.connections import SessionLocal
from database.models import IntrusionEvent
from database.models import IntrusionEvent, Device


def serialize_event(event):

    return {
        "id": event.id,
        "device_ip": event.device_ip,
        "device_name": event.device_name,
        "timestamp": event.timestamp.isoformat(),
        "probability": event.probability,
        "prediction": 1,
        "status": "INTRUSION",
        "features": event.features,
        "investigation_status": event.investigation_status,
        "investigation_report": event.investigation_report
    }


def save_intrusion(prediction: dict):

    with SessionLocal.begin() as session:

        event = IntrusionEvent(
            device_ip=prediction["device_ip"],
            device_name=prediction["device_name"],
            timestamp=datetime.fromisoformat(
                prediction["timestamp"]
            ),
            probability=prediction["probability"],
            features=prediction["features"],
            investigation_status="pending"
        )

        session.add(event)
        session.flush()

        return serialize_event(event)


def get_intrusions(limit: int = 200):

    with SessionLocal() as session:

        statement = (
            select(IntrusionEvent)
            .order_by(IntrusionEvent.id.desc())
            .limit(limit)
        )

        events = session.scalars(statement).all()

        return [
            serialize_event(event)
            for event in events
        ]


def get_intrusion_by_id(event_id: int):

    with SessionLocal() as session:

        event = session.get(IntrusionEvent, event_id)

        if event is None:
            return None

        return serialize_event(event)


def get_intrusion_count():

    with SessionLocal() as session:

        statement = select(
            func.count(IntrusionEvent.id)
        )

        return session.scalar(statement) or 0


def update_investigation(
    event_id: int,
    status: str,
    report: dict | None = None
):

    with SessionLocal.begin() as session:

        event = session.get(IntrusionEvent, event_id)

        if event is None:
            return False

        event.investigation_status = status

        if report is not None:
            event.investigation_report = report

        return True


def serialize_device(device):

    return {
        "ip_address": device.ip_address,
        "device_name": device.device_name,
        "device_type": device.device_type,
        "description": device.description,
        "expected_behavior": device.expected_behavior,
        "authorized_destinations": device.authorized_destinations,
        "authorized_protocols": device.authorized_protocols,
        "criticality": device.criticality,
        "location": device.location,
        "security_risks": device.security_risks
    }


def get_device_by_ip(ip_address: str):

    with SessionLocal() as session:

        device = session.get(Device, ip_address)

        if device is None:
            return None

        return serialize_device(device)


def get_all_devices():

    with SessionLocal() as session:

        statement = select(Device)

        devices = session.scalars(statement).all()

        return [
            serialize_device(device)
            for device in devices
        ]