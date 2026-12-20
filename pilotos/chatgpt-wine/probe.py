import hashlib
import os
import pathlib
import re
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile

SOURCE = pathlib.Path("/input/ChatGPT-x64.msix")
EXPECTED = "c784cd8f3c195f21e593a54f6b918727a4b257af7b148655e08d5ada595d0bf4"

def probe():
    with SOURCE.open("rb") as handle:
        actual = hashlib.file_digest(handle, "sha256").hexdigest()
    if actual != EXPECTED:
        raise SystemExit("Hash diferente do manifesto oficial de distribuição; teste cancelado.")
    with tempfile.TemporaryDirectory(prefix="package-") as tmp, zipfile.ZipFile(SOURCE) as archive:
        root = pathlib.Path(tmp)
        if sum(item.file_size for item in archive.infolist()) > 2 * 1024**3:
            raise SystemExit("Pacote expandido acima do limite do piloto.")
        for item in archive.infolist():
            target = (root / item.filename).resolve()
            if not target.is_relative_to(root):
                raise SystemExit("Caminho inválido dentro do pacote.")
        manifest = ET.fromstring(archive.read("AppxManifest.xml"))
        paths = {
            app.attrib["Executable"].replace(chr(92), "/")
            for app in manifest.iter()
            if app.tag.rsplit("}", 1)[-1] == "Application" and "Executable" in app.attrib
        }
        matches = [p for p in paths if pathlib.PurePosixPath(p).name.lower() == "chatgpt.exe"]
        if len(matches) != 1:
            raise SystemExit("Executável principal ChatGPT.exe não identificado de forma única no manifesto.")
        executable = (root / matches[0]).resolve()
        if not executable.is_relative_to(root):
            raise SystemExit("Caminho de executável inválido.")
        archive.extractall(root)
        if not executable.is_file():
            raise SystemExit("Executável oficial não encontrado no pacote.")
        before = subprocess.check_output(["xwininfo", "-root", "-tree"], text=True)
        logdir = pathlib.Path(os.environ["HOME"])
        stdout = logdir / "chatgpt.stdout.log"
        stderr = logdir / "chatgpt.stderr.log"
        wrapper = logdir / "wine-launch.log"
        def windows_path(p):
            return "Z:" + str(p).replace("/", chr(92))
        command = (windows_path(executable) + " > " + windows_path(stdout)
                   + " 2> " + windows_path(stderr))
        failure = re.compile(r"Failed to (?:run Electron|launch Electron|bootstrap)|Error: open EBADF",
                             re.IGNORECASE)
        def read_logs():
            return "\n".join(p.read_text(errors="replace")[-6000:]
                             for p in (stdout, stderr, wrapper) if p.exists())
        with wrapper.open("wb") as console, subprocess.Popen(
            [os.environ.get("PILOT_WINE_BIN", "/usr/lib/wine/wine64"), "cmd", "/d", "/c", command],
            cwd=executable.parent, stdout=console, stderr=subprocess.STDOUT,
        ) as app:
            try:
                for attempt in range(55):
                    time.sleep(1)
                    tree = subprocess.check_output(["xwininfo", "-root", "-tree"], text=True)
                    new = set(tree.splitlines()) - set(before.splitlines())
                    logs = read_logs()
                    if failure.search(logs):
                        print(logs[-3500:])
                        print("Falha de inicialização: janela de erro não conta como sucesso.")
                        return 1
                    for line in new:
                        if attempt >= 12 and re.search(r'"ChatGPT(?:[^"]*)"', line, re.IGNORECASE):
                            print("Janela com título ChatGPT detectada; login e uso ainda não testados.", flush=True)
                            if os.environ.get("PILOT_KEEP_OPEN") == "1":
                                target = pathlib.Path("/tmp/chatgpt-frame.png")
                                temp = target.with_name("chatgpt-frame-next.png")
                                while app.poll() is None:
                                    shot = subprocess.run(["scrot", "--overwrite", str(temp)],
                                                          timeout=8, capture_output=True)
                                    if shot.returncode == 0 and temp.is_file():
                                        temp.replace(target)
                                    if failure.search(read_logs()):
                                        print("O aplicativo relatou uma falha após a abertura.", flush=True)
                                        return 1
                                    time.sleep(3)
                                return app.returncode or 0
                            return 0
                    if app.poll() is not None and app.returncode != 0:
                        print(read_logs()[-3500:])
                        print(f"Wine encerrou com código {app.returncode}; nenhuma janela confirmada.")
                        return 1
                print(read_logs()[-3500:])
                print("Nenhuma janela do ChatGPT confirmada em 55 s.")
                return 1
            finally:
                subprocess.run([os.environ.get("PILOT_WINESERVER", "wineserver"), "-k"], check=False, timeout=10)

if __name__ == "__main__":
    home = pathlib.Path(tempfile.mkdtemp(prefix="wine-home-", dir="/tmp"))
    os.environ.update(HOME=str(home), WINEPREFIX=str(home / ".wine"),
                      XDG_CACHE_HOME=str(home / ".cache"),
                      XDG_CONFIG_HOME=str(home / ".config"))
    with subprocess.Popen(["openbox"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as wm:
        try:
            raise SystemExit(probe())
        finally:
            wm.terminate()
