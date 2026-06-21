import os
import sys
import time
import threading
import uvicorn
import webview
from app import app

# Include MIME type config or other overrides at the very top:
import mimetypes
mimetypes.init()
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/javascript", ".js")

# SafeStream wrap:
class SafeStream:
    def __init__(self, stream):
        self._stream = stream
    def write(self, data):
        if self._stream:
            try:
                self._stream.write(data)
            except Exception:
                pass
    def flush(self):
        if self._stream:
            try:
                self._stream.flush()
            except Exception:
                pass
    def isatty(self):
        return False
    def __getattr__(self, name):
        return getattr(self._stream, name)

if sys.stdout is not None:
    sys.stdout = SafeStream(sys.stdout)
if sys.stderr is not None:
    sys.stderr = SafeStream(sys.stderr)

for stream in (sys.stdout, sys.stderr):
    if stream is not None:
        try:
            stream.__class__.isatty = lambda self: False
        except Exception:
            pass

# Monkeypatch uvicorn logging to prevent AttributeError on custom stream objects
try:
    import uvicorn.logging
    original_formatter_init = uvicorn.logging.ColourizedFormatter.__init__
    def patched_formatter_init(self, *args, **kwargs):
        try:
            original_formatter_init(self, *args, **kwargs)
        except AttributeError:
            kwargs['use_colors'] = False
            original_formatter_init(self, *args, **kwargs)
    uvicorn.logging.ColourizedFormatter.__init__ = patched_formatter_init

    def patched_should_use_colors(self):
        try:
            return sys.stderr.isatty()
        except AttributeError:
            return False
    uvicorn.logging.DefaultFormatter.should_use_colors = patched_should_use_colors
except Exception:
    pass

PORT = 8080

def start_server():
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")

if __name__ == "__main__":
    # Anzisha server kwenye thread ya background
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Subiri sekunde 1.5 ili kuhakikisha server imewaka
    time.sleep(1.5)
    
    # Fungua native desktop window badala ya Web Browser!
    window = webview.create_window(
        title="Universal Master Agentic Dashboard - Mohamed Nurdin Mgaza",
        url=f"http://127.0.0.1:{PORT}",
        width=1280,
        height=800,
        resizable=True,
        min_size=(1024, 768)
    )
    
    # Kuanzisha GUI ya webview (Hii inazuia thread kuu na kubaki wazi hadi mtumiaji afunge dirisha)
    webview.start()
