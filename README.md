# DNS Lookup Utility

A lightweight DNS lookup tool built with `dnspython` and a simple `tkinter` UI. Enter a domain, choose a record type (or All), optionally include the `www` variant, and view the results in the output panel. A CLI mode is also available for quick terminal lookups. You can also save output to a `.txt` file from the UI.

## Requirements
- Python 3.11+
- `dnspython`

## Install
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install dnspython
```

## Run (GUI)
```powershell
python main.py
```

## Run (CLI)
```powershell
python main.py --cli example.com
python main.py --cli example.com -t A -t MX
```
