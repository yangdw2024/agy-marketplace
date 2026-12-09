#!/usr/bin/env python3
"""agy-market: Zero-schema-tax meta-CLI for discovering, diagnosing, and installing Antigravity Plugins + Agent CLIs."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any, Callable

VERSION = "1.2.1"
DEFAULT_REMOTE_BASE = "https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main"
ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE_PATH = ROOT / "marketplace.json"
CLIS_PATH = ROOT / "clis.json"


def _reconfigure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _ok(data: Any) -> dict[str, Any]:
    return {"ok": True, "data": data}


def _err(code: str, message: str, hint: str = "") -> dict[str, Any]:
    return {"ok": False, "error": {"code": code, "message": message, "hint": hint}}


def _fetch_remote_json(url: str, timeout: float = 10.0) -> dict[str, Any]:
    from urllib.parse import urlparse
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" and not (parsed.scheme == "http" and host in ("127.0.0.1", "localhost", "::1")):
        raise ValueError(f"Refusing non-HTTPS remote catalog URL: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": f"agy-market/{VERSION}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _load_catalog(root: Path | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    env_root = os.environ.get("AGY_MARKET_ROOT", "").strip()
    candidates: list[Path] = []
    if root is not None:
        candidates.append(root)
    if env_root:
        candidates.append(Path(env_root).expanduser().resolve())
    candidates.extend([ROOT, Path.cwd()])

    for base in candidates:
        mkt_p = base / "marketplace.json"
        if mkt_p.is_file():
            mkt = json.loads(mkt_p.read_text(encoding="utf-8"))
            clis_p = base / "clis.json"
            clis = json.loads(clis_p.read_text(encoding="utf-8")) if clis_p.is_file() else {"clis": []}
            return mkt, clis

    remote_base = os.environ.get("AGY_MARKET_BASE_URL", DEFAULT_REMOTE_BASE).rstrip("/")
    mkt = _fetch_remote_json(f"{remote_base}/marketplace.json")
    try:
        clis = _fetch_remote_json(f"{remote_base}/clis.json")
    except Exception:
        clis = {"clis": []}
    return mkt, clis


def _emit(payload: dict[str, Any], *, as_json: bool) -> None:
    _reconfigure_stdio()
    if as_json:
        sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    sys.stdout.flush()


def cmd_search(query: str, *, kind: str = "all", root: Path | None = None) -> dict[str, Any]:
    mkt, clis = _load_catalog(root)
    q = (query or "").strip().lower()
    cli_by_plugin = {c.get("plugin"): c for c in clis.get("clis", [])}

    plugins_out: list[dict[str, Any]] = []
    if kind in {"all", "plugin"}:
        for p in mkt.get("plugins", []):
            hay = " ".join([
                str(p.get("name", "")),
                str(p.get("description", "")),
                " ".join(p.get("keywords", [])),
                str((p.get("cli") or {}).get("entry", "")),
            ]).lower()
            if not q or q in hay:
                c = cli_by_plugin.get(p.get("name"))
                plugins_out.append({
                    "name": p.get("name"),
                    "version": p.get("version"),
                    "description": p.get("description"),
                    "cli_entry": (p.get("cli") or {}).get("entry") or (c or {}).get("name"),
                    "repository": p.get("repository"),
                })

    clis_out: list[dict[str, Any]] = []
    if kind in {"all", "cli"}:
        for c in clis.get("clis", []):
            hay = " ".join([
                str(c.get("name", "")),
                " ".join(c.get("aliases", [])),
                str(c.get("plugin", "")),
                str(c.get("summary", "")),
                " ".join(c.get("commands", [])),
            ]).lower()
            if not q or q in hay:
                clis_out.append(c)

    return _ok({
        "query": query,
        "kind": kind,
        "plugins_count": len(plugins_out),
        "clis_count": len(clis_out),
        "plugins": plugins_out,
        "clis": clis_out,
    })


def cmd_info(name: str, *, root: Path | None = None) -> tuple[int, dict[str, Any]]:
    mkt, clis = _load_catalog(root)
    key = (name or "").strip().lower()
    plugin = next((p for p in mkt.get("plugins", []) if str(p.get("name", "")).lower() == key), None)
    cli_entry = next(
        (
            c for c in clis.get("clis", [])
            if str(c.get("name", "")).lower() == key
            or key in [a.lower() for a in c.get("aliases", [])]
            or str(c.get("plugin", "")).lower() == key
        ),
        None,
    )
    if plugin is None and cli_entry is not None:
        plugin = next((p for p in mkt.get("plugins", []) if p.get("name") == cli_entry.get("plugin")), None)
    if plugin is None and cli_entry is None:
        return 1, _err("not_found", f"No plugin or CLI matched '{name}'.", "Run 'agy_market.py search --json' to list available entries.")
    return 0, _ok({"plugin": plugin, "cli": cli_entry})


def cmd_doctor(*, root: Path | None = None, plugins_dir: Path | None = None) -> dict[str, Any]:
    mkt, clis = _load_catalog(root)
    pdir = plugins_dir or (Path.home() / ".gemini" / "config" / "plugins")

    tooling = {
        bin_name: {"available": bool(shutil.which(bin_name)), "path": shutil.which(bin_name)}
        for bin_name in ("agy", "npm", "pip", "python", "node")
    }

    cli_status: list[dict[str, Any]] = []
    for c in clis.get("clis", []):
        bins = c.get("detect_binaries") or [c["name"]]
        found = {b: shutil.which(b) for b in bins if shutil.which(b)}
        cli_status.append({
            "name": c["name"],
            "plugin": c.get("plugin"),
            "catalog_version": c.get("version"),
            "installed": bool(found),
            "binaries": found,
            "json_flag": c.get("json_flag", "--json"),
        })

    plugin_status: list[dict[str, Any]] = []
    for p in mkt.get("plugins", []):
        pname = p["name"]
        manifest = pdir / pname / "plugin.json"
        installed_ver = None
        if manifest.is_file():
            try:
                installed_ver = json.loads(manifest.read_text(encoding="utf-8")).get("version")
            except Exception:
                installed_ver = "unknown"
        plugin_status.append({
            "name": pname,
            "catalog_version": p.get("version"),
            "installed": manifest.is_file(),
            "installed_version": installed_ver,
            "up_to_date": installed_ver == p.get("version") if installed_ver else False,
        })

    return _ok({
        "marketplace_version": (mkt.get("metadata") or {}).get("version"),
        "plugins_dir": str(pdir),
        "tooling": tooling,
        "plugins": plugin_status,
        "clis": cli_status,
    })


def cmd_install(
    name: str,
    *,
    mode: str = "auto",
    dry_run: bool = False,
    root: Path | None = None,
    run_fn: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> tuple[int, dict[str, Any]]:
    code, info = cmd_info(name, root=root)
    if code != 0:
        return code, info
    plugin = info["data"].get("plugin")
    cli_entry = info["data"].get("cli")

    planned: list[list[str]] = []
    if mode in {"auto", "plugin", "all"} and plugin:
        agy_bin = shutil.which("agy") or "agy"
        planned.append([agy_bin, "plugin", "install", f"{plugin['name']}@yangdw2024"])
    if mode in {"cli", "all"} and cli_entry:
        pkgs = cli_entry.get("packages") or {}
        if pkgs.get("pypi"):
            planned.append([sys.executable, "-m", "pip", "install", f"{pkgs['pypi']}[full]"])
        elif pkgs.get("npm"):
            npm_bin = "npm.cmd" if sys.platform == "win32" else "npm"
            planned.append([npm_bin, "install", "-g", pkgs["npm"]])

    if not planned:
        return 1, _err("nothing_to_install", f"No install steps matched mode='{mode}' for '{name}'.", "Try --mode all or --mode cli.")

    if dry_run:
        return 0, _ok({"dry_run": True, "target": name, "mode": mode, "commands": planned})

    results: list[dict[str, Any]] = []
    for cmd in planned:
        try:
            proc = run_fn(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            results.append({
                "cmd": cmd,
                "returncode": proc.returncode,
                "stdout": (proc.stdout or "")[-2000:],
                "stderr": (proc.stderr or "")[-2000:],
            })
            if proc.returncode != 0:
                return 1, _err("install_failed", f"Command failed ({proc.returncode}): {' '.join(cmd)}", (proc.stderr or proc.stdout or "").strip()[:300])
        except OSError as exc:
            return 1, _err("spawn_failed", str(exc), f"Ensure '{cmd[0]}' is installed and on PATH.")
    return 0, _ok({"dry_run": False, "target": name, "mode": mode, "results": results})


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS)

    p = argparse.ArgumentParser(prog="agy-market", description="Discover, inspect, and install yangdw2024 Antigravity Plugins + Agent CLIs.", parents=[common])
    p.add_argument("--version", action="version", version=f"agy-market {VERSION}")
    sub = p.add_subparsers(dest="_subcmd", required=True)

    ps = sub.add_parser("search", parents=[common], help="Search plugins and companion Agent CLIs.")
    ps.add_argument("query", nargs="?", default="")
    ps.add_argument("--kind", choices=["all", "plugin", "cli"], default="all")

    pi = sub.add_parser("info", parents=[common], help="Inspect full metadata for a plugin or CLI.")
    pi.add_argument("name")

    sub.add_parser("doctor", parents=[common], help="Check local agy/npm/pip tooling, installed plugins, and CLI binaries.")

    pin = sub.add_parser("install", parents=[common], help="Install or preview installation of a plugin/CLI.")
    pin.add_argument("name")
    pin.add_argument("--mode", choices=["auto", "plugin", "cli", "all"], default="auto")
    pin.add_argument("--dry-run", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    _reconfigure_stdio()
    raw = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in raw
    parser = build_parser()
    try:
        args = parser.parse_args(raw)
    except SystemExit as exc:
        code = int(exc.code) if isinstance(exc.code, int) else 2
        if code != 0 and as_json:
            _emit(_err("invalid_args", f"Argument error (exit {code})", "Run agy_market.py --help"), as_json=True)
        return code

    cmd = args._subcmd
    try:
        if cmd == "search":
            _emit(cmd_search(args.query, kind=args.kind), as_json=as_json)
            return 0
        if cmd == "info":
            code, payload = cmd_info(args.name)
            _emit(payload, as_json=as_json)
            return code
        if cmd == "doctor":
            _emit(cmd_doctor(), as_json=as_json)
            return 0
        if cmd == "install":
            code, payload = cmd_install(args.name, mode=args.mode, dry_run=args.dry_run)
            _emit(payload, as_json=as_json)
            return code
    except Exception as exc:
        if as_json:
            _emit(_err("catalog_error", str(exc), "Check network connectivity or set AGY_MARKET_ROOT."), as_json=True)
            return 1
        raise
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
