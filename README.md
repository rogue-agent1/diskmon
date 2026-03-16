# diskmon
Disk usage monitor with large file finder and threshold alerts.

## Usage
```bash
python diskmon.py status /
python diskmon.py large ~/Downloads -n 20 --min 100M
python diskmon.py watch / -t 85 -i 30
```
## Zero dependencies. Python 3.6+.
