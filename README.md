# Calc — A Modern Desktop Calculator


## Features

- 🎨 Custom dark navy UI with coral & mint accent colors (no plain black & white)
- 📐 Fully resizable window — layout adapts responsively
- ⌨️ Full keyboard support (numbers, `+ - * /`, Enter, Backspace, Esc, `%`)
- ➗ Basic operations: add, subtract, multiply, divide, percent
- 🖱️ Custom rounded, hover-responsive buttons drawn on canvas

## Requirements

- Python 3.7+
- `tkinter` (bundled with most Python installs)
  - **Windows/macOS:** included by default.
  - **Linux:**
    ```bash
    sudo apt-get install python3-tk       # Debian/Ubuntu
    sudo dnf install python3-tkinter      # Fedora
    ```

No `pip install` needed.

## Run

```bash
python calculator.py
```

## Keyboard Shortcuts

| Key         | Action           |
|-------------|------------------|
| `0-9`       | Enter digit      |
| `.`         | Decimal point    |
| `+ - * /`   | Operators        |
| `Enter`     | Calculate (`=`)  |
| `Backspace` | Delete last char |
| `Esc`       | Clear all        |
| `%`         | Percent          |


