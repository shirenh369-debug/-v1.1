import ssl
import subprocess
import sys
import urllib3
import requests
from requests.adapters import HTTPAdapter


class SSLAdapter(HTTPAdapter):
    def __init__(self, ssl_context: ssl.SSLContext, **kwargs):
        self._ssl_context = ssl_context
        super().__init__(**kwargs)

    def init_poolmanager(self, connections, maxsize, block=False):
        self.poolmanager = urllib3.PoolManager(num_pools=connections, maxsize=maxsize, block=block, ssl_context=self._ssl_context)

    def proxy_manager_for(self, proxy, **proxy_kwargs):
        proxy_kwargs["ssl_context"] = self._ssl_context
        return super().proxy_manager_for(proxy, **proxy_kwargs)


def build_ctx(cipher: str | None):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        ctx.minimum_version = ssl.TLSVersion.TLSv1
        ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    except Exception:
        pass
    if cipher:
        try:
            ctx.set_ciphers(cipher)
        except Exception:
            pass
    return ctx


def get_cipher(resp):
    try:
        conn = getattr(resp.raw, "connection", None) or getattr(resp.raw, "_connection", None)
        sock = getattr(conn, "sock", None)
        sslsock = getattr(sock, "socket", None) or sock
        c = sslsock.cipher() if hasattr(sslsock, "cipher") else None
        return c
    except Exception:
        return None


def try_strategy(name: str, cipher: str | None, url: str):
    ctx = build_ctx(cipher)
    s = requests.Session()
    s.mount("https://", SSLAdapter(ctx))
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    try:
        r = s.get(url, headers=headers, timeout=20)
        cp = get_cipher(r)
        print(f"{name} status={r.status_code} cipher={cp}")
        print((r.text or "")[:200])
    except Exception as e:
        print(f"{name} error={repr(e)}")


def try_curl(url: str):
    try:
        p = subprocess.run(["curl", "-v", "-k", url], capture_output=True, text=True, timeout=25)
        out = (p.stdout or "") + "\n" + (p.stderr or "")
        print("CURL status_code=", end="")
        sc = None
        for ln in out.splitlines():
            if "HTTP/" in ln and "200" in ln:
                sc = "200"
                break
        print(sc or "unknown")
        tls = None
        for ln in out.splitlines():
            if "SSL connection using" in ln:
                tls = ln
                break
        if tls:
            print(tls)
        print(out[:400])
    except Exception as e:
        print(f"CURL error={repr(e)}")


def main():
    url = "https://hnsggzyjy.henan.gov.cn/"
    try_strategy("A_RSA", "ALL:!ECDH:!ECDSA:@SECLEVEL=0", url)
    try_strategy("B_OLD", "AES128-SHA:DES-CBC3-SHA:@SECLEVEL=0", url)
    try_curl(url)


if __name__ == "__main__":
    sys.exit(main())
