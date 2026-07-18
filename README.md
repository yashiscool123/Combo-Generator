# YS Combo Generator

Advanced Combo List Generator for IPTV, account testing, and security research.

## Features

### 1. Multiple Combo Types (33 Total)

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
| 18 | **Indian names : names** (e.g., RahulSharma123:AnitaPatel456) |
| 19 | **Pakistani names : names** (e.g., AliKhan456:FatimaAli789) |
| 20 | **European names : names** (e.g., HansMueller789:AnnaSchmidt123) |
| 21 | **American names : names** (e.g., JohnSmith999:EmilyJohnson456) |
| 22 | **Indian names : passwords** (e.g., RahulSharma123:Pass1234) |
| 23 | **Pakistani names : passwords** (e.g., AliKhan456:Pass4567) |
| 24 | **European names : passwords** (e.g., HansMueller789:Pass7890) |
| 25 | **American names : passwords** (e.g., JohnSmith999:Pass9999) |
| 26 | **Indian first names only : names** (variations) |
| 27 | **Pakistani first names only : names** (variations) |
| 28 | **European first names only : names** (variations) |
| 29 | **American first names only : names** (variations) |
| 30 | **Indian first names only : passwords** (variations) |
| 31 | **Pakistani first names only : passwords** (variations) |
| 32 | **European first names only : passwords** (variations) |
| 33 | **American first names only : passwords** (variations) |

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

### 5. Name-Based Generation (NEW)

- **Indian names**: 100+ first names, 50+ last names (Hindi, Punjabi, Bengali, etc.)
- **Pakistani names**: 50+ first names, 30+ last names (Urdu, Punjabi, Sindhi, etc.)
- **European names**: 100+ first names, 80+ last names (German, French, Spanish, etc.)
- **American names**: 100+ first names, 100+ last names (from US census data)
- **Two modes**: name:name pairs or name:password pairs
- Multiple username patterns (first.last, first_last, firstlast, initial+last, etc.)
- Optional numeric suffixes (1-9999)

### 6. First-Name-Only Generation (NEW)

Generate combos using only first names with multiple variations:
- **Key patterns**: `first123`, `first123fir`, `first123`, `fFirst123`, `first_123`, `first.123`, `first123x`
- **Value patterns** (names): Same variations with different first names
- **Value patterns** (passwords): Random alphanumeric passwords
- 4 regions: Indian, Pakistani, European, American
- Works with multi-threading

### 7. Output Directory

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

### Indian Names : Names
```
YS_COMBO_NAMES_INDIAN_NAMES_8_202607181200.txt
RahulSharma123:AnitaPatel456
Priya.Singh987:RajeshKumar654
```

### European Names : Passwords
```
YS_COMBO_NAMES_EUROPEAN_NAME_PASS_8_202607181200.txt
HansMueller789:aBcD1234
Marie.Dubois456:PassWord789
```

### Indian First Names Only : Names
```
YS_COMBO_NAMES_INDIAN_FIRSTONLY_NAMES_8_202607181200.txt
Rahul4567rah:Priya1234pri
Sandeep_789:Neha.567
```

### American First Names Only : Passwords
```
YS_COMBO_NAMES_AMERICAN_FIRSTONLY_PASS_8_202607181200.txt
John4567joh:aBcD1234
Mary.789:PassWord567
```

## Requirements

- Python 3.7+
- Standard library only (no external dependencies)

## License

MIT License