import configparser
import io
import logging
import os
import shutil
import sys

import typer

app = typer.Typer()

config = configparser.ConfigParser()
logger = logging.getLogger(__name__)


@app.command()
def create(path: str):
    try:
        os.mkdir(path)
        os.mkdir(f"{path}/bin")
        os.mkdir(f"{path}/lib")

        buf = io.StringIO()

        config["top"] = {"home": f"{sys.prefix}/bin"}
        config.write(buf)
        buf.seek(0)
        next(buf)

        with open(f"{path}/pyenv.cfg", "x") as file:
            file.write(buf.read())
    except FileExistsError as e:
        logger.error(f"[FAILURE]: {e}")
    except Exception:
        logger.exception("[FAILURE]")

        shutil.rmtree(path)


if __name__ == "__main__":
    app()
