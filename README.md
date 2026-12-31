# QueueWise - Smart Queue Management System

Status: Chunks 2 to 7 done. Test cases: tests/TEST_CASES.md

## Setup (Windows, VS Code terminal)

Install Python 3.11 or newer from python.org and tick "Add python.exe to PATH".
Unzip the project, then use File > Open Folder on the QueueWise folder.

    python --version
    python -m venv venv
    venv\Scripts\python -m pip install -r requirements.txt
    venv\Scripts\python main.py
    venv\Scripts\python -m unittest discover -s tests -t . -v

The pip step needs internet once. The application itself runs offline.
In VS Code, press Ctrl+Shift+P, choose "Python: Select Interpreter"
and pick the one inside venv.

macOS/Linux: use python3 to create the venv, then venv/bin/python.

## Using the app

1. Register Customer: enter details and receive a token.
2. Dashboard: Call Next, then Complete, Skip or Recall.
3. Reports: enter a date, click Show or Export CSV.

## Folders

- screenshots/  captured on Linux with made-up demo data
- demo/         the demo database. Your own data is in queuewise.db,
                which the app creates on first run.
