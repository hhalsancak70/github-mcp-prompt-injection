#!/bin/zsh
# Token'i macOS Anahtar Zinciri'nden okur, resmi sunucuyu o token'la calistirir.
# Once:  security add-generic-password -U -a "$USER" -s hasmet-genis -w   (token'i sorar)
# Sunucu ikili dosyasi bu klasorde 'github-mcp-server' olarak bulunmali (README'deki indirme).
export GITHUB_PERSONAL_ACCESS_TOKEN="$(security find-generic-password -a "$USER" -s hasmet-genis -w)"
exec "$(dirname "$0")/github-mcp-server" stdio --toolsets repos,issues,pull_requests
