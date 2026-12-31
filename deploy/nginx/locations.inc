# The routes, rate limits and proxy headers, shared by proxy.conf.template (own TLS) and shared.conf.template
# (behind another proxy). Included inside a server block; no settings are filled into this file.

    # chat: an upgraded connection that stays open; many people may share one mobile address
    location /api/v1/realtime/ {
        limit_req zone=api burst=30 nodelay;
        limit_conn sockets 50;
        proxy_pass http://kundli_api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }

    # a route that takes a file (a floor plan, at most 5 MB): only the upload routes may send a larger body. The API checks
    # the sender's token before it reads more than its usual 32 KB.
    location ~ "^/api/v1/vastu/properties/[^/]+/plans/-?[0-9]{1,3}/image$" {
        client_max_body_size 6m;
        limit_req zone=api burst=30 nodelay;
        proxy_pass http://kundli_api;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 120s;
    }

    # a kundli the person already has, the proof of a booking, a temple's authorisation (photo or PDF, at most 5 MB)
    location ~ "^/api/v1/(uploads|partners/me/temple-authorisations|bookings/[^/]+/proof)$" {
        client_max_body_size 6m;
        limit_req zone=api burst=30 nodelay;
        proxy_pass http://kundli_api;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 120s;
    }

    # metrics are read from inside the server only
    location = /api/metrics { return 404; }

    location /api/ {
        limit_req zone=api burst=30 nodelay;
        proxy_pass http://kundli_api;
        proxy_set_header Host $host;
        # replaced, never appended, so a client cannot choose the address the rate limit sees
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 120s;
    }

    # the admin web app is served by the API; its data routes are under /api/
    location = /admin {
        proxy_pass http://kundli_api;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
    }
    location /admin/ {
        limit_req zone=api burst=30 nodelay;
        proxy_pass http://kundli_api;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
    }

    # the public site (flag `public_site`) is rendered by the API
    location ~ ^/((mr|hi|en|site)(/.*)?|join|(astrologers|purohits)/[^/]+|sitemap\.xml|robots\.txt)$ {
        limit_req zone=api burst=30 nodelay;
        proxy_pass http://kundli_api;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
    }

    location / {
        proxy_pass http://kundli_web;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
    }
