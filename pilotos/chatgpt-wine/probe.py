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
        with subprocess.Popen(["/usr/lib/wine/wine64", str(executable)], cwd=executable.parent) as app:
            try:
                for _ in range(45):
                    time.sleep(1)
                    tree = subprocess.check_output(["xwininfo", "-root", "-tree"], text=True)
                    new = set(tree.splitlines()) - set(before.splitlines())
                    for line in new:
                        if re.search(r'"ChatGPT(?:[^"]*)"', line, re.IGNORECASE):
                            print("Janela com título ChatGPT detectada; login e uso ainda não testados.")
                            return 0
                    if app.poll() is not None and app.returncode != 0:
                        print(f"Wine encerrou com código {app.returncode}; nenhuma janela confirmada.")
                        return 1
                print("Nenhuma janela do ChatGPT confirmada em 45 s.")
                return 1
            finally:
                subprocess.run(["wineserver", "-k"], check=False, timeout=10)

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
