"""The web app's Content-Security-Policy, written by deploy/nginx/web-csp.sh when the web container starts."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "deploy" / "nginx" / "web-csp.sh"
pytestmark = pytest.mark.skipif(shutil.which("sh") is None, reason="needs a POSIX shell")


def policy(tmp_path, **env) -> str:
    out = tmp_path / "csp.inc"
    env |= {"PATH": os.environ["PATH"], "CSP_FILE": str(out)}
    subprocess.run(["sh", str(SCRIPT)], env=env, check=True, capture_output=True)  # noqa: S603, S607
    return out.read_text()


def test_razorpay_is_allowed_only_when_configured(tmp_path):
    for env in ({}, {"PAYMENT_GATEWAY": "razorpay"}, {"RAZORPAY_KEY_ID": "rzp_test_x"},
                {"PAYMENT_GATEWAY": "fake", "RAZORPAY_KEY_ID": "rzp_test_x"}):  # fmt: skip
        text = policy(tmp_path, **env)
        assert "razorpay" not in text and "frame-src 'none'" in text
    text = policy(tmp_path, PAYMENT_GATEWAY="razorpay", RAZORPAY_KEY_ID="rzp_test_x")
    assert "script-src 'self' 'wasm-unsafe-eval' https://checkout.razorpay.com" in text
    assert "frame-src  https://api.razorpay.com" in text and "rzp_test_x" not in text
    assert "'unsafe-eval'" not in text


def test_only_host_names_are_taken_from_the_photo_setting(tmp_path):
    text = policy(tmp_path, PHOTO_HOSTS='img.example.com, bad";x,*,cdn.example.in')
    assert "img-src 'self' data: blob: https://img.example.com https://cdn.example.in;" in text
    assert text.count('"') == 2 and " *" not in text
