"""Offline synthetic browser check; no account or production appdata."""
import asyncio
import os
import tempfile
from pathlib import Path

from playwright_firefox.async_api import async_playwright


async def main():
    assert os.getuid() != 0, "Run as the normal non-root container user"
    with tempfile.TemporaryDirectory(prefix="chatgptweb-smoke-") as temp:
        os.environ["HOME"] = temp
        runtime = Path(temp) / "runtime"
        runtime.mkdir(mode=0o700)
        os.environ["XDG_RUNTIME_DIR"] = str(runtime)
        print(f"UID={os.getuid()}, GID={os.getgid()}, temporary writable HOME", flush=True)
        async with async_playwright() as playwright:
            executable = Path(playwright.firefox.executable_path)
            print(f"Firefox: {executable}", flush=True)
            assert executable.is_file()
            browser = await playwright.firefox.launch(
                headless=True,
                timeout=60000,
                firefox_user_prefs={
                    "dom.storageManager.prompt.testing": True,
                    "dom.storageManager.prompt.testing.allow": True,
                },
            )
            try:
                page = await browser.new_page()
                await page.set_content("<title>Unraid smoke test</title>")
                assert await page.title() == "Unraid smoke test"
                print("Firefox smoke test OK", flush=True)
            finally:
                await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
