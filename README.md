# WhatsApp Automation MCP Server

**Production-ready Model Context Protocol (MCP) server for WhatsApp Web automation**

Control WhatsApp Web programmatically through AI assistants (Claude, ChatGPT, etc.) with fully headless operation and QR code extraction.

---

## 🌟 Features

- ✅ **Fully Headless Operation** - Runs without GUI in production environments
- 🔐 **Smart Authentication** - Automatic QR code extraction and status checking
- 📱 **Production-Ready** - Works on servers, Docker, and headless environments
- 🤖 **MCP Integration** - Seamless integration with Claude Desktop and other MCP clients
- 🔄 **Session Persistence** - Maintains authentication across restarts
- 📨 **Message Automation** - Send messages programmatically
- 🎯 **Type-Safe** - Full Python typing for better IDE support

---

## 🏗️ Architecture

### Headless Authentication Flow

```
┌─────────────────┐
│   MCP Client    │ (Claude Desktop, etc.)
│  (User's Tool)  │
└────────┬────────┘
         │ 1. check_whatsapp_auth()
         ▼
┌─────────────────┐
│   MCP Server    │ (This application)
│   (Headless)    │
└────────┬────────┘
         │ 2. Extract QR as base64
         ▼
┌─────────────────┐
│  WhatsApp Web   │ (Headless browser)
│   (Playwright)  │
└────────┬────────┘
         │ 3. Return QR to client
         ▼
┌─────────────────┐
│  User Scans QR  │ (With phone)
└────────┬────────┘
         │ 4. wait_for_whatsapp_auth()
         ▼
┌─────────────────┐
│  Authenticated  │ ✅
└─────────────────┘
```

**Why Headless + QR Extraction?**

1. **Server Deployment** - Works on headless Linux servers, Docker, cloud VMs
2. **MCP Architecture** - Server doesn't need display access
3. **User Control** - QR code shown to user in their MCP client (Claude Desktop)
4. **Production-Ready** - No browser window management, no X11 required
5. **Scalable** - Can run multiple instances without display conflicts

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd whatsApp-automation-mcp-server

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Run Demo Authentication

Test the headless authentication flow:

```bash
python demo_auth.py
```

This will:
1. Check if WhatsApp is authenticated
2. Extract QR code and save as `whatsapp_qr.png`
3. Wait for you to scan the QR with your phone
4. Confirm authentication success

### 3. Start MCP Server

```bash
python server.py
```

### 4. Configure MCP Client (e.g., Claude Desktop)

Add to your MCP settings (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "whatsapp": {
      "command": "python",
      "args": ["c:/path/to/whatsApp-automation-mcp-server/server.py"],
      "env": {
        "WHATSAPP_STORAGE_PATH": "storage/sessions"
      }
    }
  }
}
```

---

## 🔧 MCP Tools

### 1. `check_whatsapp_auth`

Check authentication status and get QR code if needed.

**Returns:**
```json
{
  "authenticated": false,
  "qr_code": "iVBORw0KGgoAAAANS...",  // base64 PNG
  "message": "Scan QR code to authenticate"
}
```

**Usage in Claude:**
```
User: Check if WhatsApp is authenticated
Claude: [calls check_whatsapp_auth()]
        Here's the QR code to scan: [displays base64 image]
```

### 2. `wait_for_whatsapp_auth`

Poll for authentication completion after QR scan.

**Parameters:**
- `timeout` (int): Maximum seconds to wait (default: 300)

**Returns:**
```json
{
  "authenticated": true,
  "message": "WhatsApp authenticated successfully",
  "elapsed_time": 15.3
}
```

### 3. `send_whatsapp_message`

Send a message to a WhatsApp contact.

**Parameters:**
- `contact` (str): Contact name
- `message` (str): Message text
- `timeout` (int): Timeout in milliseconds (default: 30000)

**Returns:**
```json
{
  "success": true,
  "message": "Message sent successfully to John",
  "contact": "John",
  "message_length": 12
}
```

---

## 💡 Usage Examples

### Example 1: First-Time Authentication

```python
import asyncio
from app.playwright.browser import check_auth_status, wait_for_authentication

async def authenticate():
    # Check status
    status = await check_auth_status()
    
    if not status['authenticated']:
        # Save QR code
        qr_code = status['qr_code']
        with open('qr.png', 'wb') as f:
            f.write(base64.b64decode(qr_code))
        
        print("Scan qr.png with your phone")
        
        # Wait for authentication
        result = await wait_for_authentication(timeout=300)
        print(f"Authenticated: {result['authenticated']}")

