"""
Test script for WhatsApp QR extraction using internal store method.

This demonstrates the 2026-safe way of extracting QR codes from
WhatsApp's window.Store.Conn.ref.qr instead of canvas screenshots.
"""

import asyncio
import sys
import base64
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.playwright.browser import BrowserManager
from app.config.logging import configure_logging


async def test_qr_extraction():
    """Test QR extraction via canvas screenshot"""
    print("\n" + "=" * 60)
    print("🧪 Testing WhatsApp QR Extraction (Canvas Screenshot)")
    print("=" * 60)

    manager = BrowserManager()

    try:
        # Step 1: Initialize page
        print("\n1️⃣  Initializing WhatsApp Web...")
        await manager.get_page()
        print("   ✅ Page loaded")

        # Step 2: Check authentication
        print("\n2️⃣  Checking authentication status...")
        is_auth = await manager.is_authenticated()

        if is_auth:
            print("   ✅ Already authenticated!")
            print("\n💡 To test QR extraction, logout from WhatsApp Web first.")
            return

        print("   ❌ Not authenticated - QR should be available")

        # Step 3: Extract QR via screenshot
        print("\n3️⃣  Extracting QR code via canvas screenshot...")
        qr_code = await manager.get_qr_code()

        if qr_code:
            # Screenshot method always returns PNG (starts with "iVBOR")
            print("   ✅ QR code extracted successfully!")
            qr_bytes = base64.b64decode(qr_code)
            with open("qr_screenshot.png", "wb") as f:
                f.write(qr_bytes)
            print(f"   💾 Saved to: qr_screenshot.png ({len(qr_code)} chars)")

            print("\n✅ QR extraction successful!")

        else:
            print("   ❌ No QR code found")

            # Debug: Check what's actually in the store
            print("\n   🔍 Debugging store structure...")
            debug_info = await manager._page.evaluate(
                """
                () => {
                    return {
                        hasStore: !!window.Store,
                        hasState: !!(window.Store && window.Store.State),
                        stateValue: window.Store?.State?.default?.state,
                        hasConn: !!(window.Store && window.Store.Conn),
                        hasConnRef: !!(window.Store && window.Store.Conn && window.Store.Conn.ref),
                        hasQR: !!(window.Store?.Conn?.ref?.qr),
                        qrLength: window.Store?.Conn?.ref?.qr ? window.Store.Conn.ref.qr.length : 0,
                        canvasCount: document.querySelectorAll("canvas[aria-label*='QR']").length
                    }
                }
            """
            )

            print(f"   📊 Store status:")
            print(f"      - window.Store exists: {debug_info['hasStore']}")
            print(f"      - State exists: {debug_info['hasState']}")
            print(f"      - State value: {debug_info['stateValue']}")
            print(f"      - Conn exists: {debug_info['hasConn']}")
            print(f"      - Conn.ref exists: {debug_info['hasConnRef']}")
            print(f"      - QR in store: {debug_info['hasQR']}")
            if debug_info["hasQR"]:
                print(f"      - QR length: {debug_info['qrLength']} chars")
            print(f"      - QR canvas elements: {debug_info['canvasCount']}")

            print("\n   ℹ️  This could mean:")
            if debug_info["stateValue"] != "UNPAIRED":
                print(
                    f"      - State is '{debug_info['stateValue']}' (should be 'UNPAIRED' for QR)"
                )
            if not debug_info["hasStore"]:
                print("      - WhatsApp store not loaded")
            if not debug_info["hasQR"] and not debug_info["canvasCount"]:
                print("      - No QR available (might be authenticated)")
            print("      - Page might need more time")
            print("      - Try logout from WhatsApp Web first")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()

    finally:
        print("\n4️⃣  Cleanup...")
        await manager.cleanup()
        print("   ✅ Done")


