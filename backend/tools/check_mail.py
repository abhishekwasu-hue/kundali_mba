"""Send a test mail to the first admin address with the configured SMTP relay. Exit code 1 when it does not work.
The setup scripts run it in the api container:  python -m backend.tools.check_mail"""

import smtplib
import sys

from backend.app.config import get_settings
from backend.app.mail import send_notice


def main() -> int:
    settings = get_settings()
    address = settings.admin_emails.split(",")[0].strip()
    if not settings.smtp_host or not address:
        print("SMTP_HOST or ADMIN_EMAILS is empty.")
        return 1
    try:
        send_notice(address, "Kundli: test mail", "The mail settings of your Kundli server work.")
    except smtplib.SMTPAuthenticationError:
        print("The mail server refused the user name or the password.")
        return 1
    except (OSError, smtplib.SMTPException, ValueError) as error:  # the text may name an address: only the kind
        print(f"The test mail was not sent: {type(error).__name__}. Check the server, the port and the sender address.")
        return 1
    print("Sent. Check that it arrived in the admin's mailbox (and is not in spam).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
