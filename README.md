# YS Combo Generator

Advanced Combo List Generator for IPTV, account testing, and security research.

## Features

### 1. Multiple Combo Types (20 Total)

| Type | Description |
|------|-------------|
| 1 | **Key:Value (different)** - Random alphanumeric |
| 2 | **Key:Key (same)** - Random alphanumeric |
| 3 | **Key:Value (different)** - Random numeric only |
| 4 | **Key:Key (same)** - Random numeric only |
| 5 | **Mixed Key:Value** - Alphanumeric Key : Numeric Value (separate lengths) |
| 6 | **Mixed Key:Value** - Numeric Key : Alphanumeric Value (separate lengths) |
| 7 | **Known IPTV Portal Defaults** (admin:admin, mag:mag, etc.) |
| 8 | **MAC Address Pairs** (MAC:MAC, MAC:PIN, MAC:Portal, MAC:User:Pass) |
| 9 | **Portal User:Pass** (IPTV panel login combos) |
| 10 | **MAC:M3U_URL** (MAC with m3u playlist URL) |
| 11 | **Xtream Codes URL** (user:pass@url format) |
| 12 | **Server:User:Pass:Expire** (multi-line server format) |
| 13 | **M3U Plus URL** (direct playlist URL) |
| 14 | **Name-based Key:Value** (Indian/Pakistani/European/American names) |
| 15 | **Numeric Patterns** (same, similar, from samples) |
| 16 | **MAC Addresses Only** (one per line, custom prefix) |
| 17 | **Email:Password** (random email:pass combos) |
| 18 | **Username:Password** (random alphanumeric user:pass) |
| 19 | **Name:name@separator** (two names with 1-3 char separator) |
| 20 | **Number:number@separator** (two numbers with 1-3 char separator) |

### 2. Flexible Length Options

- **Same length**: Single length for both key and value
- **Different lengths**: Separate custom lengths for key and value
- **Mixed types**: Alphanumeric key with numeric value / Numeric key with alphanumeric value (separate lengths)

### 3. Multi-threading Support

- Parallel generation for large batches (100+ combos)
- Configurable thread count (up to 32)
- Progress tracking with ETA

### 4. IPTV-Specific Features

- Known MAG/Infomir MAC prefixes (00:1A:79, 00:1B:44, etc.)
- Common portal default credentials
- Common PIN codes for parental locks
- Portal paths and ports from real deployments
- Real server domains (opplex.ch, opplex.tv)
- Real username patterns from sample data

### 5. Name-Based Generation

- **Indian names**: 100+ first names, 50+ last names
- **Pakistani names**: 50+ first names, 30+ last names
- **European names**: 100+ first names, 80+ last names
- **American names**: 100+ first names, 100+ last names
- **Two modes**: name:name pairs or name:password pairs
- Multiple username patterns (first.last, first_last, firstlast, initial+last, etc.)
- Optional numeric suffixes (1-9999)

### 6. First-Name-Only Generation

Generate combos using only first names with multiple variations:
- **Key patterns**: `first123`, `first123fir`, `first123`, `fFirst123`, `first_123`, `first.123`, `first123x`
- **Value patterns** (names): Same variations with different first names
- **Value patterns** (passwords): Random alphanumeric passwords
- 4 regions: Indian, Pakistani, European, American

### 7. Security Features (NEW)

- **Safe character set only**: alphanumeric + `!@#$%`
- **Excludes problematic characters**: `'`, `"`, `^`, `~`, `` ` ``, `+`, `*`, `<`, `>`, `/`, `\`, `?`, `(`, `)`, `|`, `;`, `_`, `-`, `=`

### 8. Output Directory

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

### Name:name@separator (NEW)
```
YS_COMBO_NAMESEP_NAME_NAME_SEP_8_202607181200.txt
khan32:rehanM
tayyaba6198:hamza09B
```

### Number:number@separator (NEW)
```
YS_COMBO_NUMSEP_NUM_NUM_SEP_8_202607181200.txt
143251:232312_rf
141888:300003!
```

## Requirements

- Python 3.7+
- Standard library only (no external dependencies)

## License

MIT License