async def test_qr_watcher():
    """Test QR auto-refresh watcher"""
    print("\n" + "=" * 60)
    print("🔄 Testing QR Auto-Refresh Watcher")
    print("=" * 60)

    manager = BrowserManager()

    try:
        # Initialize
        print("\n1️⃣  Initializing...")
        await manager.get_page()

        # Check if authenticated
        if await manager.is_authenticated():
            print("   ✅ Already authenticated - cannot test QR watcher")
            return

        # Define callback for QR updates
        qr_count = 0

        async def on_qr_update(qr_code):
            nonlocal qr_count
            qr_count += 1
            print(f"\n   🔄 QR Updated (#{qr_count})")
            print(f"      Length: {len(qr_code)} chars")

            # Save each refresh
            filename = f"qr_refresh_{qr_count}.txt"
            with open(filename, "w") as f:
                f.write(qr_code)
            print(f"      💾 Saved to: {filename}")

        # Watch for 60 seconds
        print("\n2️⃣  Watching for QR refreshes (60 seconds)...")
        print("   ℹ️  WhatsApp refreshes QR every ~20 seconds")
        print("   📱 Scan the QR with your phone to stop watching")

        result = await manager.watch_qr_refresh(callback=on_qr_update, max_duration=60)

        print(f"\n✅ Watch completed!")
        print(f"   Total refreshes: {result.get('refresh_count', 0)}")
        print(f"   Authenticated: {result.get('authenticated', False)}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()

    finally:
        await manager.cleanup()


async def test_qr_extraction_headed():
    """Test QR extraction in HEADED mode (visible browser) for debugging"""
    print("\n" + "=" * 60)
    print("🖥️  Testing WhatsApp QR Extraction (HEADED MODE)")
    print("=" * 60)
    print("\n💡 Browser will be VISIBLE so you can see what's happening!")

    manager = BrowserManager()
    manager.headless = False  # Override to headed mode!

    try:
        # Step 1: Initialize page
        print("\n1️⃣  Launching browser (HEADED mode)...")
        await manager.get_page()
        print("   ✅ Browser opened - you should see WhatsApp Web loading!")
        print("   🌐 URL: https://web.whatsapp.com")

        # Step 2: Check authentication
        print("\n2️⃣  Checking authentication status...")
        is_auth = await manager.is_authenticated()

        if is_auth:
            print("   ✅ Already authenticated!")
            print("\n💡 To test QR extraction:")
            print("   1. Click the 3 dots menu in WhatsApp Web")
            print("   2. Click 'Logout'")
            print("   3. Run this test again")

            print("\n   ⏸️  Browser will stay open for 30 seconds...")
            await asyncio.sleep(30)
            return

        print("   ❌ Not authenticated - QR should be visible in the browser!")

        # Step 3: Extract QR
        print("\n3️⃣  Extracting QR from WhatsApp internal store...")
        print("   🔍 Look at the browser - do you see a QR code?")

        qr_code = await manager.get_qr_code()

        if qr_code:
            # Determine if it's an image or raw QR data
            if qr_code.startswith("iVBOR"):
                print("   ✅ Got PNG screenshot (fallback method)")
                qr_bytes = base64.b64decode(qr_code)
                with open("qr_headed_screenshot.png", "wb") as f:
                    f.write(qr_bytes)
                print("   💾 Saved to: qr_headed_screenshot.png")
            else:
                print("   ✅ Got raw QR from internal store!")
                print(f"   📏 QR length: {len(qr_code)} chars")
                with open("qr_headed_raw.txt", "w") as f:
                    f.write(qr_code)
                print("   💾 Saved to: qr_headed_raw.txt")

                # Try to decode
                try:
                    qr_bytes = base64.b64decode(qr_code)
                    with open("qr_headed_store.png", "wb") as f:
                        f.write(qr_bytes)
                    print("   💾 Decoded and saved as: qr_headed_store.png")
                except Exception as e:
                    print(f"   ℹ️  Not a base64 image: {e}")

            print("\n✅ QR extraction successful!")

        else:
            print("   ❌ No QR code extracted")

            # Debug store
            print("\n   🔍 Debugging store structure...")
            debug_info = await manager._page.evaluate(
                """
                () => {
                    return {
                        hasStore: !!window.Store,
                        hasState: !!(window.Store && window.Store.State),
                        stateValue: window.Store?.State?.default?.state,
                        hasConn: !!(window.Store && window.Store.Conn),
                        hasConnRef: !!(window.Store && window.Store.Conn && window.Store.Conn.ref),
                        hasQR: !!(window.Store?.Conn?.ref?.qr),
                        qrLength: window.Store?.Conn?.ref?.qr ? window.Store.Conn.ref.qr.length : 0,
                        canvasCount: document.querySelectorAll("canvas[aria-label*='QR']").length,
                        url: window.location.href
                    }
                }
            """
            )

            print(f"\n   📊 Store Debug Info:")
            print(f"      URL: {debug_info['url']}")
            print(f"      window.Store: {debug_info['hasStore']}")
            print(f"      State: {debug_info['hasState']}")
            print(f"      State value: {debug_info['stateValue']}")
            print(f"      Conn: {debug_info['hasConn']}")
            print(f"      Conn.ref: {debug_info['hasConnRef']}")
            print(f"      QR in store: {debug_info['hasQR']}")
            if debug_info["hasQR"]:
                print(f"      QR length: {debug_info['qrLength']}")
            print(f"      QR canvas: {debug_info['canvasCount']}")

            print("\n   💡 Diagnosis:")
            if debug_info["stateValue"] and debug_info["stateValue"] != "UNPAIRED":
                print(
                    f"      ⚠️  State is '{debug_info['stateValue']}' (should be 'UNPAIRED')"
                )
                print("      → WhatsApp is authenticated or in wrong state")
            if not debug_info["hasQR"] and debug_info["canvasCount"] == 0:
                print("      ⚠️  No QR in store AND no canvas")
                print("      → Check if QR is visible in the browser window")

        # Keep browser open
        print("\n   ⏸️  Browser will stay open for 60 seconds...")
        print("   📌 You can:")
        print("      - Open DevTools (F12)")
        print("      - Type: window.Store.Conn.ref.qr")
        print("      - Check if QR code is visible")
        await asyncio.sleep(60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()

    finally:
        print("\n4️⃣  Cleanup...")
        await manager.cleanup()
        print("   ✅ Done")


async def main():
    """Main test runner"""
    configure_logging()

    print(
        """
╔══════════════════════════════════════════════════════════╗
║   WhatsApp QR Extraction Test Suite                     ║
║   Using Canvas Screenshot Method (Reliable & Proven)    ║
╚══════════════════════════════════════════════════════════╝
    """
    )

    print("\nSelect test:")
    print("1. Test QR extraction (single)")
    print("2. Test QR auto-refresh watcher")
    print("3. Run both")
    print("4. Test QR extraction (HEADED mode - visible browser)")

    try:
        choice = input("\nEnter choice (1-4): ").strip()

        if choice == "1":
            await test_qr_extraction()
        elif choice == "2":
            await test_qr_watcher()
        elif choice == "3":
            await test_qr_extraction()
            print("\n" + "=" * 60 + "\n")
            await test_qr_watcher()
        elif choice == "4":
            await test_qr_extraction_headed()
        else:
            print("Invalid choice")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()

    print("\n" + "=" * 60)
    print("✨ Tests completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # Handle Windows event loop policy
    if sys.platform == "win32":
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        except AttributeError:
            pass

    asyncio.run(main())
