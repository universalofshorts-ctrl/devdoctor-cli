# DevDoctor CLI

Check a development machine before starting a project. One command shows which Python, Git and Node.js versions are available, whether a Python package is installed, and whether a local server can bind to a port.

**Python 3.10+** / No runtime dependencies / MIT

## Quick start

Run from a trusted directory with a trusted PATH. The default checks run the local Git and Node.js executables with `--version`.

```sh
git clone https://github.com/universalofshorts-ctrl/devdoctor-cli.git
cd devdoctor-cli
python devdoctor.py --package pip --port 8000
```

On Windows you can use `py` in place of `python`. On macOS or Linux, try `python3`. You can also download the source ZIP from [Releases](https://github.com/universalofshorts-ctrl/devdoctor-cli/releases) and run the script from the extracted folder.

Example from a Windows machine

```text
DevDoctor 0.1.0  |  Windows
[ OK] Python                  3.12.10
[ OK] PATH                    27 absolute entries
[ OK] Git                     2.56.0
[ OK] Node.js                 v26.14.0
[ OK] package pip             25.0.1
[ OK] TCP 127.0.0.1:8000      available
6/6 checks passed
```

## Common problems

| Question | Command |
| --- | --- |
| Is my virtual environment missing a package? | `python devdoctor.py --python-only --package requests --package pytest` |
| Can I run two local services? | `python devdoctor.py --port 3000 --port 8080` |
| Can I save a machine-readable report? | `python devdoctor.py --json > report.json` |
| How do I skip Git and Node.js? | `python devdoctor.py --python-only` |

To install the optional `devdoctor` command, activate a virtual environment and run `python -m pip install .` from this directory. Then try `devdoctor --help`.

## Reading the result

- **OK** means the check passed. **FIX** includes a suggested next step.
- Exit status `0` means all checks passed, `1` means a check failed and `2` means invalid arguments.
- PATH checks count empty and relative entries. They do not check every directory for existence.
- Package checks read distribution metadata in the running Python environment. They do not import packages or resolve dependencies.
- A port check briefly binds an IPv4 TCP socket on 127.0.0.1 and releases it immediately. Availability can change before your server starts.
- Reports omit full PATH values. Review package names, versions and ports before sharing a report.

## Development

Run `python -m unittest -v` from the repository root. See [Contributing](CONTRIBUTING.md), [Security](SECURITY.md) and [Release notes](CHANGELOG.md).

Maintained by [Asjad](https://github.com/universalofshorts-ctrl). Released under the [MIT license](LICENSE).
