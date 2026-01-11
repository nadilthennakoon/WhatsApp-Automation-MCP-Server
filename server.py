"""
Startup script that properly sets event loop policy before uvicorn starts.
This MUST be run instead of server.py to fix Python 3.13 + Windows issues.
"""

import sys
import asyncio

# CRITICAL: Set this BEFORE importing anything else
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


def get_config_value(*keys, default=None):
    """Lazy import to avoid circular dependency"""
    from app.config.config_loader import get_config_value as _get_config_value

    return _get_config_value(*keys, default=default)


if __name__ == "__main__":
    import uvicorn
    import logging

    logging.basicConfig(level=logging.INFO)

    # Create a new event loop with the correct policy
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        uvicorn.run(
            "app.main:app",
            host=get_config_value("server", "host", default="127.0.0.1"),
            port=get_config_value("server", "port", default=8000),
            reload=False,  # Reload doesn't work with event loop policy
            loop="asyncio",
        )
    finally:
        loop.close()
