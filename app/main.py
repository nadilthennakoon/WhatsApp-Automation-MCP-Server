from fastapi import FastAPI
from app.mcp import mcp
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


# Mount the MCP app
app.mount("/api", mcp_app)
