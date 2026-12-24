"""Ephemeral, room-scoped 16 kHz mono PCM relay. Never checkpoint audio."""
import asyncio
import time
from aiohttp import web, WSMsgType


def handler(rooms, verify):
    channels = {}

    async def voice(request):
        ws = web.WebSocketResponse(heartbeat=15, max_msg_size=16384, compress=False)
        await ws.prepare(request)
        try:
            auth = await ws.receive_json(timeout=8)
            user = verify(auth.get("initData",""))
            rid = auth.get("room")
            room = rooms.get(rid)
            uid = user["id"] if user else None
        except (TimeoutError, asyncio.TimeoutError, ValueError, TypeError, AttributeError):
            await ws.close(code=1008)
            return ws

        def allowed(peer):
            return (room and rooms.get(rid) is room and room.get("status")=="playing"
                    and peer in room["players"] and not room["players"][peer].get("left"))

        if not allowed(uid):
            await ws.close(code=1008)
            return ws
        channel = channels.setdefault(rid,{})
        if uid in channel:
            await ws.close(code=1008)
            return ws
        channel[uid] = ws
        start = time.monotonic()
        sent = 0
        try:
            await ws.send_str("ready")
            while allowed(uid):
                try:
                    msg = await ws.receive(timeout=2)
                except asyncio.TimeoutError:
                    continue
                if msg.type != WSMsgType.BINARY or not allowed(uid):
                    break
                if time.monotonic()-start>=1:
                    start, sent = time.monotonic(),0
                sent += len(msg.data)
                if sent > 48000 or len(msg.data)!=4096:
                    break
                packet = uid.to_bytes(8,"little")+msg.data
                targets = [sock for pid,sock in channel.items() if pid!=uid and allowed(pid) and not sock.closed]
                if targets:
                    await asyncio.gather(*(asyncio.wait_for(sock.send_bytes(packet),.25) for sock in targets),return_exceptions=True)
        finally:
            channel.pop(uid,None)
            if not channel:
                channels.pop(rid,None)
            await ws.close()
        return ws
    return voice
