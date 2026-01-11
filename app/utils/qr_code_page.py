def create_qr_code_page(qr_code: str) -> str:
    """
    Creates an HTML page with the QR code embedded in it.
    """
    return f"""<!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>WhatsApp QR Code - Scan to Authenticate</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }}
            .container {{
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                padding: 40px;
                max-width: 500px;
                width: 100%;
                text-align: center;
                animation: slideUp 0.5s ease-out;
            }}
            @keyframes slideUp {{ from {{ opacity: 0; transform: translateY(30px); }} to {{ opacity: 1; transform: translateY(0); }} }}
            .logo {{
                width: 80px;
                height: 80px;
                margin: 0 auto 20px;
                background: linear-gradient(135deg, #25D366 0%, #128C7E 100%);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 40px;
            }}
            h1 {{ color: #1f2937; font-size: 28px; margin-bottom: 10px; font-weight: 700; }}
            .subtitle {{ color: #6b7280; font-size: 16px; margin-bottom: 30px; }}
            .qr-container {{
                background: #f9fafb;
                border-radius: 15px;
                padding: 30px;
                margin: 30px 0;
                border: 3px solid #e5e7eb;
            }}
            .qr-code {{ max-width: 100%; height: auto; border-radius: 10px; image-rendering: pixelated; }}
            .instructions {{
                background: #eff6ff;
                border-left: 4px solid #3b82f6;
                padding: 20px;
                border-radius: 8px;
                text-align: left;
                margin-top: 30px;
            }}
            .instructions h3 {{ color: #1e40af; font-size: 18px; margin-bottom: 15px; }}
            .instructions ol {{ color: #1f2937; line-height: 1.8; padding-left: 20px; }}
            .instructions li {{ margin-bottom: 8px; }}
            .status {{
                display: inline-block;
                background: #fef3c7;
                color: #92400e;
                padding: 8px 16px;
                border-radius: 20px;
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 20px;
            }}
            .refresh-note {{
                background: #fef2f2;
                border-left: 4px solid #ef4444;
                padding: 15px;
                border-radius: 8px;
                margin-top: 20px;
                text-align: left;
                font-size: 14px;
                color: #991b1b;
            }}
            .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; color: #9ca3af; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="logo">📱</div>
            <h1>WhatsApp Authentication</h1>
            <p class="subtitle">Scan the QR code to link your device</p>
            <div class="status">⏳ Waiting for scan...</div>
            <div class="qr-container">
                <img src="data:image/png;base64,{qr_code}" alt="WhatsApp QR Code" class="qr-code">
            </div>
            <div class="instructions">
                <h3>📋 How to Scan:</h3>
                <ol>
                    <li>Open <strong>WhatsApp</strong> on your phone</li>
                    <li>Tap <strong>Menu (⋮)</strong> or <strong>Settings</strong></li>
                    <li>Select <strong>Linked Devices</strong></li>
                    <li>Tap <strong>Link a Device</strong></li>
                    <li>Point your phone at this screen to scan the QR code</li>
                </ol>
            </div>
            <div class="refresh-note">
                <strong>⚠️ Note:</strong> QR codes expire after ~20 seconds. If it doesn't work, ask Claude to check authentication again for a fresh QR code.
            </div>
            <div class="footer">
                <p>🔒 Secure connection via MCP Server</p>
                <p style="margin-top: 5px; font-size: 12px;">This page can be closed after scanning</p>
            </div>
        </div>
    </body>
    </html>"""
