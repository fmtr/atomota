"""Mutable program state shared by the modules."""

from __future__ import annotations

from typing import TYPE_CHECKING

from decode_config.options import Options

if TYPE_CHECKING:
    from decode_config.models import Config

# options of the current run, replaced by the Options instance given to decode()
OPTIONS = Options()

# configuration data of the current run, filled in by decode()
CONFIG: Config = {}
