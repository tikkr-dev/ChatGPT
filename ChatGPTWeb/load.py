from pathlib import Path


async def load_js(httpx_proxy, local_js: bool = False) -> tuple[str, str]:
    """Load only the JavaScript shipped with this installed package.

    Keep the existing arguments for callers; neither enables network loading.
    Missing bundled files fail closed instead of downloading executable code.
    """
    package_dir = Path(__file__).resolve().parent
    return (
        (package_dir / "load.js").read_text(encoding="utf-8"),
        (package_dir / "load2.js").read_text(encoding="utf-8"),
    )
