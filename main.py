import configparser
import io
import logging
import os
import pprint
import shutil
import subprocess
import sys
import venv
from types import SimpleNamespace

import typer

app = typer.Typer()

config = configparser.ConfigParser()
logger = logging.getLogger(__name__)


def prepare_context(directory):
    base_python_interpreter = sys._base_executable

    base_python_binary_directory, base_python_intepreter_name = os.path.split(
        base_python_interpreter
    )
    python_version_info = sys.version_info
    path = os.path.abspath(directory)
    return SimpleNamespace(
        base_python_interpreter=base_python_interpreter,
        base_python_binary_directory=base_python_binary_directory,
        base_python_intepreter_name=base_python_intepreter_name,
        python_version_info=python_version_info,
        env_directory=directory,
        env_path=path,
    )


def create_directories(context):
    python_version_info = sys.version_info
    path = context.env_path
    python_version_info = context.python_version_info
    os.mkdir(path)
    os.mkdir(f"{path}/bin")
    os.mkdir(f"{path}/include")
    os.makedirs(
        f"{path}/lib/python{python_version_info.major}.{python_version_info.minor}/site-packages"
    )


def setup_python(context):

    python_version_info = context.python_version_info
    base_python_binary_directory = context.base_python_binary_directory
    base_python_intepreter_name = context.base_python_intepreter_name
    path = context.env_path
    os.symlink(
        f"{base_python_binary_directory}/{base_python_intepreter_name}",  # symlink the base interpreter into the directory
        f"{path}/bin/{base_python_intepreter_name}",
    )
    os.symlink(
        f"{base_python_binary_directory}/{base_python_intepreter_name}",
        f"{path}/bin/{base_python_intepreter_name}{python_version_info.major}",
    )
    os.symlink(
        f"{base_python_binary_directory}/{base_python_intepreter_name}",
        f"{path}/bin/{base_python_intepreter_name}{python_version_info.major}.{python_version_info.minor}",
    )


def setup_configuration(context):

    base_python_binary_directory = context.base_python_binary_directory
    path = context.env_path
    python_version_info = context.python_version_info
    with open(f"{path}/pyvenv.cfg", "w") as file:
        file.write(f"home = {base_python_binary_directory}\n")
        file.write("include-system-site-packages = false\n")
        file.write("version = %d.%d.%d\n" % python_version_info[:3])


def setup_scripts(context):
    path = context.env_path
    with open(f"{path}/bin/activate.sh", "w") as rsh:  # activation script
        rsh.write(f'''\
    #!/bin/bash
    VIRTUAL_ENV={path}
    export VIRTUAL_ENV

    env_path="{path}/bin"
    export PATH="$env_path:$PATH"

    VIRTUAL_ENV_PROMPT={context.env_directory}
    export VIRTUAL_ENV_PROMPT
    ''')

    with open(f"{path}/bin/deactivate.sh", "w") as rsh:  # deactivate script
        rsh.write(f"""\
    #!/bin/bash
    PATH=$(echo "$PATH" | sed -e 's|{path}/bin:||g' -e 's|:{path}/bin||g')
    export PATH
    """)
    os.chmod(f"{path}/bin/activate.sh", 0o755)
    os.chmod(f"{path}/bin/deactivate.sh", 0o755)


def setup_pip(context):
    subprocess.run(
        [
            f"{context.env_path}/bin/{context.base_python_intepreter_name}",
            "-m",
            "ensurepip",
            "--upgrade",
            "--default-pip",
        ],
        check=True,
    )


@app.command()
def create(directory: str):
    try:
        context = prepare_context(directory)
        create_directories(context)
        setup_python(context)
        setup_configuration(context)
        setup_scripts(context)
        setup_pip(context)

    except FileExistsError as e:
        logger.exception("exception")
        logger.error(f"[FAILURE]: {e}")

        raise
    except Exception:
        logger.exception("[FAILURE]")
        shutil.rmtree(directory)


if __name__ == "__main__":
    app()
