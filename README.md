# YS Combo Generator

Advanced Combo List Generator for IPTV, account testing, and security research.

## Features

### 1. Multiple Combo Types (17 Total)

| Type | Description |
|------|-------------|
| 1 | email:password (random email:pass combos) |
| 2 | username:password (random user:pass combos) |
| 3 | key:value (different) - Random alphanumeric |
| 4 | key:key (same) - Random alphanumeric |
| 5 | key:value (different) - Random numeric only |
| 6 | key:key (same) - Random numeric only |
| 7 | Known IPTV portal defaults (admin:admin, mag:mag, etc.) |
| 8 | MAC:MAC pairs (MAG/STB device MAC addresses) |
| 9 | MAC:PIN pairs (MAC with common IPTV PIN codes) |
| 10 | MAC:PortalURL (MAC with portal URL) |
| 11 | MAC:User:Pass (MAC with portal credentials) |
| 12 | Portal User:Pass (IPTV panel login combos) |
| 13 | MAC:M3U_URL (MAC with m3u playlist URL) |
| 14 | User:Pass@URL (Xtream Codes format: user:pass@url) |
| 15 | MAC addresses only (one per line, custom prefix) |
| 16 | **Alphanumeric Key : Numeric Value (separate lengths)** |
| 17 | **Numeric Key : Alphanumeric Value (separate lengths)** |

### 2. Flexible Length Options

- **Same length**: Single length for both key and value
- **Different lengths**: Separate custom lengths for key and value
- **NEW**: Alphanumeric key with numeric value (different lengths)
- **NEW**: Numeric key with alphanumeric value (different lengths)

### 3. Multi-threading Support

- Parallel generation for large batches (1000+ combos)
- Configurable thread count
- Progress tracking with ETA

### 4. IPTV-Specific Features

- Known MAG/Infomir MAC prefixes (00:1A:79, 00:1B:44, etc.)
- Common portal default credentials
- Common PIN codes for parental locks
- Portal paths and ports from real deployments

### 5. Output Directory

- **Android/Termux**: Saves to `/sdcard/combo/` folder
- **Other OS**: Saves to `./output/` folder in current directory
- Auto-named files: `YS_COMBO_[TYPE]_[PAIR]_[LENGTH]_[TIMESTAMP].txt`
- Different lengths: `YS_COMBO_[TYPE]_[PAIR]_K{key_len}_V{val_len}_[TIMESTAMP].txt`

## Usage

```bash
# Interactive mode
python combo_generator.py
```

Follow prompts to select type, count, lengths, and threading options.

## Example Output

### Same Length (Key=8, Value=8)
```
YS_COMBO_ALPHANUM_KEYVALUE_8_202607181200.txt
aBcD1234:xYz9W8vU
```

### Different Lengths (Key=8, Value=12)
```
YS_COMBO_MIXED_ALPHANUM_NUMERIC_K8_V12_202607181200.txt
aBcD1234:123456789012
```

### Numeric Key : Alphanumeric Value
```
YS_COMBO_MIXED_NUMERIC_ALPHANUM_K6_V12_202607181200.txt
123456:AbCdEfGhIjKl
```

## Requirements

- Python 3.7+
- Standard library only (no external dependencies)

## License

MIT License