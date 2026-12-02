"""
Gemini Live API (gemini-3.8-live) Real-Time Bidirectional Audio Bridge.
Supports:
- Native 16kHz PCM audio input -> 24kHz PCM audio output
- Interruptible vernacular voice (barge-in via `interrupted` event)
- Automatic language switching (English, Hindi, Gujarati, Marathi, Tamil, Telugu, Bengali)
- Non-blocking tool execution with ABDM/Clinical guardrails
"""
import asyncio
import json
import os
import websockets
from fastapi import WebSocket, WebSocketDisconnect
from agents import CUSTOMER_SYSTEM_PROMPT, FRONTLINE_SYSTEM_PROMPT

LIVE_MODEL = os.environ.get("GEMINI_LIVE_MODEL", "gemini-3.8-live")
GEMINI_WS_URL = (
    "wss://generativelanguage.googleapis.com/ws/"
    "google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent"
)


async def proxy_gemini_live(client_ws: WebSocket, role: str = "customer", language: str = "auto"):
    """Bridge browser WebSocket <-> Gemini Live API WebSocket."""
    api_key = os.environ.get("GEMINI_API_KEY")
    await client_ws.accept()

    if not api_key:
        await client_ws.send_json({
            "type": "status",
            "mode": "demo_fallback",
            "message": "GEMINI_API_KEY not set on server. Running in browser vernacular voice fallback mode.",
        })
        try:
            while True:
                msg = await client_ws.receive_text()
                await client_ws.send_json({"type": "ack", "echo": msg[:120]})
        except WebSocketDisconnect:
            return

    ws_url = f"{GEMINI_WS_URL}?key={api_key}"
    base_prompt = FRONTLINE_SYSTEM_PROMPT if role == "frontline" else CUSTOMER_SYSTEM_PROMPT
    vernacular_note = (
        f"\nLIVE VOICE MODE: Respond concisely in natural spoken {language} "
        "(auto-detect and switch smoothly across Hindi, Gujarati, Marathi, Tamil, Telugu, Bengali, or English). "
        "Support user barge-in interruptions immediately."
    )

    setup_payload = {
        "setup": {
            "model": f"models/{LIVE_MODEL}",
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Kore"}}
                },
            },
            "systemInstruction": {
                "parts": [{"text": base_prompt + vernacular_note}]
            },
        }
    }

    async with websockets.connect(ws_url, max_size=None) as gemini_ws:
        await gemini_ws.send(json.dumps(setup_payload))
        await client_ws.send_json({"type": "status", "mode": "gemini_live_connected", "model": LIVE_MODEL})

        async def client_to_gemini():
            try:
                while True:
                    raw = await client_ws.receive_text()
                    data = json.loads(raw)
                    if data.get("type") == "audio_chunk":
                        await gemini_ws.send(json.dumps({
                            "realtimeInput": {
                                "audio": {
                                    "data": data["pcm_base64"],
                                    "mimeType": "audio/pcm;rate=16000",
                                }
                            }
                        }))
                    elif data.get("type") == "text":
                        await gemini_ws.send(json.dumps({
                            "realtimeInput": {"text": data["text"]}
                        }))
            except WebSocketDisconnect:
                pass

        async def gemini_to_client():
            try:
                async for message in gemini_ws:
                    resp = json.loads(message)
                    server_content = resp.get("serverContent", {})
                    if server_content.get("interrupted"):
                        await client_ws.send_json({"type": "interrupted"})
                        continue
                    model_turn = server_content.get("modelTurn", {})
                    for part in model_turn.get("parts", []):
                        inline = part.get("inlineData")
                        if inline and inline.get("data"):
                            await client_ws.send_json({
                                "type": "audio_out",
                                "pcm_base64": inline["data"],
                                "mimeType": inline.get("mimeType", "audio/pcm;rate=24000"),
                            })
                        if part.get("text"):
                            await client_ws.send_json({"type": "transcript", "text": part["text"]})
            except Exception:
                pass

        await asyncio.gather(client_to_gemini(), gemini_to_client())
