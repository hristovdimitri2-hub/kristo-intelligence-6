"""Which TLS version does this machine negotiate with the CoinGecko API?

Written 31.12.2026 because CoinGecko's changelog of 20.12.2026 announces that
`api.coingecko.com` and `pro-api.coingecko.com` stop accepting TLS 1.2 or older
on **11.01.2027 02:00 UTC**. This tells us what the client library on the
machine we run it on actually negotiates. It does not tell us what Render
negotiates; the live service has to be re-checked on the day.

Read-only. Connects, reports, closes.
"""

import socket
import ssl
import sys

HOSTS = ("api.coingecko.com", "api.dexscreener.com")


def negotiated(host: str) -> str:
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=15) as raw:
        with ctx.wrap_socket(raw, server_hostname=host) as tls:
            return "%s | %s" % (tls.version() or "unknown", tls.cipher()[0])


def main() -> int:
    print("python: %s" % sys.version.split()[0])
    print("OpenSSL: %s" % ssl.OPENSSL_VERSION)
    worst = 0
    for host in HOSTS:
        try:
            line = negotiated(host)
        except Exception as exc:  # noqa: BLE001 - the report is the point
            print("%-22s UNREACHABLE: %s" % (host, exc))
            worst = 1
            continue
        print("%-22s %s" % (host, line))
        if not line.startswith("TLSv1.3"):
            worst = 1
    return worst


if __name__ == "__main__":
    sys.exit(main())
