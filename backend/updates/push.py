"""Firebase Cloud Messaging (HTTP v1) as backend.app.notify.PushProvider. The push carries the category, the code and
the general line of that code; never anything about the chart."""

import base64
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from backend import i18n
from backend.updates.contract import ProviderError

SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
TOKEN_URL = "https://oauth2.googleapis.com/token"  # noqa: S105 - an address
API = "https://fcm.googleapis.com/v1/projects/"


def http(method: str, url: str, headers: dict, data: bytes | None) -> dict:
    request = urllib.request.Request(url, data, headers, method=method)  # noqa: S310 - fixed https URLs
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:  # noqa: S310
            return json.loads(reply.read() or b"{}")
    except urllib.error.HTTPError as error:
        if error.code == 404 or b"UNREGISTERED" in error.read():
            raise ProviderError("unregistered", permanent=True) from None
        raise ProviderError(f"http{error.code}", permanent=error.code in (400, 401, 403)) from None
    except (OSError, ValueError) as error:
        raise ProviderError(type(error).__name__[:32]) from None


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class FcmPush:
    def __init__(self, project: str, account: dict, call=http) -> None:
        self.project, self.call = project, call
        self._email = account["client_email"]
        self._key = serialization.load_pem_private_key(account["private_key"].encode(), password=None)
        self._access = ("", 0.0)

    def _token(self) -> str:
        token, until = self._access
        if time.time() < until:
            return token
        at = int(time.time())
        claims = {"iss": self._email, "scope": SCOPE, "aud": TOKEN_URL, "iat": at, "exp": at + 3600}
        unsigned = ".".join(_b64url(json.dumps(p).encode()) for p in ({"alg": "RS256", "typ": "JWT"}, claims))
        signature = self._key.sign(unsigned.encode(), padding.PKCS1v15(), hashes.SHA256())
        form = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                       "assertion": f"{unsigned}.{_b64url(signature)}"}).encode()  # fmt: skip
        reply = self.call("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, form)
        self._access = (reply["access_token"], time.time() + int(reply.get("expires_in", 3600)) - 60)
        return self._access[0]

    def send(self, device_token: str, platform: str, category: str, code: str, lang: str = "mr") -> None:
        table = i18n.strings()[lang]
        message = {
            "token": device_token,
            "data": {"category": category, "code": code},
            "notification": {"title": table["appName"], "body": table.get(f"mail_{code}", table["mail_other"])},
        }
        if "{" in message["notification"]["body"]:  # a text with a date to fill: say only that there is a notice
            message["notification"]["body"] = table["mail_other"]
        headers = {"Authorization": f"Bearer {self._token()}", "Content-Type": "application/json"}
        url = f"{API}{urllib.parse.quote(self.project, safe='')}/messages:send"
        self.call("POST", url, headers, json.dumps({"message": message}, ensure_ascii=False).encode())


@lru_cache(maxsize=1)
def fcm(project: str, account_b64: str) -> FcmPush:
    return FcmPush(project, json.loads(base64.b64decode(account_b64)))
