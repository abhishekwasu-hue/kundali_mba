#!/bin/sh
# Writes the web app's Content-Security-Policy at container start (nginx's /docker-entrypoint.d). Razorpay's hosts
# are in it only while the gateway is configured. Razorpay publishes no list of them: after the first test payment,
# look for violations in the browser console (docs/LAUNCH.md).
set -euf  # -f: a setting is never expanded into file names
out="${CSP_FILE:-/etc/nginx/csp.inc}"

script="" frame="" connect=""
if [ "${PAYMENT_GATEWAY:-}" = "razorpay" ] && [ -n "${RAZORPAY_KEY_ID:-}" ]; then
    script=" https://checkout.razorpay.com https://cdn.razorpay.com"
    frame=" https://api.razorpay.com https://checkout.razorpay.com"
    connect=" https://api.razorpay.com https://lumberjack.razorpay.com"
fi

# astrologer photos are fetched by the app itself; only plain host names are taken from the setting
images=""
for host in $(printf '%s' "${PHOTO_HOSTS:-}" | tr ',' ' '); do
    case "$host" in
        *[!A-Za-z0-9.-]*) echo "web-csp: skipped a PHOTO_HOSTS entry that is not a host name" >&2 ;;
        *) images="$images https://$host" ;;
    esac
done

# 'wasm-unsafe-eval': the app's renderer. fonts.gstatic.com: the engine's fallback fonts. wss: the call server.
policy="default-src 'self'; script-src 'self' 'wasm-unsafe-eval'$script; style-src 'self' 'unsafe-inline';"
policy="$policy img-src 'self' data: blob:$images; font-src 'self' data: https://fonts.gstatic.com;"
policy="$policy connect-src 'self' wss: https://fonts.gstatic.com$images$connect;"
policy="$policy media-src 'self' blob: mediastream:; worker-src 'self' blob:; frame-src ${frame:-'none'};"
policy="$policy object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
printf 'add_header Content-Security-Policy "%s" always;\n' "$policy" > "$out"
