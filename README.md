# CoDrone EDU Blockly Editor

[日本語の原文](README.ja.md)

Build a program with Japanese Blockly blocks and inspect the Python it generates for CoDrone EDU. The local FastAPI service can walk through a command sequence without a connected drone.

![Concept illustration for CoDrone EDU Blockly Editor](overview.svg)

*Concept illustration*

## Start in simulation mode

Use Python with venv and Node.js 22.12+ with npm. From the repository root, open two terminals. These commands use a POSIX shell.

**Terminal 1 · API**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 · Editor**

```bash
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Open [the editor](http://localhost:5173). Port 5173 tells the editor to use the API on port 8000.

| Control | Meaning |
| --- | --- |
| シミュレーション実行 | Dry run. Keep this checked to avoid sending hardware commands. |
| 実行 | Run the current sequence |
| Python保存 | Download the generated Python file |

## First exercise

Use [first_flight.json](examples/first_flight.json) as a reference. Recreate the sequence in blocks, keep dry run enabled and inspect the execution log. Change the hover duration and compare the generated Python. A dry run checks the command flow without modeling flight physics.
