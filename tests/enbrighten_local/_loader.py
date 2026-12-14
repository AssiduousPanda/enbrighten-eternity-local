"""Test package loader that allows importing pure-Python submodules without Home Assistant."""

from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path
import sys
import types

COMPONENT_DIR = Path(__file__).resolve().parents[2] / "custom_components" / "enbrighten_local"
PKG_NAME = "custom_components.enbrighten_local"


def ensure_package_stub() -> None:
    """Register lightweight package stubs so relative imports work without HA installed."""
    if "custom_components" not in sys.modules:
        cc_pkg = types.ModuleType("custom_components")
        cc_pkg.__path__ = [str(COMPONENT_DIR.parent)]
        sys.modules["custom_components"] = cc_pkg

    if PKG_NAME not in sys.modules:
        pkg = types.ModuleType(PKG_NAME)
        pkg.__path__ = [str(COMPONENT_DIR)]
        sys.modules[PKG_NAME] = pkg


def load_submodule(name: str):
    """Load a submodule from custom_components.enbrighten_local."""
    ensure_package_stub()
    full_name = f"{PKG_NAME}.{name}"
    if full_name in sys.modules:
        return sys.modules[full_name]
    spec = importlib.util.spec_from_file_location(full_name, COMPONENT_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[full_name] = mod
    spec.loader.exec_module(mod)
    return mod
