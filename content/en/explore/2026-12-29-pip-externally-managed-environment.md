---
type: explore
series: error-finder
title: "pip error: externally-managed-environment? Find the cause and fix"
slug: pip-externally-managed-environment
date: 2026-12-29
description: When pip install stops with error externally-managed-environment, four questions narrow the cause and show the first fix. With Ubuntu 24.04 output.
keyword: pip externally-managed-environment
tags: [python, pip, venv, error, ubuntu]
stack: [Python 3.12.3, pip 24.0, pipx 1.22.0, uv 0.11.32, Ubuntu 24.04]
sources:
  - https://packaging.python.org/en/latest/specifications/externally-managed-environments/
  - https://peps.python.org/pep-0668/
  - https://docs.python.org/3/library/venv.html
  - https://pipx.pypa.io/latest/
  - https://pipx.pypa.io/latest/how-to/install-pipx.html
  - https://www.sudo.ws/docs/man/sudoers.man/
  - https://docs.docker.com/reference/dockerfile/
  - https://github.com/astral-sh/uv/blob/0.11.32/crates/uv-python/src/managed.rs
  - https://docs.astral.sh/uv/pip/environments/
  - https://docs.astral.sh/uv/reference/cli/
  - https://docs.astral.sh/uv/guides/tools/
  - https://pythonspeed.com/articles/activate-virtualenv-dockerfile/
  - https://docs.brew.sh/Language-Runtimes-and-Packages
  - https://github.com/Homebrew/homebrew-core/blob/HEAD/Formula/p/python@3.14.rb
source_sha: 078dad91becb
---

![Answer four questions to narrow down the cause of externally-managed-environment and the first step to try](widget:finder)

If in doubt, leave the OS Python alone: create a {{virtual environment|A per-project place for Python packages. You can delete and recreate it without affecting the OS}} and install there.

## What the error message means

It is a refusal that says "packages for this Python are managed by another tool, not pip". pip is not broken.

On Ubuntu and Debian, some of the OS's own commands run on Python. If pip rewrites the same location, those commands can break. So the distributor places a marker file named `EXTERNALLY-MANAGED`, and pip stops when it sees it.

It stops when both of these are true.

- You are running pip outside a virtual environment
- The marker file is in that Python's {{standard library|The set of modules that come with Python from the start}} folder

Inside a virtual environment it does not stop, even with the same marker.

## Causes and first steps

The answers are checked against the table from the top down.

| Matching answer | Cause | Try first | Basis |
|---|---|---|---|
| Created a virtual environment | The outside pip is running | `.venv/bin/python -m pip install PACKAGE`. If made with `uv venv`, `uv pip install PACKAGE` | Reproduced by us (not checked in a container) |
| Inside a container | The container OS has the marker too | Create a virtual environment in the Dockerfile and put it first on PATH | From official docs |
| It said managed by uv | You tried to change a Python installed by {{uv|A tool that handles installing Python itself and packages}} | `uv venv`, then `uv pip install PACKAGE`. For a command-line tool, `uv tool install PACKAGE` | Reproduced by us |
| It said brew install | You tried to change the Python from {{Homebrew|A tool for installing software, used mainly on macOS}} | Create a virtual environment and install there | From official docs |
| You want a command-line tool | You tried to put it into the OS Python | Install it with {{pipx|A tool that installs each Python command-line program into its own virtual environment}} | Reproduced by us |
| None of the above | You tried to install straight into the OS Python | Create a virtual environment and install there | Reproduced by us |

If the version your OS ships is enough, you can also install it with {{apt|The command for installing OS software on Ubuntu and Debian}}, as in `sudo apt install python3-requests`. Many names start with `python3-`, and the version may be older than on PyPI.

## Output we reproduced

We checked on December 29, 2026 with Python 3.12.3 and pip 24.0 on Ubuntu 24.04.5. `python3` in this environment points to another version, so we ran it as `python3.12`.

This is the first part of the output when run outside a virtual environment.

