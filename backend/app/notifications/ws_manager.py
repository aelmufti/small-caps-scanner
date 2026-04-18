"""WebSocket connection manager for real-time in-app notifications."""

import logging
from typing import Any
from fastapi import WebSocket
from fastapi.websockets import WebSocketDisconnect

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Active: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Active: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Broadcast a JSON message to all connected clients."""
        dead: list[WebSocket] = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Failed to send to WebSocket client: {e}")
                dead.append(connection)
        for d in dead:
            self.disconnect(d)

    async def send_notification(
        self,
        notification_type: str,
        title: str,
        message: str,
        ticker: str | None = None,
        data: dict | None = None,
    ):
        payload: dict[str, Any] = {
            "type": notification_type,
            "title": title,
            "message": message,
        }
        if ticker:
            payload["ticker"] = ticker
        if data:
            payload["data"] = data
        await self.broadcast(payload)


# Global singleton used across the app
manager = ConnectionManager()
