FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    wine wine64 xvfb xauth x11-utils openbox x11vnc xterm fonts-liberation python3-minimal \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 tester
RUN apt-get update && apt-get install -y --no-install-recommends novnc websockify \
    && rm -rf /var/lib/apt/lists/*
RUN apt-get update && apt-get install -y --no-install-recommends scrot \
    && rm -rf /var/lib/apt/lists/*
COPY probe.py visual.sh public-preview.py /opt/chatgpt-wine/
COPY index.html /usr/share/novnc/index.html
USER 10001:10001
ENV HOME=/tmp XDG_CACHE_HOME=/tmp/cache XDG_CONFIG_HOME=/tmp/config WINEDEBUG=-all,+err WINEPREFIX=/tmp/wine-prefix WINEARCH=win64
ENTRYPOINT ["xvfb-run","-a","-s","-screen 0 1280x800x24 -nolisten tcp","python3","/opt/chatgpt-wine/probe.py"]
