#!/usr/bin/env bash
set -eu
cd build
cp 404/index.html 404.html

# Static equivalents of the legacy routes in nginx.conf.
redirect() {
  local url="${BASE_PATH:-}/$2"
  mkdir -p "$1"
  cat > "$1/index.html" <<EOF
<!doctype html><html lang="pl"><meta charset="utf-8">
<title>Przekierowanie</title><meta http-equiv="refresh" content="0;url=$url">
<a href="$url">Przejdź do strony klubu</a></html>
EOF
}

redirect calendar treningi/
redirect about klub/
redirect contact kontakt/
redirect 'contact ' kontakt/
redirect posts klub/
redirect gallery klub/
redirect posts/a5nl5fclg3df38r klub/#jubileusz
redirect blog/a5nl5fclg3df38r klub/#jubileusz
