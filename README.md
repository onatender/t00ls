# t00ls

**A Launcher for your Scripts**

A modern PyQt6-based tool launcher for managing and running your personal scripts and utilities.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
t00ls
```

or

```bash
python t00ls.py
```

## Adding Tools

Create a new folder inside `tools/` and add an `info.json` file:

```json
{
    "start": "project.py",
    "name": "Tool Name",
    "cmd_name": "toolcmd",
    "description": "Short description of the tool.",
    "create_console": true
}
```

### info.json Parameters

| Parameter | Description |
|-----------|-------------|
| `start` | File to execute (`.py` or `.exe`) |
| `name` | Display name of the tool |
| `cmd_name` | Command line identifier |
| `description` | Brief description shown in the UI |
| `create_console` | `true`: Opens in terminal, `false`: Runs silently (UI only) |

## Features

- 🔍 **Search** - Filter tools instantly
- 🎨 **Modern UI** - Dark theme with smooth hover effects
- ⚡ **Quick Launch** - One-click tool execution
- 📁 **exe Support** - Run both Python scripts and executables
