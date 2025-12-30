from scrapy.core.downloader.contextfactory import ScrapyClientContextFactory
from twisted.internet.ssl import CertificateOptions
import ssl
import random


class LegacyTLSContextFactory(ScrapyClientContextFactory):
    def getCertificateOptions(self, hostname=None):
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            try:
                ctx.minimum_version = ssl.TLSVersion.TLSv1
                ctx.maximum_version = ssl.TLSVersion.TLSv1_2
            except Exception:
                pass
            try:
                ctx.set_ciphers("DEFAULT:@SECLEVEL=1")
            except Exception:
                pass
            try:
                ctx.options |= ssl.OP_NO_TLSv1_3
            except Exception:
                pass
            return CertificateOptions(sslcontext=ctx)
        except Exception:
            return CertificateOptions(verify=False)


class ScrambledTLSContextFactory(ScrapyClientContextFactory):
    def __init__(self, *args, **kwargs):
        self._ciphers = [
            "ECDHE-ECDSA-AES128-GCM-SHA256",
            "ECDHE-RSA-AES128-GCM-SHA256",
            "ECDHE-ECDSA-AES256-GCM-SHA384",
            "ECDHE-RSA-AES256-GCM-SHA384",
            "ECDHE-ECDSA-CHACHA20-POLY1305",
            "ECDHE-RSA-CHACHA20-POLY1305",
            "AES128-GCM-SHA256",
            "AES256-GCM-SHA384",
            "AES128-SHA",
            "AES256-SHA",
            "DES-CBC3-SHA",
        ]
        super().__init__(*args, **kwargs)

    def getCertificateOptions(self, hostname=None):
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            try:
                ctx.minimum_version = ssl.TLSVersion.TLSv1
                ctx.maximum_version = ssl.TLSVersion.TLSv1_2
            except Exception:
                pass
            random.shuffle(self._ciphers)
            try:
                ctx.set_ciphers(":".join(self._ciphers) + ":@SECLEVEL=1")
            except Exception:
                pass
            try:
                ctx.options |= ssl.OP_NO_TLSv1_3
            except Exception:
                pass
            return CertificateOptions(sslcontext=ctx)
        except Exception:
            return CertificateOptions(verify=False)
