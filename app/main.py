from fastapi import WebSocket, FastAPI
from app.tools.watch_inbox import watch_inbox
from app.tools.send_message import send_message
from app.mcp import mcp
from typing import List, Dict, Any
from app.config.logging import get_logger

logger = get_logger(__name__)

mcp_app = mcp.http_app(path="/mcp")

app = FastAPI(
    title="WhatsApp Automation MCP Server", version="1.0.0", lifespan=mcp_app.lifespan
)


@app.get("/")
async def root():
    return {"message": "WhatsApp Automation MCP Server"}


@app.get("/health")
async def health():
    return {"status": "ok", "message": "WhatsApp Automation MCP Server is running"}


# Global WebSocket clients for real-time message broadcasting
websocket_clients: List = []


@app.websocket("/events")
async def websocket_events(websocket: WebSocket):
    """WebSocket endpoint for real-time WhatsApp message updates"""
    await websocket.accept()
    websocket_clients.append(websocket)

    try:
        logger.info(
            f"WebSocket client connected: {len(websocket_clients)} total clients"
        )

        # Keep connection alive
        while True:
            try:
                # Wait for client messages or ping
                await websocket.receive_text()
            except Exception:
                break

    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        # Clean up disconnected client
        if websocket in websocket_clients:
            websocket_clients.remove(websocket)
        logger.info(
            f"WebSocket client disconnected: {len(websocket_clients)} remaining clients"
        )


async def broadcast_message(message_data: dict):
    """Broadcast message to all connected WebSocket clients"""
    if not websocket_clients:
        return

    disconnected_clients = []

    for client in websocket_clients:
        try:
            await client.send_json(message_data)
        except Exception as e:
            logger.warning(f"Failed to send to WebSocket client: {e}")
            disconnected_clients.append(client)

    # Remove disconnected clients
    for client in disconnected_clients:
        if client in websocket_clients:
            websocket_clients.remove(client)


# Message handler for inbox watching
async def on_new_message(message_data: dict):
    """Handle new WhatsApp messages and broadcast to clients"""
    try:
        await broadcast_message(
            {
                "type": "new_message",
                "data": message_data,
                "timestamp": message_data.get("timestamp"),
            }
        )
        logger.info(f"Broadcasted message to {len(websocket_clients)} clients")
    except Exception as e:
        logger.error(f"Error broadcasting message: {e}")


# Start inbox monitoring asynchronously
async def start_inbox_monitoring():
    """Initialize WhatsApp inbox monitoring"""
    try:
        result = await watch_inbox(on_new_message)
        if result.get("success"):
            logger.info("WhatsApp inbox monitoring started")
        else:
            logger.error(f"Failed to start inbox monitoring: {result.get('message')}")
    except Exception as e:
        logger.error(f"Failed to start inbox monitoring: {e}")


# Mount the MCP app
app.mount("/api", mcp_app)
