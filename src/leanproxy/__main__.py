import os

import uvicorn

from leanproxy.app import create_app


def main() -> None:
    # Local-only by default: anyone who can reach the port can use the proxy.
    uvicorn.run(
        create_app(),
        host=os.getenv("LEAN_HOST", "127.0.0.1"),
        port=int(os.getenv("LEAN_PORT", "8787")),
    )


if __name__ == "__main__":
    main()
