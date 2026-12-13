import os
import asyncio

from contextlib import asynccontextmanager, suppress
from dotenv import load_dotenv

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.network_service import network_service
from backend.websocket_manager import manager
from fastapi import HTTPException

from backend.investigation_service import investigation_service

from database.repository import get_intrusion_by_id

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):

    password = os.getenv("GNS3_PASSWORD")

    if not password:
        raise RuntimeError(
            "GNS3_PASSWORD is missing from .env"
        )

    # Start investigation worker
    investigation_service.start()

    # Start live network capture
    network_service.start(password)

    # Start WebSocket broadcasting
    broadcast_task = asyncio.create_task(
        network_service.broadcast_updates()
    )

    try:
        yield

    finally:

        # Stop WebSocket broadcasting
        broadcast_task.cancel()

        with suppress(asyncio.CancelledError):
            await broadcast_task

        # Stop network capture
        await asyncio.to_thread(
            network_service.stop
        )

        # Stop investigation worker
        await asyncio.to_thread(
            investigation_service.stop
        )


app = FastAPI(
    title="IoTGuard IDS",
    description="Real-time IoT Network Monitoring",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/health")
async def health():

    return {
        "status": "running",
        "capture_connected": network_service.connected,
        "error": network_service.error
    }

@app.get("/investigations/{event_id}")
async def get_investigation(event_id: int):

    event = await asyncio.to_thread(
        get_intrusion_by_id,
        event_id
    )

    if event is None:

        raise HTTPException(
            status_code=404,
            detail="Intrusion event not found"
        )

    return event

@app.get("/devices")
async def get_devices():

    return network_service.get_devices()


@app.get("/statistics")
async def get_statistics():

    return network_service.get_statistics()


@app.get("/packets")
async def get_packets():

    return network_service.get_snapshot()["packets"]


@app.get("/alerts")
async def get_alerts():

    return network_service.get_snapshot()["alerts"]


@app.get("/traffic")
async def get_traffic():

    return network_service.get_snapshot()["traffic_history"]


@app.get("/network")
async def get_network():

    return network_service.get_snapshot()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await manager.connect(websocket)

    try:

        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    finally:
        manager.disconnect(websocket)