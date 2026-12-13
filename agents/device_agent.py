import asyncio

from agents.state import InvestigationState

from database.repository import get_device_by_ip


async def device_information_node(
    state: InvestigationState
):

    intrusion = state["intrusion_event"]

    device_ip = intrusion["device_ip"]

    device = await asyncio.to_thread(
        get_device_by_ip,
        device_ip
    )

    if device is None:

        device = {
            "ip_address": device_ip,
            "device_name": "Unknown Device",
            "registered": False
        }

    else:

        device["registered"] = True

    return {
        "device_information": device
    }