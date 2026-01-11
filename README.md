# WhatsApp Automation MCP Server

A personal project for automating WhatsApp Web through AI assistants like Claude Desktop using the Model Context Protocol (MCP).

---

## 🌟 Features

- 📱 **Headless WhatsApp** - Runs WhatsApp Web in background without opening browser windows
- 🔐 **Smart Authentication** - Auto-opens QR code in browser for easy scanning
- � **Send Messages** - Send WhatsApp messages through natural language
- 📖 **Read Chats** - View conversation history and check for replies
- 🤖 **Claude Integration** - Control WhatsApp directly from Claude Desktop
- 🔄 **Session Persistence** - Stay logged in across restarts
- 🧹 **Clean Shutdown** - Properly close browser and free resources

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd whatsApp-automation-mcp-server

# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Start the Server

```bash
python server.py
```

### 3. Configure Claude Desktop

Add to your Claude Desktop config file:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`  
**Mac:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "whatsapp": {
      "command": "c:/path/to/whatsApp-automation-mcp-server/.venv/Scripts/python.exe",
      "args": [
        "c:/path/to/whatsApp-automation-mcp-server/server.py"
      ]
    }
  }
}
```

**Important:** Use your actual paths!

### 4. Restart Claude Desktop

Close and reopen Claude Desktop to load the MCP server.

---

## 💬 Usage Examples

### First Time Setup

```
You: "Check if WhatsApp is authenticated"

Claude: Let me check...
        [Browser opens with QR code]
        Please scan the QR code with your WhatsApp mobile app.

You: [Scan QR code with phone]

Claude: ✅ WhatsApp is now authenticated!
```

### Send Messages

```
You: "Send 'Meeting at 3pm tomorrow' to John on WhatsApp"

Claude: ✅ Message sent to John!
```

### Read Conversations

```
You: "Read my WhatsApp chat with Sarah"

Claude: Here are your recent messages with Sarah:
        
        1. You (10:25 AM): "Hey, how are you?"
        2. Sarah (10:30 AM): "I'm good! How about you?"
        3. You (10:31 AM): "Great! Want to grab coffee?"
        
        Total: 3 messages
```

### Check for Replies

```
You: "Did Mike reply to my message?"

Claude: Yes! Mike replied 5 minutes ago: "Sure, I'll be there!"
```

### Close Browser

```
You: "I'm done with WhatsApp, close it"

Claude: ✅ WhatsApp browser closed! Resources freed.
```

---

## 🔧 Available Tools

### 1. `check_whatsapp_auth`
Check authentication and scan QR code if needed.

### 2. `send_whatsapp_message`
Send a message to any contact.

**Parameters:**
- `contact`: Contact name (must match exactly)
- `message`: Message text (supports multiline)

### 3. `read_whatsapp_chat`
Read conversation history with a contact.

**Parameters:**
- `contact`: Contact name
- `limit`: Number of messages (default: 50, max: 100)

### 4. `close_whatsapp_browser`
Close browser and free up resources.

---

## 📁 Project Structure

```
whatsApp-automation-mcp-server/
├── app/
│   ├── config/           # Logging setup
│   ├── playwright/
│   │   ├── browser.py    # Browser management & QR extraction
│   │   └── whatsapp.py   # WhatsApp automation logic
│   ├── tools/
│   │   ├── auth.py       # Authentication tools
│   │   ├── send_message.py
│   │   └── read_chat.py
│   ├── utils/
│   │   └── qr_code_page.py  # HTML QR viewer
│   └── mcp.py           # MCP tool definitions
├── storage/
│   └── sessions/        # WhatsApp session data
├── server.py            # MCP server entry point
└── requirements.txt
```

---

## 🔐 How Authentication Works

1. **First Time:**
   - Server checks if authenticated
   - If not, extracts QR code from WhatsApp Web
   - Generates beautiful HTML page with QR
   - Opens in your default browser
   - You scan with your phone
   - Session saved to `storage/sessions/`

2. **Next Time:**
   - Server loads saved session
   - Automatically authenticated
   - No QR scan needed!

3. **Session Expires:**
   - WhatsApp logs you out after ~2 weeks inactive
   - Just scan QR again to re-authenticate

---

## 🎨 Features in Detail

### HTML QR Code Viewer

Instead of showing base64 strings, the server creates a beautiful HTML page:
- 📱 WhatsApp-themed design
- 📋 Step-by-step scanning instructions
- ⚠️ Helpful tips and warnings
- 🎨 Modern, responsive UI

### Message Direction Detection

Correctly identifies who sent each message:
- ✅ Your messages: `"sender": "me"`
- ✅ Their messages: `"sender": "ContactName"`
- ✅ Timestamps included

### Multiline Message Support

Send messages with line breaks:
```
You: "Send this poem to Sarah:
      Stars above shine bright,
      Dreams take flight tonight."

Claude: ✅ Sent!
```

### Smart Contact Matching

Uses `.first` selector to handle multiple matches and avoid errors.

---

## 🐛 Troubleshooting

### "Contact not found"
- Make sure contact name matches exactly (case-sensitive)
- Use the exact name as saved in WhatsApp
- Example: "John Smith" not "john smith"

### "All messages showing as sent by me"
- Fixed in latest version!
- Update to get correct sender detection

### "Multiline message error"
- Fixed in latest version!
- Multiline messages now work perfectly

### "Strict mode violation"
- Fixed in latest version!
- Can now use read_chat and send_message in sequence

### Browser won't close
- Try: "Close WhatsApp browser"
- If stuck, restart the MCP server

---

## ⚙️ Configuration

### Environment Variables

```bash
# Optional: Custom session storage path
WHATSAPP_STORAGE_PATH=storage/sessions

# Optional: Logging level
LOG_LEVEL=INFO
```

### Browser Settings

The browser runs in headless mode with:
- No GUI (runs in background)
- Session persistence
- Anti-detection measures
- Realistic user agent

---

## 🎯 Tips & Tricks

### Batch Operations
```
"Send messages:
- To John: 'Meeting at 3pm'
- To Sarah: 'Thanks for your help'
- To Mike: 'See you tomorrow'"
```

### Monitor Conversations
```
"Check if John, Sarah, or Mike replied to me"
```

### Clean Workflow
```
1. Send messages
2. Check for replies
3. Close browser when done
```

---

## � Updates & Improvements

### Recent Fixes
- ✅ Fixed message direction detection
- ✅ Added multiline message support
- ✅ Fixed strict mode violations
- ✅ Added HTML QR viewer
- ✅ Added browser cleanup tool

### Removed Features
- ❌ `watch_inbox` - Removed for simplicity
- ❌ QR auto-refresh - Not needed with HTML viewer

---

## � Notes

- This is a **personal project** for learning and automation
- Works great with Claude Desktop
- Session data stored locally in `storage/sessions/`
- Browser runs headless (no visible window)
- QR codes open in your default browser for scanning

---

## 🙏 Credits

Built with:
- **Playwright** - Browser automation
- **FastMCP** - MCP server framework
- **WhatsApp Web** - Web interface

---

## � License

MIT License - Feel free to use and modify!

---

**Made for personal WhatsApp automation through AI assistants** 🤖💬
