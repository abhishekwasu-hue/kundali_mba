# Sourced by the setup scripts: read and write .env the way docker compose reads it.
# A plain value stays as it is. One with other characters (a password with $, # or a quote) is quoted, because
# compose would otherwise replace "$word", cut the value at " #" or refuse the whole file.
_unquote() {
  local text=$1
  if [[ "$text" == \'*\' && ${#text} -ge 2 ]]; then
    text=${text:1:${#text}-2}
  elif [[ "$text" == \"*\" && ${#text} -ge 2 ]]; then
    text=$(sed -e 's/\\\([\\"$]\)/\1/g' <<<"${text:1:${#text}-2}")
  fi
  printf '%s' "$text"
}
_quote() {
  if [[ "$1" =~ ^[A-Za-z0-9_@%+=:,./-]*$ ]]; then
    printf '%s' "$1"
  elif [[ "$1" != *\'* && "$1" != *\\* ]]; then
    printf "'%s'" "$1"  # nothing is replaced between single quotes
  else
    printf '"%s"' "$(sed -e 's/[\\"$]/\\&/g' <<<"$1")"
  fi
}
value() { _unquote "$(grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- || true)"; }
put() {  # put NAME VALUE
  if ! grep -q "^$1=" .env; then
    [[ -z "$(tail -c1 .env)" ]] || echo >>.env
    echo "$1=" >>.env
  fi
  local text
  text=$(NAME="$1" VALUE="$(_quote "$2")" awk 'BEGIN { n = ENVIRON["NAME"] "=" } index($0, n) == 1 { print n ENVIRON["VALUE"]; next } { print }' .env)
  printf '%s\n' "$text" >.env
}
ask() {  # ask NAME "question" [secret]
  [[ -n "$(value "$1")" && "$(value "$1")" != "kundli.example.com" ]] && return 0
  local answer
  if [[ "${3:-}" == secret ]]; then IFS= read -rsp "$2: " answer; echo; else read -rp "$2: " answer; fi
  put "$1" "$answer"
}
ask_mail() {
  ask SMTP_HOST "SMTP server for sign-in codes"
  ask SMTP_PORT "SMTP port (587 or 465)"
  ask SMTP_USER "SMTP user"
  ask SMTP_PASSWORD "SMTP password" secret
  ask SMTP_FROM "Sender address"
}
check_mail() {  # a test mail to the first admin; without working mail nobody can sign in, the owner included
  echo "== Test mail to the admin address =="
  local again name
  until docker compose exec -T api python -m backend.tools.check_mail </dev/null; do
    [[ -t 0 ]] || { echo "WARNING: mail does not work, so nobody can sign in. Correct SMTP_* in .env and run again."; return 0; }
    read -rp "Mail does not work, so nobody can sign in. Enter the SMTP settings again? [y/N]: " again
    [[ "$again" == [yY]* ]] || { echo "Correct SMTP_* in .env and run this script again."; return 0; }
    for name in SMTP_HOST SMTP_PORT SMTP_USER SMTP_PASSWORD SMTP_FROM; do put "$name" ""; done
    ask_mail
    docker compose up -d --no-build --wait
  done
}
