import configparser
import io
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

import typer

app = typer.Typer()

config = configparser.ConfigParser()
logger = logging.getLogger(__name__)


@app.command()
def create(path: str):
    try:
        buf = io.StringIO()

        config["top"] = {"home": f"{sys.base_prefix}/bin"}
        config.write(buf)
        buf.seek(0)
        next(buf)

        Path(f"{path}").symlink_to(f"{sys.base_prefix}")
        with open(f"{path}/pyenv.cfg", "x") as file:
            file.write(buf.read())

        with open(f"{path}/bin/activate.sh", "w") as rsh:  # activation script
            rsh.write(f'''\
#!/bin/bash
env_path= "{path}/bin"
export PATH="$env_path:$PATH"
''')
        with open(f"{path}/deactivate.sh", "w") as rsh:  # deactivate script
            rsh.write(f"""\
PATH=$(echo "$PATH" | sed -e 's|{path}/bin:||g' -e 's|:{path}/bin||g')
export PATH
""")

    except FileExistsError as e:
        logger.exception("exception")
        logger.error(f"[FAILURE]: {e}")
    except Exception:
        logger.exception("[FAILURE]")

        shutil.rmtree(path)


@app.command()
def activate(path: str):
    return subprocess.run([f"{path}/bin/activate.sh"], check=True)


@app.command()
def deactivate(path: str):
    return subprocess.run([f"{path}/bin/deactivate.sh"], check=False)


if __name__ == "__main__":
    print(sys.prefix)
    print(sys.exec_prefix)
    print(sys.base_prefix)
    print(sys.base_exec_prefix)
    app()
