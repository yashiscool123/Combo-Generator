Combo File generator for various patterns and various educational purposes

Advanced combo list generator for IPTV, MAC addresses, and alphanumeric key:value pairs with multi-threading support.

## Features

- **8 Combo Types**
  - Alphanumeric Key:Value / Key:Key
  - Numeric Key:Value / Key:Key (custom length)
  - IPTV Combos (user:pass from reference files)
  - IPTV MAC:Password / MAC:MAC
  - MAC Addresses Only (custom patterns)

- **High Performance**
  - Multithreading (`--mt`) for I/O-bound tasks
  - Multiprocessing (`--mp`) for CPU-bound tasks (>100k combos)
  - 100,000+ combos/second on modern hardware

- **IPTV Reference Integration**
  - Parses `.txt` files from Telegram Desktop folder
  - Extracts portal patterns, MAC prefixes, username/password formats
  - Generates realistic IPTV combos

- **Flexible Output**
  - Custom naming: `YS_COMBO_[TYPE]_[LENGTH]_[YYYYMMDDHHMM].txt`
  - Configurable prefixes, lengths, patterns
  - One MAC per line or key:value format

- **Multiple Interfaces**
  - Command-line (full argument support)
  - Interactive console menu
  - Kivy GUI (`gui_kivy.py`)

- **Cross-Platform Builds**
  - Windows: Single-file EXE via PyInstaller
  - Android: APK via Buildozer (GitHub Actions ready)

