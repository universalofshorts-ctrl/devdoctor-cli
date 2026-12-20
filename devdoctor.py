"""Offline checks for a local development environment."""
import argparse
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import sys
from importlib import metadata

VERSION = "0.1.0"


def result(name, ok, detail, hint=""):
    return dict(check=name, ok=ok, detail=detail, hint="" if ok else hint)


def check_path():
    entries = os.environ.get("PATH", "").split(os.pathsep)
    empty = entries.count("")
    relative = sum(1 for item in entries if item and not os.path.isabs(item))
    if empty or relative:
        return result("PATH", False, f"{empty} empty, {relative} relative entries",
                      "Review PATH and use absolute directories for trusted tools.")
    return result("PATH", True, f"{len(entries)} absolute entries")


def check_tool(command, product):
    fix = f"Install {product} or add its bin directory to PATH, then reopen the terminal."
    path = shutil.which(command)
    if not path:
        return result(product, False, "not on PATH", fix)
    # Avoid running an executable picked up from the current project by accident.
    if not os.path.isabs(path) or Path(path).parent == Path.cwd():
        return result(product, False, "local or relative executable",
                      "Run from another folder and verify the tool's location.")
    try:
        proc = subprocess.run([path, "--version"], capture_output=True, text=True,
                              errors="replace", timeout=5, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return result(product, False, "timed out", f"Try {command} --version manually.")
    except OSError:
        return result(product, False, "could not start", fix)
    match = re.search(r"\b(v?\d+\.\d+(?:\.\d+)+)\b", proc.stdout)
    if proc.returncode or not match:
        return result(product, False, "version unavailable",
                      f"Check the output of {command} --version.")
    return result(product, True, match.group(1))


def check_package(name):
    label = f"package {name}"
    try:
        return result(label, True, metadata.version(name))
    except metadata.PackageNotFoundError:
        return result(label, False, "not installed",
                      "Activate the correct virtual environment and check your dependencies.")


def check_port(port):
    label = f"TCP 127.0.0.1:{port}"
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind(("127.0.0.1", port))
    except OSError:
        return result(label, False, "busy or unavailable",
                      "Choose another port or check local permissions and running services.")
    return result(label, True, "available")


def port_number(value):
    if not re.fullmatch(r"[0-9]{1,5}", value) or not 1 <= int(value) <= 65535:
        raise argparse.ArgumentTypeError("expected a port from 1 to 65535")
    return int(value)


def package_name(value):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?", value):
        raise argparse.ArgumentTypeError("use a distribution name such as requests")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"DevDoctor {VERSION}")
    parser.add_argument("--port", type=port_number, action="append", default=[],
                        help="test a loopback TCP port (repeatable)")
    parser.add_argument("--package", type=package_name, action="append", default=[],
                        help="look up an installed Python distribution (repeatable)")
    parser.add_argument("--python-only", action="store_true", help="skip Git and Node.js")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    args = parser.parse_args(argv)
    checks = [result("Python", True, platform.python_version()), check_path()]
    if not args.python_only:
        checks += [check_tool("git", "Git"), check_tool("node", "Node.js")]
    checks.extend(check_package(p) for p in dict.fromkeys(args.package))
    checks.extend(check_port(p) for p in dict.fromkeys(args.port))
    failures = sum(not row["ok"] for row in checks)
    if args.json:
        print(json.dumps(dict(version=VERSION, checks=checks, failures=failures), indent=2))
    else:
        print(f"DevDoctor {VERSION}  |  {platform.system()}")
        for row in checks:
            status = "OK" if row["ok"] else "FIX"
            print(f"[{status:>3}] {row['check']:<23} {row['detail']}")
            if row["hint"]:
                print(f"      -> {row['hint']}")
        print(f"{len(checks) - failures}/{len(checks)} checks passed")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