```text
$ python3.12 -m pip install cowsay
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
    python3-xyz, where xyz is the package you are trying to
    install.
```

Adding `--user` stopped with the same error.

The confusing case is when it appears even after you create a virtual environment. You can tell which pip is running from what follows from in the `--version` output.

```text
$ python3.12 -m pip --version
pip 24.0 from /usr/lib/python3/dist-packages/pip (python 3.12)

$ .venv/bin/python -m pip --version
pip 24.0 from /tmp/pipdemo/.venv/lib/python3.12/site-packages/pip (python 3.12)
```

The first is the OS one, so it stops; with the second, the install worked. Even if you activate in one shell, a separately opened shell goes back to the OS pip. Each `RUN` in a Dockerfile is also a separate shell, so activation does not carry to the next `RUN`.

Also, an environment made with `uv venv` does not contain pip. Even after activating it, typing `pip` ran the outside pip and gave the same error. Writing the path directly then failed because there was no pip. Switching to `uv pip` installed it.

```text
$ .venv/bin/python -m pip install cowsay
/tmp/fix1/a/.venv/bin/python: No module named pip

$ uv pip install cowsay
 + cowsay==6.1
```

With a Python installed by uv, a line in the middle of the message differs.

```text
╰─> This Python installation is managed by uv and should not be modified.
```

We did not reproduce the container or Homebrew cases. The tool marks them as "From official docs". We checked pipx with version 1.22.0 installed in its own virtual environment, not from apt.

## Workarounds to avoid

The error message also mentions an escape hatch, `--break-system-packages`. With it the install proceeds, but what you add later may be loaded ahead of the libraries OS commands use. The spec also asks that the option have a name that conveys the danger.

Deleting the marker file is the same. The check disappears every time, so you install without noticing.

In a container you can rebuild, the impact is smaller. Even so, the PEP 668 authors write that using a virtual environment is better.

## Preventing it from happening again

- When you start a project, run `python3 -m venv .venv` first.
- Writing `.venv/bin/python -m pip` instead of `pip` keeps you from installing into the wrong place. This also suits runbooks and scripts.
- If you create it with `uv venv`, install with `uv pip install` too. If you also want pip, create it with `uv venv --seed` and pip is included.
- List the packages you use in `requirements.txt`, and you can recreate the virtual environment after deleting it.

For an example that sets up a virtual environment with uv, see the steps in [Deterministic torrent infohash: why values drift, measured](/articles/deterministic-torrent-infohash-open-weight-models).

## Summary

- First check which pip is running with `pip --version`.
- Use a virtual environment for your own code, and pipx for programs you run as commands.

## References

- [Externally Managed Environments (Python specification)](https://packaging.python.org/en/latest/specifications/externally-managed-environments/)
- [PEP 668](https://peps.python.org/pep-0668/)
- [Python docs: venv](https://docs.python.org/3/library/venv.html)
- [pipx](https://pipx.pypa.io/latest/)
- [Installing pipx](https://pipx.pypa.io/latest/how-to/install-pipx.html)
- [sudoers (secure_path)](https://www.sudo.ws/docs/man/sudoers.man/)
- [Dockerfile reference (ENV)](https://docs.docker.com/reference/dockerfile/)
- [uv 0.11.32 source (marker file message)](https://github.com/astral-sh/uv/blob/0.11.32/crates/uv-python/src/managed.rs)
- [uv: using Python environments](https://docs.astral.sh/uv/pip/environments/)
- [uv: command reference (--break-system-packages, --seed)](https://docs.astral.sh/uv/reference/cli/)
- [uv: installing tools (uv tool install)](https://docs.astral.sh/uv/guides/tools/)
- [Activating a virtualenv in a Dockerfile (Python⇒Speed)](https://pythonspeed.com/articles/activate-virtualenv-dockerfile/)
- [Homebrew: languages and packages](https://docs.brew.sh/Language-Runtimes-and-Packages)
- [Homebrew python@3.14 (marker file message)](https://github.com/Homebrew/homebrew-core/blob/HEAD/Formula/p/python@3.14.rb)
