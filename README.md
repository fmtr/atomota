# decode-config

Decode, back up and restore the configuration data of devices running [Tasmota](https://github.com/arendst/Tasmota).

Tasmota keeps its configuration in a binary block that is scrambled and guarded by two checksums. This package reads that block from a device or a file, decodes it into an ordinary Python mapping, and encodes a mapping back into a block that a device accepts.

!!! note "A library, not a command"

    This repository is a fork of [tasmota/decode-config](https://github.com/tasmota/decode-config), restructured as a Python package. The upstream command line interface, its argument parser and its console reporting have been removed: every operation is a function call. See [Differences from upstream](#differences-from-upstream).

## Install

The package needs Python 3.12 to 3.14, and pulls in `corio`, `requests` and `paho-mqtt`.

```bash
pip install -e .
```

## Read a configuration

```python
from decode_config import Options, decode

config = decode(Options(source="tasmota-4281"))

print(config["info"].version)
print(config["groupmapping"]["friendlyname"])
```

`decode()` loads the data, decrypts it, checks both checksums and identifies the Tasmota version and platform. It returns the mapping described under [The configuration mapping](#the-configuration-mapping).

## Write a configuration

`backup()` writes the data to a file, `restore()` pushes data from a file back to the source.

```python
from decode_config import Options, backup, decode, restore

config = decode(Options(source="http://tasmota-4281"))

backup("backup-@f.json", "json", config)
restore("backup-@f.json", "json", config)
```

!!! important "Call decode() first"

    `backup()` and `restore()` use the options and the device information that `decode()` stores, so `decode()` has to run first, with the source you intend to write to.

`restore()` compares the new data with the data already in the source and returns `False` without touching the source when they are equal. Set `forcerestore` to write anyway.

## Sources

The `source` option selects where configuration data is read from and written to.

| Source | Example |
|:-------|:--------|
| Tasmota device over its web server | `http://tasmota-4281`, `192.168.1.20` |
| Tasmota device over an MQTT broker | `mqtt://192.168.1.10/tasmota_4281` |
| Configuration file | `backup.dmp`, `file:///tmp/backup.dmp` |

An address without a scheme is treated as a file when it names an existing file, and as a device otherwise. `https` and `mqtts` use the encrypted transports.

## Options

`Options` is a `corio.dm.Base` model, so it can also be built from a dict or JSON.

### Transport

| Field | Default | Meaning |
|:------|:--------|:--------|
| `source` | `None` | Device address or file to work on |
| `port` | `None` | HTTP or MQTT port, taken from the source when unset |
| `username` | `"admin"` | Tasmota web or MQTT broker user |
| `password` | `None` | Tasmota web or MQTT broker password |
| `fulltopic` | `""` | Tasmota MQTT fulltopic |
| `keepalive` | `60` | MQTT keepalive timeout in seconds |
| `cafile` | `None` | Certificate authority file enabling MQTT TLS |
| `certfile` | `None` | PEM encoded MQTT client certificate |
| `keyfile` | `None` | PEM encoded MQTT client private key |
| `insecure` | `False` | Do not verify the hostname of the MQTT server certificate |

### Reading and writing

| Field | Default | Meaning |
|:------|:--------|:--------|
| `extension` | `True` | Append the file type extension to backup and restore names |
| `dryrun` | `False` | Simulate every write to the source |
| `forcerestore` | `False` | Restore even when the data is unchanged |
| `forceversion` | `False` | Decode data newer than the newest supported Tasmota version |
| `filter` | `None` | Limit the decoded data to these command groups |

### Output

| Field | Default | Meaning |
|:------|:--------|:--------|
| `jsonsort` | `True` | Sort the JSON output by key |
| `jsonindent` | `None` | Indent level of the pretty printed JSON |
| `jsoncompact` | `False` | Write the JSON without whitespace |
| `jsonheader` | `True` | Keep the `header` key in the JSON output |
| `jsonhidepw` | `False` | Replace the passwords of the decoded data |
| `verbose` | `False` | Report every step |
| `debug` | `False` | Trace the MQTT protocol and validate the settings templates |

## The configuration mapping

`decode()` returns a `Config` with the data of the source.

| Key | Type | Contents |
|:----|:-----|:---------|
| `encode` | bytes | Raw scrambled data as read, including any file header and appended settings files |
| `header` | bytes or `None` | Tar header of the appended settings files, when present |
| `decode` | bytearray | Settings block with the scrambling removed |
| `info` | `ConfigInfo` | Hardware, Tasmota version, and the template version and size used |
| `valuemapping` | dict | Every field of the configuration, with raw values |
| `groupmapping` | dict | The same data grouped by command, with the values the functions produce |

`groupmapping` is the one to read and edit. Its keys follow the variable names of the Tasmota sources in [tasmota_types.h](https://github.com/arendst/Tasmota/blob/development/tasmota/include/tasmota_types.h), not the names of the Tasmota web commands, but they are close enough to recognise. Multi-part settings such as `sta_ssid` and `friendlyname` are lists.

Both mappings also carry a `header` entry with the size, version, checksums and timestamp of the block, and a `settings` entry with the driver configuration files when the source carries them.

`filter` narrows `groupmapping` to the given command groups, for example `Options(source=..., filter=["Wifi", "Mqtt"])`. `valuemapping` is always complete, since the converters of the second pass need the values of the fields that were filtered out.

## File formats

`backup()` and `restore()` accept the format name `"dmp"`, `"bin"` or `"json"`. An extension on the file name overrules the format argument, so `backup("out.json", "dmp", config)` writes JSON.

| Format | Contents | Partial restore |
|:-------|:---------|:---------------|
| `dmp` | The original Tasmota format: scrambled binary, byte for byte what a device produces | No |
| `bin` | The same block decrypted, with a format marker appended | No |
| `json` | The grouped mapping as plain text, readable and editable | Yes |

Only JSON can carry a subset of the configuration. A JSON file that leaves out fields restores the rest unchanged, because the missing fields are taken from the data `decode()` already read.

### Backup file names

File names passed to `backup()` and `restore()` may contain placeholders that are filled from the configuration:

| Placeholder | Replaced by |
|:------------|:------------|
| `@v` | Tasmota version |
| `@f` | Friendly name |
| `@d` | Device name |
| `@h` | Host name |
| `@H` | Host name read from a http source |
| `@F` | File name requested from a mqtt source |
| `@t` | MQTT topic |

## Tasmota commands

The mapping can be turned into the Tasmota commands that would set the same values. This is useful for devices whose configuration you want to change through the console instead of by replacing the whole block.

```python
from decode_config.mapping import mapping2cmnd

for group, commands in mapping2cmnd(config).items():
    print(f"# {group}")
    print("\n".join(commands))
```

The keys are the Tasmota command groups. Each group holds the commands for its settings, with duplicates removed. Upstream could collapse repeated commands such as `SetOption` into a single `Backlog`; that was a command line option and is not part of the API, so join the commands yourself if you want a `Backlog`.

To write the mapping as JSON yourself, use `get_jsonstr()` from `decode_config.formats`. It applies the `jsonsort`, `jsonindent`, `jsoncompact` and `jsonheader` options of an `Options` instance.

## Errors

Every failure raises `ConfigError`, which carries an `ExitCode` naming the kind of failure and a `message` with the detail.

```python
from decode_config import ConfigError, ExitCode, Options, decode

try:
    config = decode(Options(source="tasmota-4281"))
except ConfigError as err:
    if err.status is ExitCode.UNSUPPORTED_VERSION:
        config = decode(Options(source="tasmota-4281", forceversion=True))
    else:
        raise
```

| ExitCode | Raised when |
|:---------|:------------|
| `ARGUMENT_ERROR` | No source was given |
| `FILE_NOT_FOUND` | The restore file does not exist |
| `DATA_SIZE_MISMATCH` | The data is smaller than the header announces |
| `DATA_CRC_ERROR` | A checksum of the data does not match |
| `UNSUPPORTED_VERSION` | No settings template matches the Tasmota version |
| `FILE_READ_ERROR` | The source could not be read |
| `JSON_READ_ERROR` | The restore file is not valid or complete JSON |
| `RESTORE_DATA_ERROR` | The restore data is for another platform or version |
| `DOWNLOAD_CONFIG_ERROR` | A device refused to send its configuration |
| `UPLOAD_CONFIG_ERROR` | A device refused the uploaded configuration |
| `INVALID_DATA` | A field of the data holds an impossible value |
| `INTERNAL_ERROR` | A conversion or write failed |
| `HTTP_CONNECTION_ERROR` | The web server of the device could not be reached |
| `MQTT_CONNECTION_ERROR` | The broker or the device did not answer |

Warnings — a checksum mismatch, a data block larger than the header announces — are logged, not raised.

## Supported Tasmota versions

Settings templates are included from Tasmota v5.10.0 up to v16.1.0.1. Data from a newer Tasmota raises `UNSUPPORTED_VERSION`; `forceversion` decodes it at your own risk, since a newer Tasmota may have changed the layout.

## Differences from upstream

The upstream tool is a single script with a command line interface. This fork keeps its decoding and encoding tables and its behaviour, and changes the shape around them:

- The package is a library. `decode()`, `backup()` and `restore()` replace `main()` and the argument parser.
- Failures raise `ConfigError` instead of printing and calling `sys.exit()`, so a caller decides what a failure means.
- The script is split into modules by concern: `codec`, `mapping`, `fields`, `converters`, `settingfiles`, `formats`, `transports`, and one module per range of settings templates under `settings`.
- Constants are enums, and the settings tables are validated as models when they are imported.
- The `cmnduseruleconcat` rule splitting option, the obsolete command line parameters and the console help text are gone.
- The package is built and tested with [corio](https://github.com/fmtr/corio).

## Development

Tests run through tox, and cover the decoding and encoding of a configuration image, the field converters, the file formats and the error cases.

```bash
tox -e dev
```

## License

LGPL-3.0-or-later, see [LICENSE](LICENSE).

Copyright (C) Norbert Richter, the author of the original [decode-config](https://github.com/tasmota/decode-config). Copyright (C) 2026 Edward Brown covers the modifications in this fork.

This is a modified version of that work, as required by section 2 of the GNU Lesser General Public License version 3, read with section 5 of the GNU General Public License version 3. The changes were made in 2026: the command line interface and console reporting were removed, the single script was split into the modules listed above, the constants and settings tables were converted into models, and the decoding and encoding steps were given the Python API documented here. [NOTICE](NOTICE) lists them and records the upstream commit this fork starts from.

`decode_config/unishox.py` is not covered by that license. It is the Unishox2 string compressor written by Stephan Hadinger and revised by Norbert Richter, copyright 2019 Siara Logics (cc), used here under the [Apache License, Version 2.0](LICENSES/Apache-2.0.txt).
