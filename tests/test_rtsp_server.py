"""Tests for the VLVL address used by the RTSP bridge."""

import asyncio
import importlib
from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import AsyncMock, MagicMock, patch


def test_stream_uses_selected_local_ip():
    package_name = "_kodaxha_rtsp_test"
    package = ModuleType(package_name)
    package.__path__ = [
        str(Path(__file__).resolve().parents[1] / "custom_components" / "kodaxha")
    ]
    with patch.dict(sys.modules, {package_name: package}):
        rtsp = importlib.import_module(f"{package_name}.rtsp_server")
        server = rtsp.KodaxRTSPServer("192.0.2.10", "192.0.2.20")
        server._mac = "AABBCCDDEEFF"
        receiver = MagicMock()
        receiver.open = AsyncMock(side_effect=asyncio.CancelledError)

        with patch.object(rtsp, "VLVLFrameReceiver", return_value=receiver) as factory:
            asyncio.run(server._stream_loop())

        factory.assert_called_once_with("192.0.2.10", "192.0.2.20", "AABBCCDDEEFF")
        receiver.close.assert_called_once()
