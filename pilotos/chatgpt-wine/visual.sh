#!/bin/sh
set -eu
test -r /run/vnc-password
test "$(id -u)" -ne 0
openbox >/tmp/openbox.log 2>&1 &
xterm -title "Piloto Wine - Openbox" -geometry 80x24+40+35 -e sh -c 'printf "Interface do piloto Wine pronta.\nChatGPT ainda precisa do pacote oficial.\n"; exec sh' &
x11vnc -norc -display "$DISPLAY" -auth "$XAUTHORITY" -rfbport 5900 -passwdfile /run/vnc-password -localhost -forever -shared &
exec websockify --web=/usr/share/novnc 0.0.0.0:6080 127.0.0.1:5900
