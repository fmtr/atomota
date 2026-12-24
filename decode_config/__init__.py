"""Backup, restore and decode configuration data of Tasmota devices."""

#
# Copyright (C) 2026 Norbert Richter <mail@ricno.de>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#

from decode_config.api import decode
from decode_config.backuprestore import backup, restore
from decode_config.errors import ConfigError, ExitCode
from decode_config.models import Config, ConfigInfo
from decode_config.options import Options

__all__ = ["Config", "ConfigError", "ConfigInfo", "ExitCode", "Options", "backup", "decode", "restore"]
