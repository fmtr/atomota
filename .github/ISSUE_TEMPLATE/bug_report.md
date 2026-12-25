---
name: Bug report
about: Create a report to help us improve
title: ''
labels: ''
assignees: ''

---

### Describe the bug

_A clear and concise description of what the bug is._

### To Reproduce

_Steps to reproduce the behavior:_
_1. The call and the options used:_
_2. Result:_

### Expected behavior

_A clear and concise description of what you expected to happen._

### Version Information

_Please complete the following information_

```bash

>>> paste the output of: python -c "import atomota.constants as c; print(c.VERSION)" <<<

```

### System information of your Tasmota data

_Paste the header and the System group of the decoded data, for example:_

```python

from atomota import Options, decode

config = decode(Options(source="myconfig.dmp"))
print(config["header"])
print(config["groupmapping"]["System"])

```

### Additional context

_Add any other context about the problem here._
