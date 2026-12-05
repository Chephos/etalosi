# etalosi

this is my attempt at learning how the python virtual environment works.

it does the basics:

- creates virtual environment
- activates virtual environment
- installs third party modules
- deactivates virtual environment

how to use:

- clone the repo
- install [uv](https://docs.astral.sh/uv/getting-started/installation/)
- install [typer](https://typer.tiangolo.com/tutorial/install/)
- to create the virtual environment:
  ```shell
  efosa@meshin:~$ typer main.py run <name_of_environment>
  ```
- to activate the environment:
  ```shell
  efosa@meshin:~$ source <name_of_environment>/bin/activate.sh
  ```
- to deactivate the environment:
  ```shell
   efosa@meshin:~$ source <name_of_environment>/bin/deactivate.sh
  ```
- to install modules, use pip.
