# YS Combo Generator

Advanced Combo List Generator with support for multiple combo types, multi-threading, multiprocessing, and custom patterns.

## Features

### Combo Types Supported
- **Alphanumeric Key:Value** - Random alphanumeric key:value pairs (e.g., `aB3d:Xy9Z`)
- **Alphanumeric Key:Key** - Random alphanumeric key:key pairs
- **Numeric Key:Value** - Numeric key:value pairs with specific length
- **Numeric Key:Key** - Numeric key:key pairs with specific length
- **IPTV Combo (user:pass)** - IPTV-style user:password combinations
- **IPTV MAC:Password** - MAC address with password combinations
- **IPTV MAC:MAC** - MAC:MAC address combinations
- **MAC Addresses Only** - Custom pattern MAC addresses (e.g., `XX:XX:XX:XX:XX:XX`)

### Features
- **Multi-threading & Multiprocessing** - Parallel generation for large batches
- **Custom Patterns** - MAC address patterns, custom prefixes for keys/values
- **IPTV Reference Loading** - Load reference IPTV files to generate realistic combos
- **Custom Output Format** - Key:Value, Key:Key, MAC only formats
- **Progress Tracking** - Real-time progress bar with generation statistics
- **Multiple Interfaces** - CLI, Interactive Console UI, and Kivy GUI
- **Auto-naming Output** - Files named as `YS_COMBO_[TYPE]_[LENGTH]_[TIMESTAMP].txt`

## Installation

```bash
pip install kivy  # Optional, for GUI
```

## Usage

### CLI Mode
```bash
# Basic usage (interactive menu)
python combo_generator.py

# Direct generation
python combo_generator.py --type ALPHANUM_KEY_VALUE --count 10000 --key-len 8 --val-len 8

# Numeric combos with specific length
python combo_generator.py --type NUMERIC_KEY_VALUE --count 5000 --num-len 10

# IPTV combos with reference files
python combo_generator.py --type IPTV_COMBO --count 10000 --iptv-dir "C:\path\to\iptv\files"

# MAC addresses with custom pattern
python combo_generator.py --type MAC_ADDRESSES --mac-pattern "XX:XX:XX:XX:XX:XX" --mac-count 5000

# Multiprocessing for large batches
python combo_generator.py --type ALPHANUM_KEY_VALUE --count 100000 --mp --workers 8

# GUI mode (requires kivy)
python combo_generator.py --gui
```

### CLI Arguments
| Argument | Description | Default |
|----------|-------------|---------|
| `--gui` | Launch Kivy GUI | False |
| `--type` | Combo type (see ComboType enum) | ALPHANUMERIC_KEY_VALUE |
| `--count` | Number of combos to generate | 1000 |
| `--key-len` | Key length | 8 |
| `--val-len` | Value length | 8 |
| `--num-len` | Numeric length (for numeric types) | 10 |
| `--numbers-only` | Use numbers only for alphanumeric | False |
| `--key-key` | Generate key:key pairs | False |
| `--mac-pattern` | MAC address pattern | XX:XX:XX:XX:XX:XX |
| `--mac-count` | Number of MAC addresses | 1000 |
| `--mt` | Enable multithreading | False |
| `--mp` | Enable multiprocessing | False |
| `--workers` | Number of workers | 4 |
| `--output-dir` | Output directory | output |
| `--iptv-dir` | IPTV reference directory | "" |
| `--key-prefix` | Custom key prefix | "" |
| `--val-prefix` | Custom value prefix | "" |

### Interactive Console Mode
Run without arguments for interactive menu:
```bash
python combo_generator.py
```

Menu options:
1. Generate Alphanumeric Key:Value Pairs
2. Generate Alphanumeric Key:Key Pairs
3. Generate Numeric Key:Value Pairs
4. Generate Numeric Key:Key Pairs
5. Generate IPTV Combos (user:pass)
6. Generate IPTV MAC:Password Combos
7. Generate IPTV MAC:MAC Combos
8. Generate MAC Addresses Only
9. Load Reference ITV Files
10. Settings

### GUI Mode (Kivy)
```bash
python combo_generator.py --gui
```
Requires `pip install kivy`

## Output Format

Files are saved as:
```
YS_COMBO_[TYPE]_[LENGTH]_[YYYYMMDDHHMM].txt
```

Examples:
- `YS_COMBO_ALPHANUM_KEY_VALUE_8x8_202401151430.txt`
- `YS_COMBO_NUMERIC_KEY_VALUE_NUM10_202401151430.txt`
- `YS_COMBO_IPTV_COMBO_8x8_202401151430.txt`
- `YS_COMBO_MAC_ADDRESSES_MACXXXXXXXXXX_202401151430.txt`

## IPTV Reference Files

Place IPTV combo files (user:pass format, one per line) in a directory and specify with `--iptv-dir` or via the interactive menu. The generator will:
- Extract portal patterns from usernames
- Extract MAC addresses
- Learn password patterns
- Generate realistic IPTV combos based on reference data

### MAC Pattern Syntax
- `X` - Random uppercase hex (0-9, A-F)
- `x` - Random lowercase hex (0-9, a-f)
- `N` - Random digit (0-9)
- `A` - Random uppercase hex (A-F)
- `a` - Random lowercase hex (a-f)
- `:`, `.`, `-` - Literal separators
- Other characters - Used literally

Examples:
- `XX:XX:XX:XX:XX:XX` - Standard MAC (00:1A:79:XX:XX:XX)
- `XX-XX-XX-XX-XX-XX` - Dash-separated
- `XXXX.XXXX.XXXX` - Dot-separated (Cisco style)
- `00:1A:79:XX:XX:XX` - Fixed prefix

## Multiprocessing

For large batches (>10,000), enable multiprocessing:
```bash
python combo_generator.py --type ALPHANUM_KEY_VALUE --count 100000 --mp --workers 8
```

Uses `ProcessPoolExecutor` for true parallelism across CPU cores.

## Statistics

Generation statistics displayed on completion:
- Total generated
- Duration
- Generation rate (combos/sec)
- Error count

## Requirements

- Python 3.7+
- `kivy` (optional, for GUI)
- Standard library only for CLI mode

## License

MIT License
