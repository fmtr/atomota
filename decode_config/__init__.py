"""Backup, restore and decode configuration data of Tasmota devices."""

#
# The notice of the original work, kept as its author wrote it:
#
#     decode-config.py - Backup/Restore Tasmota configuration data
#
#     Copyright (C) 2026 Norbert Richter <mail@ricno.de>
#
#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.
#
#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.
#
#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
# The LICENSE file and the package metadata of the original project grant the
# GNU Lesser General Public License, version 3 or later, and this fork is
# distributed under that license. See LICENSE.
#
# This is a modified version of the original work, changed in 2026. The
# modifications are listed in NOTICE and are Copyright (C) 2026 Edward Brown.
#

from decode_config.api import decode
from decode_config.backuprestore import backup, restore
from decode_config.errors import ConfigError, ExitCode
from decode_config.models import Config, ConfigInfo
from decode_config.options import Options

__all__ = ["Config", "ConfigError", "ConfigInfo", "ExitCode", "Options", "backup", "decode", "restore"]
