"""Phone code delivery behind the OtpSender adapter. Codes and numbers are never logged."""

import logging

from backend.app import db as database
from backend.app.config import get_settings
from backend.app.mail import OtpSender
from backend.updates import contract, whatsapp

log = logging.getLogger(__name__)


class LogSender:
    """Development default: nothing is sent; only the fact is logged."""

    def send(self, address: str, code: str) -> None:
        log.info("phone sign-in code issued (log provider, not sent)")


class Msg91Sender:
    def send(self, address: str, code: str) -> None:
        raise NotImplementedError("msg91 is not connected yet")


class TwilioSender:
    def send(self, address: str, code: str) -> None:
        raise NotImplementedError("twilio is not connected yet")


class WhatsAppOtpSender:
    """The code by a WhatsApp authentication template (change order 16, S3.5). The route is behind `signin_phone`."""

    def __init__(self, provider) -> None:
        self.provider = provider

    def send(self, address: str, code: str) -> None:
        # raises ProviderError (a RuntimeError); neither the number nor the code is in it
        self.provider.send_template(address, whatsapp.AUTH_TEMPLATE, "mr", [code])


PROVIDERS = {"log": LogSender, "msg91": Msg91Sender, "twilio": TwilioSender}


def _whatsapp_on() -> bool:
    """The module's flag and the admin's kill switch."""
    with database.session() as db:
        return contract.channel_open(db, "whatsapp")


def get_sms_sender() -> OtpSender:
    s = get_settings()
    if s.otp_sms_provider == "log" and (provider := whatsapp.provider()) is not None and _whatsapp_on():
        return WhatsAppOtpSender(provider)
    # the stubs and, in production, the log provider cannot deliver a code
    if s.otp_sms_provider != "log" or s.production:
        raise RuntimeError("no working phone code provider is configured")
    return PROVIDERS["log"]()
