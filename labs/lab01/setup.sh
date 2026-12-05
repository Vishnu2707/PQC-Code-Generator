#!/bin/sh
set -eu
umask 077
mkdir -p certs
"${OPENSSL:-openssl}" req -x509 -newkey rsa:2048 -noenc -days 1 \
  -subj /CN=localhost -addext subjectAltName=DNS:localhost \
  -keyout certs/server.key -out certs/server.crt