asyncio.run(authenticate())
```

### Example 2: Send Message

```python
from app.tools.send_message import send_message

async def send():
    result = await send_message(
        contact="John Doe",
        text="Hello from automation!",
        timeout=30000
    )
    print(result)

asyncio.run(send())
```

### Example 3: MCP Client (Claude)

```
User: "Send a WhatsApp message to John saying 'Meeting at 3pm'"

Claude: Let me check if WhatsApp is authenticated first.
        [calls check_whatsapp_auth()]
        
        WhatsApp is authenticated! Sending the message now.
        [calls send_whatsapp_message(contact="John", message="Meeting at 3pm")]
        
        ✅ Message sent successfully to John!
```

---

## 📁 Project Structure

```
whatsApp-automation-mcp-server/
├── app/
│   ├── config/           # Logging configuration
│   ├── exceptions/       # Custom exceptions
│   ├── playwright/
│   │   ├── browser.py    # 🔥 Headless browser manager with QR extraction
│   │   └── whatsapp.py   # WhatsApp-specific automation
│   ├── tools/
│   │   ├── auth.py       # 🆕 Authentication tools
│   │   ├── send_message.py
│   │   └── watch_inbox.py
│   ├── mcp.py           # 🔥 MCP tool definitions
│   └── main.py
├── storage/
│   └── sessions/        # Persistent browser sessions
├── demo_auth.py         # 🆕 Authentication demo
├── server.py            # MCP server entry point
└── requirements.txt
```

---

## 🔐 Authentication Details

### How It Works

1. **Headless Browser Launch**
   - Playwright launches Chromium in headless mode
   - Persistent context maintains session across restarts
   - Storage path: `storage/sessions/`

2. **QR Code Detection**
   - Checks for QR code canvas element
   - Extracts as PNG screenshot
   - Encodes to base64 for transport

3. **Status Polling**
   - Every 2 seconds, checks for chat interface
   - Multiple selectors for reliability
   - Timeout configurable (default: 300s)

4. **Session Persistence**
   - Once authenticated, session saved to disk
   - Next launch automatically authenticated
   - No re-scan needed unless logged out

### Selectors Used

```python
# QR Code Detection
"canvas[aria-label='Scan this QR code to link a device!']"

# Authentication Verification
"div[contenteditable='true'][data-tab='3']"  # Message input
"#side"                                       # Chat list sidebar
```

---

## 🛠️ Configuration

### Environment Variables

```bash
# Session storage path
WHATSAPP_STORAGE_PATH=storage/sessions

# Logging level
LOG_LEVEL=INFO
```

### Browser Settings

Configured in `browser.py`:
- **Headless**: Always `True` (forced for production)
- **Args**: `--no-sandbox`, `--disable-setuid-sandbox`, `--disable-dev-shm-usage`
- **Persistent Context**: Sessions saved to disk

---

## 🐛 Troubleshooting

### QR Code Not Appearing

```bash
# Check if browser launched
ls storage/sessions/

# Check logs
tail -f logs/app.log

# Try manual test
python demo_auth.py
```

### Authentication Timeout

- Default timeout: 300 seconds (5 minutes)
- QR codes refresh periodically - get new QR if expired
- Check phone has internet connection

### Windows Event Loop Issues (Python 3.13+)

Already handled in `server.py` and `demo_auth.py`:
```python
asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
```

---

## 🚀 Production Deployment

### Docker Example

```dockerfile
FROM python:3.11-slim

# Install Playwright dependencies
RUN playwright install --with-deps chromium

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

CMD ["python", "server.py"]
```

### Systemd Service (Linux)

```ini
[Unit]
Description=WhatsApp MCP Server
After=network.target

[Service]
Type=simple
User=whatsapp
WorkingDirectory=/opt/whatsapp-mcp
ExecStart=/opt/whatsapp-mcp/.venv/bin/python server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## 📊 Performance

- **Startup Time**: ~3-5 seconds (headless browser init)
- **QR Extraction**: ~500ms
- **Message Send**: ~2-3 seconds
- **Memory Usage**: ~150-200MB (Chromium headless)
- **Authentication Poll**: Every 2 seconds

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

---

## 📄 License

MIT License - see LICENSE file

---

## 🙏 Acknowledgments

- **Playwright** - Headless browser automation
- **FastMCP** - MCP server framework
- **WhatsApp Web** - Web interface

---

## 📞 Support

For issues, questions, or feature requests:
- Open a GitHub issue
- Check existing issues first
- Provide logs and steps to reproduce

**Built with ❤️ for production WhatsApp automation**

