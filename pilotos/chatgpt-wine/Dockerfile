FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    wine wine64 xvfb xauth x11-utils openbox x11vnc xterm novnc websockify fonts-liberation python3-minimal \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 tester
COPY probe.py visual.sh /opt/chatgpt-wine/
COPY index.html /usr/share/novnc/index.html
USER 10001:10001
ENV HOME=/tmp XDG_CACHE_HOME=/tmp/cache XDG_CONFIG_HOME=/tmp/config WINEDEBUG=-all,+err WINEPREFIX=/tmp/wine-prefix WINEARCH=win64
ENTRYPOINT ["xvfb-run","-a","-s","-screen 0 1280x800x24 -nolisten tcp","python3","/opt/chatgpt-wine/probe.py"]
