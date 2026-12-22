import logging
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import Database
from document_manager import DocumentManager
from websocket_manager import WebSocketManager

class RoomOut(BaseModel):
    room_id: str

def create_app(db_path=None):
    app = FastAPI(title="Realtime Collaboration Engine")
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
    documents = DocumentManager(Database(db_path))
    manager = WebSocketManager(documents)

    @app.post("/api/rooms", response_model=RoomOut)
    async def create_room():
        return RoomOut(room_id=documents.create_room())

    @app.get("/api/rooms/{room_id}", response_model=RoomOut)
    async def get_room(room_id: str):
        if not documents.valid(room_id):
            raise HTTPException(404, "Room not found")
        return RoomOut(room_id=room_id)

    @app.websocket("/ws/{room_id}")
    async def ws_endpoint(ws: WebSocket, room_id: str):
        await ws.accept()
        if not documents.valid(room_id):
            await ws.close(code=4404, reason="Room not found")
            return
        try:
            await manager.connect(room_id, ws)
            while True:
                await manager.handle(room_id, ws, await ws.receive_bytes())
        except WebSocketDisconnect:
            pass
        except Exception as exc:
            logging.warning("Closing bad client: %r", exc)
            try:
                await ws.close(code=1003)
            except Exception:
                pass
        finally:
            await manager.disconnect(room_id, ws)

    return app

app = create_app()
