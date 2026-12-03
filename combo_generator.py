import random
import string
import datetime
import sys
import time
import threading
import os
import platform
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import itertools


"""
YS Combo Generator - Advanced Combo List Generator
===================================================

A Python tool for generating combo lists (key:value pairs) for various use cases
including IPTV, account testing, and security research.

FEATURES:
---------
1. Multiple Combo Types (20 total):
   - Key:Value (different) - Random alphanumeric
   - Key:Key (same) - Random alphanumeric
   - Key:Value (different) - Random numeric only
   - Key:Key (same) - Random numeric only
   - Mixed Key:Value - Alphanumeric Key : Numeric Value (separate lengths)
   - Mixed Key:Value - Numeric Key : Alphanumeric Value (separate lengths)
   - Known IPTV portal defaults (admin:admin, mag:mag, etc.)
   - MAC Address pairs (MAC:MAC, MAC:PIN, MAC:Portal, MAC:User:Pass)
   - Portal User:Pass (IPTV panel login combos)
   - MAC:M3U_URL (MAC with m3u playlist URL)
   - Xtream Codes URL (user:pass@url format)
   - Server:User:Pass:Expire (multi-line server format)
   - M3U Plus URL (direct playlist URL)
   - Name-based Key:Value (Indian/Pakistani/European/American names)
   - Numeric patterns (same, similar, from samples)
   - MAC addresses only (one per line, custom prefix)
   - Email:Password (random email:pass combos)
   - Username:Password (random alphanumeric user:pass)
   - Name:name@separator (two names with 1-3 char separator)
   - Number:number@separator (two numbers with 1-3 char separator)

2. Flexible Length Options:
   - Same length for key and value
   - Separate custom lengths for key and value
   - Alphanumeric key with numeric value (different lengths)
   - Numeric key with alphanumeric value (different lengths)

3. Multi-threading Support:
   - Parallel generation for large batches (100+ combos)
   - Configurable thread count
   - Progress tracking with ETA

4. IPTV-Specific Features:
   - Known MAG/Infomir MAC prefixes (00:1A:79, 00:1B:44, etc.)
   - Common portal default credentials
   - Common PIN codes for parental locks
   - Portal paths and ports from real deployments
   - Real server domains (opplex.ch, opplex.tv)
   - Real username patterns from samples

5. Security Features:
   - Safe character set only: alphanumeric + !@#$%
   - Excludes problematic chars: ', ", ^, ~, `, +, *, <, >, /, \, ?, (, ), |, ;, _, -, =

6. Wordlist Generation (one word per line):
   - Numeric only (0-9)
   - Alphanumeric only (letters + digits)
   - Alphanumeric + symbols (letters + digits + !@#$%)
   - Alphanumeric + symbols in a custom pattern
     (?l lowercase, ?u uppercase, ?d digit, ?s symbol, ?a alphanumeric,
      ?b alphanumeric + symbols, ?? literal '?', any other char kept as-is)
   - Single length or a range of lengths (min-max)
   - Duplicate-free; small word spaces are enumerated completely
   - Warns whenever fewer unique words exist than were requested, and
     refuses requests above 5,000,000 words per run
   - Non-interactive flags: --wordlist [numeric|alphanumeric|
     alphanumeric-symbols|pattern] with -n/--count, --length,
     --min-length/--max-length, --pattern and -o/--output

7. Output:
   - Auto-named files: YS_COMBO_[TYPE]_[PAIR]_[LENGTH]_[TIMESTAMP].txt
   - Different lengths: YS_COMBO_[TYPE]_[PAIR]_K{key_len}_V{val_len}_[TIMESTAMP].txt
   - Wordlists: YS_WORDLIST_[TYPE]_[LENGTH]_[TIMESTAMP].txt
   - On Android/Termux: Saved to /sdcard/combo/ folder

USAGE:
------
Run interactively: python combo_generator.py
Choose a combo list or a wordlist, then follow the prompts for type,
count, lengths/pattern, and threading options.

Non-interactive wordlist generation:
  python combo_generator.py --wordlist numeric --length 6 -n 100000
  python combo_generator.py --wordlist alphanumeric --min-length 6 --max-length 9 -n 50000
  python combo_generator.py --wordlist alphanumeric-symbols --length 8 -n 20000
  python combo_generator.py --wordlist pattern --pattern '?l?l?l?l?d?d?s' -n 10000
  python combo_generator.py --wordlist numeric --length 4 -n 500 -o mylist.txt

REQUIREMENTS:
-------------
- Python 3.7+
- Standard library only (no external dependencies)

LICENSE: MIT
"""

# Platform detection
IS_WINDOWS = platform.system() == 'Windows'
IS_ANDROID = 'ANDROID_ROOT' in os.environ or 'ANDROID_DATA' in os.environ
IS_TERMUX = 'TERMUX_VERSION' in os.environ or 'com.termux' in os.environ.get('PREFIX', '')


# Known IPTV MAC prefixes from real files (MAG/Infomir, Formuler, Dreamlink, BuzzTV)
IPTV_MAC_PREFIXES = [
    "00:1A:79",  # MAG/Infomir (most common)
    "00:1B:79",  # MAG
    "00:1C:79",  # MAG
    "00:1D:79",  # MAG
    "00:1E:79",  # MAG
    "00:1F:79",  # MAG
    "00:2A:79",  # MAG
    "00:1A:44",  # Formuler
    "00:1B:44",  # Formuler
    "00:1C:44",  # Formuler
    "00:1D:44",  # Formuler
    "00:1E:44",  # Formuler
    "00:1F:44",  # Formuler
    "00:2A:44",  # Formuler
    "00:1A:79",  # Dreamlink
    "00:1B:79",  # Dreamlink
    "00:1C:79",  # Dreamlink
    "00:1A:79",  # BuzzTV
    "00:1B:79",  # BuzzTV
    "00:1C:79",  # BuzzTV
    "00:1A:79",  # Generic STB
    "00:1B:79",  # Generic STB
    "00:1C:79",  # Generic STB
]

# Safe characters for passwords/values (excluding problematic: ', ", ^, ~, `, +, *, <, >, /, \, ?, (, ), |, ;, _, -, =)
SAFE_CHARS = string.ascii_letters + string.digits + "!@#$%"
SAFE_SYMBOLS = "!@#$%"

# Common IPTV portal default credentials (username:password) from real hits
IPTV_PORTAL_DEFAULTS = [
    ("admin", "admin"),
    ("admin", "password"),
    ("admin", "123456"),
    ("admin", "12345678"),
    ("admin", "admin123"),
    ("admin", "0000"),
    ("admin", "1111"),
    ("root", "root"),
    ("root", "admin"),
    ("root", "123456"),
    ("user", "user"),
    ("user", "password"),
    ("user", "123456"),
    ("guest", "guest"),
    ("guest", "123456"),
    ("iptv", "iptv"),
    ("iptv", "123456"),
    ("iptv", "iptv123"),
    ("mag", "mag"),
    ("mag", "123456"),
    ("mag", "mag123"),
    ("formuler", "formuler"),
    ("formuler", "123456"),
    ("buzztv", "buzztv"),
    ("buzztv", "buzztv123"),
    ("dreamlink", "dreamlink"),
    ("dreamlink", "123456"),
    ("xtream", "xtream"),
    ("xtream", "123456"),
    ("xtream", "xtream123"),
    ("m3u", "m3u"),
    ("m3u", "123456"),
    ("portal", "portal"),
    ("portal", "123456"),
    ("stb", "stb"),
    ("stb", "123456"),
    ("ott", "ott"),
    ("ott", "123456"),
    ("smart", "smart"),
    ("smart", "123456"),
    ("tv", "tv"),
    ("tv", "123456"),
    ("box", "box"),
    ("box", "123456"),
    ("player", "player"),
    ("player", "123456"),
    ("stream", "stream"),
    ("stream", "123456"),
    ("view", "view"),
    ("view", "123456"),
    ("watch", "watch"),
    ("watch", "123456"),
    ("live", "live"),
    ("live", "123456"),
    ("vod", "vod"),
    ("vod", "123456"),
    ("catchup", "catchup"),
    ("catchup", "123456"),
    ("epg", "epg"),
    ("epg", "123456"),
    ("guide", "guide"),
    ("guide", "123456"),
    ("record", "record"),
    ("record", "123456"),
    ("pvr", "pvr"),
    ("pvr", "123456"),
    ("dvr", "dvr"),
    ("dvr", "123456"),
    ("mytv", "mytv"),
    ("mytv", "123456"),
    ("yourtv", "yourtv"),
    ("yourtv", "123456"),
    ("tvplus", "tvplus"),
    ("tvplus", "123456"),
    ("superbox", "superbox"),
    ("superbox", "123456"),
    ("tvbox", "tvbox"),
    ("tvbox", "123456"),
    ("android", "android"),
    ("android", "123456"),
    ("androidtv", "androidtv"),
    ("androidtv", "123456"),
    ("firetv", "firetv"),
    ("firetv", "123456"),
    ("firestick", "firestick"),
    ("firestick", "123456"),
    ("roku", "roku"),
    ("roku", "123456"),
    ("apple", "apple"),
    ("apple", "123456"),
    ("appletv", "appletv"),
    ("appletv", "123456"),
    ("shield", "shield"),
    ("shield", "123456"),
    ("nvidia", "nvidia"),
    ("nvidia", "123456"),
    ("mi", "mi"),
    ("mi", "123456"),
    ("xiaomi", "xiaomi"),
    ("xiaomi", "123456"),
    ("himedia", "himedia"),
    ("himedia", "123456"),
    ("zidoo", "zidoo"),
    ("zidoo", "123456"),
    ("dune", "dune"),
    ("dune", "123456"),
    ("egreat", "egreat"),
    ("egreat", "123456"),
    ("popcorn", "popcorn"),
    ("popcorn", "123456"),
    ("minix", "minix"),
    ("minix", "123456"),
    ("wetek", "wetek"),
    ("wetek", "123456"),
    ("stbemu", "stbemu"),
    ("stbemu", "123456"),
    ("ottplayer", "ottplayer"),
    ("ottplayer", "123456"),
    ("smartiptv", "smartiptv"),
    ("smartiptv", "123456"),
    ("siptv", "siptv"),
    ("siptv", "123456"),
    ("ssiptv", "ssiptv"),
    ("ssiptv", "123456"),
    ("ottnavigator", "ottnavigator"),
    ("ottnavigator", "123456"),
    ("tivimate", "tivimate"),
    ("tivimate", "123456"),
    ("implayer", "implayer"),
    ("implayer", "123456"),
    ("flix_iptv", "flix_iptv"),
    ("flix_iptv", "123456"),
    ("hot_iptv", "hot_iptv"),
    ("hot_iptv", "123456"),
    ("netiptv", "netiptv"),
    ("netiptv", "123456"),
    ("iboplayer", "iboplayer"),
    ("iboplayer", "123456"),
    ("xciptv", "xciptv"),
    ("xciptv", "123456"),
    ("play", "live"),
    ("play", "live.php"),
]

# Common IPTV server domains from sample files
IPTV_SERVER_DOMAINS = [
    "opplex.ch",
    "opplex.tv",
    "opplex.ch:8080",
    "opplex.tv:8080",
]

# Common IPTV portal paths for Xtream Codes
IPTV_XTREAM_PATHS = [
    "/get.php",
    "/player_api.php",
    "/api/",
]

# Numeric patterns from sample files (repeating digits, patterns)
NUMERIC_PATTERNS = [
    "101010", "103518", "111011", "111444", "111222", "112244",
    "112200", "115522", "123412", "123632", "116091", "116680",
    "124090", "131519", "141888", "143251", "141516", "147123",
    "147777", "147147", "144155", "151191", "157890", "157389",
    "173468", "176119", "182636", "194632", "202020", "222233",
    "232312", "232399", "231023", "233233", "245400", "252563",
    "263263", "261232", "300003", "308104", "300001", "310049",
    "333311", "333344",
]

# Common username prefixes/suffixes from sample files
USERNAME_PREFIXES = [
    "", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m",
    "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
]
USERNAME_SUFFIXES = [
    "", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
    "12", "123", "1234", "2023", "2024", "2025", "2026",
    "admin", "user", "test", "demo", "iptv", "tv", "vod",
]

# Common password suffixes (for username+suffix patterns)
PASSWORD_SUFFIXES = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
    "12", "123", "1234", "12345", "123456",
    "321", "4321", "987", "9876", "98765",
    "111", "222", "333", "444", "555", "666", "777", "888", "999", "000",
    "admin", "pass", "password", "pwd", "secret",
    "2023", "2024", "2025", "2026", "2027",
]

# Common name-based username patterns from samples (waleed, haidernawaz, irshad6833, etc.)
NAME_BASED_USERNAMES = [
    "waleed", "haidernawaz", "irshad6833", "imtiaz1212", "farhad64",
    "dilawar300", "parvez654", "adnan8439", "asad3107043",
    "anu7889", "khan", "ahmed", "ali", "hassan", "hussain",
    "mohammad", "muhammad", "abdullah", "omar", "usman",
    "bilal", "hamza", "zaid", "rayan", "ayan", "rehan",
    "saad", "danish", "faizan", "farhan", "kashif", "imran",
    "nawaz", "shahid", "shahzad", "tahir", "waqas", "yasir",
    "zeeshan", "aisha", "alia", "amina", "ayesha", "fatima",
    "hina", "mahnoor", "maria", "mehwish", "nida", "rabia",
    "saba", "sadia", "saira", "samia", "sanam", "sana",
    "sumaira", "tayyaba", "zara", "zoya",
]

# Common PIN codes for IPTV parental/adult locks from real files
IPTV_COMMON_PINS = [
    "0000", "1111", "1234", "12345", "123456", "00000", "000000",
    "111111", "222222", "333333", "444444", "555555", "666666",
    "777777", "888888", "999999", "1212", "121212", "1313", "131313",
    "1414", "141414", "1515", "151515", "1616", "161616", "1717", "171717",
    "1818", "181818", "1919", "191919", "2020", "202020", "2121", "212121",
    "2222", "222222", "2323", "232323", "2424", "242424", "2525", "252525",
    "2626", "262626", "2727", "272727", "2828", "282828", "2929", "292929",
    "3030", "303030", "3131", "313131", "3232", "323232", "3333", "333333",
    "3434", "343434", "3535", "353535", "3636", "363636", "3737", "373737",
    "3838", "383838", "3939", "393939", "4040", "404040", "4141", "414141",
    "4242", "424242", "4343", "434343", "4444", "444444", "4545", "454545",
    "4646", "464646", "4747", "474747", "4848", "484848", "4949", "494949",
    "5050", "505050", "5151", "515151", "5252", "525252", "5353", "535353",
    "5454", "545454", "5555", "555555", "5656", "565656", "5757", "575757",
    "5858", "585858", "5959", "595959", "6060", "606060", "6161", "616161",
    "6262", "626262", "6363", "636363", "6464", "646464", "6565", "656565",
    "6666", "666666", "6767", "676767", "6868", "686868", "6969", "696969",
    "7070", "707070", "7171", "717171", "7272", "727272", "7373", "737373",
    "7474", "747474", "7575", "757575", "7676", "767676", "7777", "777777",
    "7878", "787878", "7979", "797979", "8080", "808080", "8181", "818181",
    "8282", "828282", "8383", "838383", "8484", "848484", "8585", "858585",
    "8686", "868686", "8787", "878787", "8888", "888888", "8989", "898989",
    "9090", "909090", "9191", "919191", "9292", "929292", "9393", "939393",
    "9494", "949494", "9595", "959595", "9696", "969696", "9797", "979797",
    "9898", "989898", "9999", "999999",
]

# Common IPTV portal paths from real files
IPTV_PORTAL_PATHS = [
    "/c/",
    "/portal/",
    "/stalker_portal/c/",
    "/stb/",
    "/mag/",
    "/panel/",
    "/client/",
    "/",
]

# Common IPTV ports from real files
IPTV_PORTS = [80, 8080, 8888, 25461, 88, 8000, 8088, 25443, 443]

# Common email domains for email:pass combos
EMAIL_DOMAINS = [
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com",
    "icloud.com", "protonmail.com", "mail.com", "yandex.com", "gmx.com",
    "live.com", "msn.com", "comcast.net", "verizon.net", "att.net",
    "sbcglobal.net", "bellsouth.net", "earthlink.net", "cox.net",
    "charter.net", "optimum.net", "rr.com", "frontier.com", "centurylink.net",
    "yahoo.co.jp", "yahoo.co.uk", "yahoo.ca", "yahoo.com.au", "yahoo.fr",
    "yahoo.de", "yahoo.es", "yahoo.it", "yahoo.in", "yahoo.com.br",
    "hotmail.co.uk", "hotmail.ca", "hotmail.fr", "hotmail.de", "hotmail.es",
    "outlook.co.uk", "outlook.ca", "outlook.fr", "outlook.de", "outlook.es",
]

# Common username patterns from combo lists
USERNAME_PATTERNS = [
    "{first}{last}{num}",
    "{first}.{last}{num}",
    "{first}_{last}{num}",
    "{first}{last}",
    "{first}{num}{last}",
    "{first}{num}",
    "{last}{num}",
    "{first}{last}{year}",
    "{first}{year}",
    "{adj}{noun}{num}",
    "{adj}{noun}",
]

FIRST_NAMES = [
    "john", "jane", "mike", "sarah", "david", "lisa", "chris", "amy",
    "alex", "jess", "ryan", "kate", "matt", "laura", "kevin", "emily",
    "brian", "ashley", "steve", "nicole", "eric", "megan", "dan", "taylor",
    "mark", "kelly", "paul", "laura", "jason", "michelle", "scott", "kimberly",
]

LAST_NAMES = [
    "smith", "johnson", "williams", "brown", "jones", "garcia", "miller",
    "davis", "rodriguez", "martinez", "hernandez", "lopez", "gonzalez",
    "wilson", "anderson", "thomas", "taylor", "moore", "jackson", "martin",
    "lee", "perez", "thompson", "white", "harris", "sanchez", "clark",
]

ADJECTIVES = [
    "cool", "fast", "smart", "big", "small", "red", "blue", "green",
    "black", "white", "gold", "silver", "dark", "light", "wild", "calm",
    "strong", "swift", "bright", "deep", "high", "low", "new", "old",
]

NOUNS = [
    "cat", "dog", "bird", "fish", "lion", "tiger", "bear", "wolf",
    "fox", "hawk", "eagle", "shark", "whale", "dolphin", "eagle", "falcon",
    "star", "moon", "sun", "sky", "cloud", "rain", "snow", "wind",
    "fire", "water", "earth", "rock", "tree", "flower", "grass", "leaf",
]

COMMON_PASSWORDS = [
    "123456", "password", "123456789", "12345678", "12345", "1234567",
    "qwerty", "abc123", "password1", "admin", "letmein", "welcome",
    "monkey", "dragon", "master", "hello", "login", "passw0rd",
    "football", "baseball", "superman", "batman", "shadow", "michael",
    "charlie", "jordan", "harley", "robert", "andrew", "daniel",
    "thomas", "jennifer", "michelle", "amanda", "melissa", "jessica",
]

# Indian names
INDIAN_FIRST_NAMES = [
    "aakash", "aarav", "abhishek", "aditya", "ajay", "akash", "aman", "amit",
    "anil", "ankit", "arjun", "arun", "ashish", "atul", "avinash", "bharat",
    "chaitanya", "deepak", "dhruv", "ganesh", "girish", "harish", "harsh",
    "jayesh", "karan", "kunal", "manish", "mayank", "mohan", "naveen", "neeraj",
    "nikhil", "nitin", "pankaj", "pradeep", "prakash", "prashant", "rahul",
    "rajesh", "rakesh", "ramesh", "ravinder", "rohit", "sachin", "sandeep",
    "sanjay", "satish", "shivam", "siddharth", "sunil", "suresh", "tarun",
    "ujjwal", "varun", "vikas", "vinit", "vipul", "vishal", "yash", "yogesh",
    "aarti", "aditi", "anita", "anjali", "ankita", "anushka", "deepika",
    "divya", "geeta", "jyoti", "kajal", "kanika", "kriti", "meena", "neha",
    "nidhi", "nikita", "pooja", "priya", "priyanka", "rashmi", "reena",
    "rhea", "riya", "rohit", "sakshi", "sarita", "shilpa", "shivani",
    "shruti", "sonal", "sonia", "swati", "tanvi", "varsha", "vandana",
]

INDIAN_LAST_NAMES = [
    "sharma", "verma", "gupta", "singh", "kumar", "agarwal", "jain", "yadav",
    "patel", "shah", "rao", "nair", "menon", "iyer", "reddy", "naidu",
    "chowdhury", "das", "bose", "chatterjee", "mukherjee", "banerjee",
    "ghosh", "mitra", "roy", "sengupta", "datta", "pal", "mondal", "saha",
    "khan", "pathan", "sheikh", "ansari", "qureshi", "siddiqui", "malik",
    "chaudhary", "chaudhry", "dhillon", "gill", "sandhu", "brar", "sidhu",
    "dhaliwal", "mann", "grewal", "toor", "bains", "raihan", "hassan",
]

# Pakistani names
PAKISTANI_FIRST_NAMES = [
    "abdullah", "ahmed", "ali", "amir", "arshad", "asad", "asif", "awais",
    "bilal", "danish", "faizan", "farhan", "hamza", "hassan", "huzaifa",
    "ibrahim", "imran", "junaid", "kamran", "kashif", "mohsin", "muhammad",
    "naveed", "osman", "owais", "raheel", "rehan", "saad", "sajid", "salman",
    "shahid", "shahzad", "tahir", "usman", "waqas", "yasir", "zaid", "zeeshan",
    "aisha", "alia", "amina", "anam", "ayesha", "bushra", "fatima", "hina",
    "ira", "mahnoor", "maria", "mehwish", "nida", "rabia", "saba", "sadia",
    "saira", "samia", "sanam", "sana", "sumaira", "tayyaba", "zara", "zoya",
]

PAKISTANI_LAST_NAMES = [
    "khan", "ahmed", "ali", "hussain", "hassan", "malik", "raza", "shaikh",
    "siddiqui", "qureshi", "ansari", "farooqi", "rizvi", "naqvi", "zaidi",
    "bukhari", "gilani", "shah", "syed", "abbasi", "chaudhry", "chaudhary",
    "awan", "rajput", "jutt", "gujjar", "butt", "mirza", "baig", "khan",
    "pathan", "memon", "soomro", "baloch", "mengal", "bugti", "marri",
]

# European names
EUROPEAN_FIRST_NAMES = [
    "alexander", "andreas", "anton", "benjamin", "christian", "daniel",
    "david", "elias", "felix", "florian", "gabriel", "henrik", "jakob",
    "jan", "johannes", "jonas", "julian", "leon", "luca", "lucas", "luis",
    "marcel", "marco", "martin", "matthias", "max", "maximilian", "michael",
    "niklas", "noah", "oliver", "paul", "philipp", "raphael", "sebastian",
    "simon", "stefan", "thomas", "tim", "tobias", "vincent", "alexandra",
    "anna", "carina", "clara", "elena", "emilia", "emma", "eva", "franziska",
    "hannah", "johanna", "julia", "laura", "lea", "lena", "lisa", "marie",
    "maria", "melanie", "mia", "michelle", "nadine", "nina", "paula", "sabrina",
    "sara", "sarah", "sophia", "sophie", "theresa", "vanessa",
]

EUROPEAN_LAST_NAMES = [
    "mueller", "schmidt", "schneider", "fischer", "weber", "meyer", "wagner",
    "becker", "schulz", "hoffmann", "schaefer", "kocher", "bauer", "richter",
    "klein", "wolf", "schroeder", "neumann", "schwarz", "zimmermann", "braun",
    "krueger", "huber", "hartmann", "lange", "schmitt", "werner", "schmitz",
    "krause", "meier", "lehmann", "schmid", "schulze", "maier", "kohler",
    "herrmann", "koenig", "walter", "mayer", "huber", "kaiser", "fuchs",
    "schreiber", "berger", "frank", "keller", "voigt", "schulze", "kuehn",
    "peters", "hahn", "schubert", "jung", "hofer", "kraus", "martin",
]

# American names
AMERICAN_FIRST_NAMES = [
    "james", "john", "robert", "michael", "william", "david", "richard",
    "joseph", "thomas", "charles", "christopher", "daniel", "matthew",
    "anthony", "mark", "donald", "steven", "paul", "andrew", "joshua",
    "kenneth", "kevin", "brian", "george", "timothy", "ronald", "jason",
    "edward", "jeffrey", "ryan", "jacob", "gary", "nicholas", "eric",
    "jonathan", "stephen", "larry", "justin", "scott", "brandon", "benjamin",
    "samuel", "gregory", "alexander", "patrick", "frank", "raymond", "jack",
    "dennis", "jerry", "tyler", "aaron", "jose", "adam", "nathan", "henry",
    "zachary", "douglas", "peter", "kyle", "noah", "alan", "ethan", "jeremy",
    "mary", "patricia", "jennifer", "linda", "elizabeth", "barbara", "susan",
    "jessica", "sarah", "karen", "nancy", "lisa", "betty", "margaret",
    "sandra", "ashley", "kimberly", "emily", "donna", "michelle", "carol",
    "amanda", "melissa", "deborah", "stephanie", "rebecca", "laura", "sharon",
    "cynthia", "kathleen", "amy", "angela", "shirley", "anna", "brenda",
    "pamela", "nicole", "katherine", "samantha", "christine", "emily", "catherine",
]

AMERICAN_LAST_NAMES = [
    "smith", "johnson", "williams", "brown", "jones", "garcia", "miller",
    "davis", "rodriguez", "martinez", "hernandez", "lopez", "gonzalez",
    "wilson", "anderson", "thomas", "taylor", "moore", "jackson", "martin",
    "lee", "perez", "thompson", "white", "harris", "sanchez", "clark",
    "ramirez", "lewis", "robinson", "walker", "young", "allen", "king",
    "wright", "scott", "torres", "nguyen", "hill", "flores", "green",
    "adams", "nelson", "baker", "hall", "rivera", "campbell", "mitchell",
    "carter", "roberts", "gomez", "phillips", "evans", "turner", "diaz",
    "parker", "cruz", "edwards", "collins", "reyes", "stewart", "morris",
    "morales", "murphy", "cook", "rogers", "gutierrez", "ortiz", "morgan",
    "cooper", "peterson", "bailey", "reed", "kelly", "howard", "ramos",
    "kim", "cox", "ward", "richardson", "watson", "brooks", "chavez",
    "wood", "james", "bennett", "gray", "mendoza", "ruiz", "hughes",
    "price", "alvarez", "castillo", "sanders", "patel", "myers", "long",
    "ross", "foster", "jimenez",
]


def generate_alphanumeric(length):
    """Generate a random alphanumeric string of specified length."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


def generate_numeric(length):
    """Generate a random numeric string of specified length."""
    return ''.join(random.choice(string.digits) for _ in range(length))


def generate_alphanumeric_key_numeric_value(key_length, value_length):
    """Generate alphanumeric key with numeric value."""
    key = generate_alphanumeric(key_length)
    value = generate_numeric(value_length)
    return f"{key}:{value}"


def generate_numeric_key_alphanumeric_value(key_length, value_length):
    """Generate numeric key with alphanumeric value."""
    key = generate_numeric(key_length)
    value = generate_alphanumeric(value_length)
    return f"{key}:{value}"


def generate_mac_address(prefix=None):
    """Generate a random MAC address, optionally with a specific prefix."""
    if prefix:
        mac_parts = prefix.split(':')
        remaining = 6 - len(mac_parts)
    else:
        prefix = random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix.split(':')
        remaining = 6 - len(mac_parts)
    
    for _ in range(remaining):
        mac_parts.append(f"{random.randint(0, 255):02X}")
    
    return ':'.join(mac_parts)


def generate_email():
    """Generate a random email address."""
    pattern = random.choice(USERNAME_PATTERNS)
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    adj = random.choice(ADJECTIVES)
    noun = random.choice(NOUNS)
    num = random.randint(1, 9999)
    year = random.randint(1970, 2005)
    domain = random.choice(EMAIL_DOMAINS)
    
    username = pattern.format(
        first=first, last=last, adj=adj, noun=noun,
        num=num, year=year
    )
    return f"{username}@{domain}"


def generate_password():
    """Generate a random password based on common patterns."""
    pattern = random.randint(1, 10)
    
    if pattern == 1:
        return random.choice(COMMON_PASSWORDS)
    elif pattern == 2:
        return random.choice(COMMON_PASSWORDS) + str(random.randint(1, 999))
    elif pattern == 3:
        return random.choice(COMMON_PASSWORDS).capitalize() + str(random.randint(1, 99))
    elif pattern == 4:
        return generate_alphanumeric(random.randint(8, 16))
    elif pattern == 5:
        word = random.choice(FIRST_NAMES + LAST_NAMES).capitalize()
        return word + str(random.randint(100, 9999))
    elif pattern == 6:
        return random.choice(COMMON_PASSWORDS) + random.choice(SAFE_SYMBOLS)
    elif pattern == 7:
        return generate_numeric(random.randint(6, 10))
    elif pattern == 8:
        first = random.choice(FIRST_NAMES).capitalize()
        last = random.choice(LAST_NAMES).capitalize()
        return f"{first}{last}{random.randint(10, 99)}"
    else:
        return generate_alphanumeric(random.randint(8, 20))


def generate_portal_url():
    """Generate a random IPTV portal URL."""
    ip = f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
    port = random.choice(IPTV_PORTS)
    path = random.choice(IPTV_PORTAL_PATHS)
    protocol = "https" if port == 443 else "http"
    return f"{protocol}://{ip}:{port}{path}"


def generate_name_pair(name_type, key_length=None, value_length=None):
    """Generate name-based key:value pairs from different regions."""
    if name_type == 'indian':
        first_names = INDIAN_FIRST_NAMES
        last_names = INDIAN_LAST_NAMES
    elif name_type == 'pakistani':
        first_names = PAKISTANI_FIRST_NAMES
        last_names = PAKISTANI_LAST_NAMES
    elif name_type == 'european':
        first_names = EUROPEAN_FIRST_NAMES
        last_names = EUROPEAN_LAST_NAMES
    elif name_type == 'american':
        first_names = AMERICAN_FIRST_NAMES
        last_names = AMERICAN_LAST_NAMES
    else:
        first_names = FIRST_NAMES
        last_names = LAST_NAMES
    
    first = random.choice(first_names).capitalize()
    last = random.choice(last_names).capitalize()
    
    # Add number suffix sometimes
    if random.random() < 0.7:
        num = str(random.randint(1, 9999))
    else:
        num = ""
    
    patterns = [
        f"{first}{last}{num}",
        f"{first}.{last}{num}",
        f"{first}_{last}{num}",
        f"{first}{num}{last}",
        f"{last}{first}{num}",
        f"{first[0]}{last}{num}",
        f"{first}{last[0]}{num}",
    ]
    
    key = random.choice(patterns)
    
    # Generate value (could be password, another name, etc.)
    if value_length:
        value = generate_alphanumeric(value_length)
    else:
        # Generate another name as value
        first2 = random.choice(first_names).capitalize()
        last2 = random.choice(last_names).capitalize()
        num2 = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
        value = random.choice([
            f"{first2}{last2}{num2}",
            f"{first2}.{last2}{num2}",
            f"{first2}_{last2}{num2}",
        ])
    
    return f"{key}:{value}"


def generate_name_password_pair(name_type, key_length=None, value_length=None):
    """Generate name:password pairs from different regions."""
    if name_type == 'indian':
        first_names = INDIAN_FIRST_NAMES
        last_names = INDIAN_LAST_NAMES
    elif name_type == 'pakistani':
        first_names = PAKISTANI_FIRST_NAMES
        last_names = PAKISTANI_LAST_NAMES
    elif name_type == 'european':
        first_names = EUROPEAN_FIRST_NAMES
        last_names = EUROPEAN_LAST_NAMES
    elif name_type == 'american':
        first_names = AMERICAN_FIRST_NAMES
        last_names = AMERICAN_LAST_NAMES
    else:
        first_names = FIRST_NAMES
        last_names = LAST_NAMES
    
    first = random.choice(first_names).capitalize()
    last = random.choice(last_names).capitalize()
    
    # Add number suffix sometimes
    if random.random() < 0.7:
        num = str(random.randint(1, 9999))
    else:
        num = ""
    
    patterns = [
        f"{first}{last}{num}",
        f"{first}.{last}{num}",
        f"{first}_{last}{num}",
        f"{first}{num}{last}",
        f"{last}{first}{num}",
        f"{first[0]}{last}{num}",
        f"{first}{last[0]}{num}",
    ]
    
    key = random.choice(patterns)
    
    # Generate password
    if value_length:
        pwd = generate_alphanumeric(value_length)
    else:
        pwd = generate_password()
    
    return f"{key}:{pwd}"


def generate_firstname_only_pair(name_type, key_length=None, value_length=None):
    """Generate first-name-only variations as key:value pairs."""
    if name_type == 'indian':
        first_names = INDIAN_FIRST_NAMES
    elif name_type == 'pakistani':
        first_names = PAKISTANI_FIRST_NAMES
    elif name_type == 'european':
        first_names = EUROPEAN_FIRST_NAMES
    elif name_type == 'american':
        first_names = AMERICAN_FIRST_NAMES
    else:
        first_names = FIRST_NAMES
    
    # Generate first name as base
    first1 = random.choice(first_names).capitalize()
    first2 = random.choice(first_names).capitalize()
    
    # Number suffixes
    num1 = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
    num2 = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
    
    # First name only patterns
    patterns = [
        f"{first1}{num1}",
        f"{first1}{num1}{first1[:3].lower()}",
        f"{first1.lower()}{num1}",
        f"{first1[0].lower()}{first1[1:]}{num1}",
        f"{first1}_{num1}",
        f"{first1}.{num1}",
        f"{first1}{num1}{random.choice('abcdefghijklmnopqrstuvwxyz')}",
    ]
    
    key = random.choice(patterns)
    
    if value_length:
        value = generate_alphanumeric(value_length)
    else:
        # Generate another first name variation as value
        value = random.choice([
            f"{first2}{num2}",
            f"{first2}{num2}{first2[:3].lower()}",
            f"{first2.lower()}{num2}",
            f"{first2[0].lower()}{first2[1:]}{num2}",
            f"{first2}_{num2}",
            f"{first2}.{num2}",
        ])
    
    return f"{key}:{value}"


def generate_firstname_password_pair(name_type, key_length=None, value_length=None):
    """Generate first-name-only variations as key:password pairs."""
    if name_type == 'indian':
        first_names = INDIAN_FIRST_NAMES
    elif name_type == 'pakistani':
        first_names = PAKISTANI_FIRST_NAMES
    elif name_type == 'european':
        first_names = EUROPEAN_FIRST_NAMES
    elif name_type == 'american':
        first_names = AMERICAN_FIRST_NAMES
    else:
        first_names = FIRST_NAMES
    
    # Generate first name as base
    first = random.choice(first_names).capitalize()
    
    # Number suffix
    num = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
    
    # First name only patterns
    patterns = [
        f"{first}{num}",
        f"{first}{num}{first[:3].lower()}",
        f"{first.lower()}{num}",
        f"{first[0].lower()}{first[1:]}{num}",
        f"{first}_{num}",
        f"{first}.{num}",
        f"{first}{num}{random.choice('abcdefghijklmnopqrstuvwxyz')}",
    ]
    
    key = random.choice(patterns)
    
    # Generate password
    if value_length:
        pwd = generate_alphanumeric(value_length)
    else:
        pwd = generate_password()
    
    return f"{key}:{pwd}"


def fetch_names_from_internet():
    """Placeholder for fetching names from internet APIs.
    Currently uses built-in lists. Can be extended to fetch from:
    - https://api.genderize.io/
    - https://api.nationalize.io/
    - https://randomuser.me/api/
    - Wikipedia name lists
    """
    pass


def generate_numeric_username_password_same(length=None):
    """Generate numeric username:password with same value (e.g., 232312:232312)."""
    if length:
        num = ''.join(random.choice(string.digits) for _ in range(length))
    else:
        # Use patterns from sample files or random 6-digit
        num = random.choice(NUMERIC_PATTERNS) if random.random() < 0.3 else generate_numeric(random.randint(6, 8))
    return f"{num}:{num}"


def generate_numeric_username_password_similar(length=None):
    """Generate numeric username:password with similar patterns (e.g., 232312:232399)."""
    if length:
        base = ''.join(random.choice(string.digits) for _ in range(length))
    else:
        base = random.choice(NUMERIC_PATTERNS) if random.random() < 0.5 else generate_numeric(6)
    
    # Create similar pattern by modifying last few digits
    if len(base) >= 4:
        prefix = base[:-2]
        suffix1 = base[-2:]
        suffix2 = f"{random.randint(0, 99):02d}"
        while suffix2 == suffix1:
            suffix2 = f"{random.randint(0, 99):02d}"
        return f"{prefix}{suffix1}:{prefix}{suffix2}"
    else:
        return f"{base}:{base}"


def generate_name_password_suffix(name_list=None):
    """Generate username:password where password is username + suffix (e.g., waleed:waleed1)."""
    if name_list is None:
        name_list = NAME_BASED_USERNAMES
    
    username = random.choice(name_list)
    # Sometimes add numeric suffix to username
    if random.random() < 0.5:
        username = username + generate_numeric(random.randint(2, 4))
    
    # Password is username + suffix
    suffix = random.choice(PASSWORD_SUFFIXES)
    password = username + suffix
    
    return f"{username}:{password}"


def generate_xtream_codes_url():
    """Generate Xtream Codes format URL (user:pass@url or full m3u URL)."""
    domain = random.choice(IPTV_SERVER_DOMAINS)
    user = random.choice(NAME_BASED_USERNAMES)
    if random.random() < 0.5:
        user = user + generate_numeric(random.randint(2, 4))
    
    pwd = user + random.choice(PASSWORD_SUFFIXES)
    path = random.choice(IPTV_XTREAM_PATHS)
    
    if ':' in domain and domain.split(':')[-1].isdigit():
        # Domain includes port
        url = f"http://{domain}{path}?username={user}&password={pwd}&type=m3u_plus"
    else:
        port = random.choice([80, 8080, 8888, 25461])
        url = f"http://{domain}:{port}{path}?username={user}&password={pwd}&type=m3u_plus"
    
    return f"{user}:{pwd}@{url}"


def generate_server_user_pass_expire():
    """Generate server:username:password:expire format from sample files."""
    server = random.choice(IPTV_SERVER_DOMAINS)
    if not server.startswith('http'):
        server = f"http://{server}"
    
    username = random.choice(NAME_BASED_USERNAMES)
    if random.random() < 0.4:
        username = username + generate_numeric(random.randint(2, 4))
    
    # Password patterns from samples
    pwd_pattern = random.randint(1, 5)
    if pwd_pattern == 1:
        password = username + random.choice(PASSWORD_SUFFIXES)
    elif pwd_pattern == 2:
        password = generate_numeric(random.randint(6, 10))
    elif pwd_pattern == 3:
        password = random.choice(NUMERIC_PATTERNS)
    elif pwd_pattern == 4:
        # Similar to username but different
        password = generate_numeric(len(username)) if username.isdigit() else username + generate_numeric(4)
    else:
        password = generate_alphanumeric(random.randint(8, 12))
    
    # Expiry dates from sample range (2026-2027)
    year = random.randint(2026, 2027)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    expire = f"{year}-{month:02d}-{day:02d}"
    
    return f"Server:{server}\nUsername:{username}\nPassword:{password}\nExpire:{expire}"


def generate_m3u_plus_url():
    """Generate M3U Plus URL format from sample files."""
    domain = random.choice(IPTV_SERVER_DOMAINS)
    user = random.choice(NAME_BASED_USERNAMES)
    if random.random() < 0.5:
        user = user + generate_numeric(random.randint(2, 4))
    
    pwd = user + random.choice(PASSWORD_SUFFIXES)
    
    if ':' in domain and domain.split(':')[-1].isdigit():
        url = f"http://{domain}/get.php?username={user}&password={pwd}&type=m3u_plus"
    else:
        port = random.choice([80, 8080, 8888, 25461])
        url = f"http://{domain}:{port}/get.php?username={user}&password={pwd}&type=m3u_plus"
    
    return url


def generate_portal_user_pass():
    """Generate portal username:password pairs (IPTV panel logins)."""
    # Mix of name-based, numeric, and common defaults
    pattern = random.randint(1, 3)
    
    if pattern == 1:
        # Name + number
        user = random.choice(NAME_BASED_USERNAMES) + generate_numeric(random.randint(3, 5))
        pwd = user + random.choice(PASSWORD_SUFFIXES)
    elif pattern == 2:
        # Numeric only (like samples)
        user = random.choice(NUMERIC_PATTERNS) if random.random() < 0.5 else generate_numeric(6)
        pwd = user
    else:
        # Numeric similar pattern
        user = generate_numeric(6)
        pwd = generate_numeric(6)
    
    return f"{user}:{pwd}"


def generate_email_password():
    """Generate email:password combos with email as key and password as value."""
    email = generate_email()
    pwd = generate_password()
    return f"{email}:{pwd}"


def generate_username_password():
    """Generate random username:password combos."""
    user = generate_alphanumeric(random.randint(6, 12))
    pwd = generate_alphanumeric(random.randint(8, 16))
    return f"{user}:{pwd}"


def generate_alphanumeric_key_numeric_value(key_length, value_length):
    """Generate alphanumeric key : numeric value (different lengths)."""
    key = generate_alphanumeric(key_length)
    value = generate_numeric(value_length)
    return f"{key}:{value}"


def generate_numeric_key_alphanumeric_value(key_length, value_length):
    """Generate numeric key : alphanumeric value (different lengths)."""
    key = generate_numeric(key_length)
    value = generate_alphanumeric(value_length)
    return f"{key}:{value}"


def generate_name_name_separator():
    """Generate name1:name2 where name2 has 1-3 extra random chars (excluding ', ", ^, ~, `)."""
    name1 = random.choice(NAME_BASED_USERNAMES)
    name2 = random.choice(NAME_BASED_USERNAMES)
    if random.random() < 0.5:
        name1 = name1 + generate_numeric(random.randint(2, 4))
    if random.random() < 0.5:
        name2 = name2 + generate_numeric(random.randint(2, 4))
    
    # Generate 1-3 extra chars for value (excluding forbidden: ', ", ^, ~, `)
    extra_length = random.randint(1, 3)
    extra = ''.join(random.choice(SAFE_CHARS) for _ in range(extra_length))
    
    return f"{name1}:{name2}{extra}"


def generate_number_number_separator():
    """Generate number1:number2 where number2 has 1-3 extra random chars (excluding ', ", ^, ~, `)."""
    # Generate two numbers (6-8 digits each, using sample patterns or random)
    if random.random() < 0.5:
        num1 = random.choice(NUMERIC_PATTERNS)
    else:
        num1 = generate_numeric(random.randint(6, 8))
    
    if random.random() < 0.5:
        num2 = random.choice(NUMERIC_PATTERNS)
    else:
        num2 = generate_numeric(random.randint(6, 8))
    
    # Generate 1-3 extra chars for value (excluding forbidden: ', ", ^, ~, `)
    extra_length = random.randint(1, 3)
    extra = ''.join(random.choice(SAFE_CHARS) for _ in range(extra_length))
    
    return f"{num1}:{num2}{extra}"


# ---------------------------------------------------------------------------
# Wordlist generation (one word per line)
# ---------------------------------------------------------------------------

# Wordlist types: name -> (file label, available characters)
WORDLIST_CHARSETS = {
    'numeric': ('NUMERIC', string.digits),
    'alphanumeric': ('ALPHANUM', string.ascii_letters + string.digits),
    'alphanumeric-symbols': ('ALPHANUM_SYMBOLS', string.ascii_letters + string.digits + SAFE_SYMBOLS),
}

# Interactive menu choice -> wordlist type name
WORDLIST_MENU_CHOICES = {
    '1': 'numeric',
    '2': 'alphanumeric',
    '3': 'alphanumeric-symbols',
}

# Pattern tokens, each one produces exactly one character
WORDLIST_PATTERN_TOKENS = {
    '?l': string.ascii_lowercase,
    '?u': string.ascii_uppercase,
    '?d': string.digits,
    '?s': SAFE_SYMBOLS,
    '?a': string.ascii_letters + string.digits,
    '?b': string.ascii_letters + string.digits + SAFE_SYMBOLS,
}

# Most words generated in one run. Word spaces at or below this size are
# enumerated completely; anything larger is sampled randomly (and refused when
# the request itself exceeds this limit, to avoid a runaway generation).
MAX_WORDLIST_WORDS = 5000000


def parse_wordlist_pattern(pattern):
    """Split a wordlist mask into per-position character sets.

    Tokens: ?l lowercase, ?u uppercase, ?d digit, ?s symbol, ?a alphanumeric,
    ?b alphanumeric + symbols, ?? literal '?'. Any other character is a literal.
    """
    tokens = []
    i = 0
    while i < len(pattern):
        char = pattern[i]
        if char == '?':
            if i + 1 >= len(pattern):
                raise ValueError("pattern ends with a lone '?' (write '??' for a literal '?')")
            code = '?' + pattern[i + 1].lower()
            if code == '??':
                tokens.append('?')
            elif code in WORDLIST_PATTERN_TOKENS:
                tokens.append(WORDLIST_PATTERN_TOKENS[code])
            else:
                raise ValueError(f"unknown token '?{pattern[i + 1]}'")
            i += 2
        else:
            tokens.append(char)
            i += 1

    if not tokens:
        raise ValueError("pattern is empty")
    return tokens


def wordlist_charset_space(charset, min_length, max_length):
    """Number of unique words a charset can produce for the given lengths."""
    return sum(len(charset) ** length for length in range(min_length, max_length + 1))


def wordlist_pattern_space(tokens):
    """Number of unique words a pattern can produce."""
    space = 1
    for token in tokens:
        space *= len(token)
    return space


def wordlist_space(charset=None, min_length=0, max_length=0, tokens=None):
    """Number of unique words the given wordlist settings can produce."""
    if tokens is not None:
        return wordlist_pattern_space(tokens)
    return wordlist_charset_space(charset, min_length, max_length)


def enumerate_charset_words(charset, min_length, max_length):
    """Yield every word the charset can produce, shortest length first."""
    for length in range(min_length, max_length + 1):
        for parts in itertools.product(charset, repeat=length):
            yield ''.join(parts)


def enumerate_pattern_words(tokens):
    """Yield every word the pattern can produce."""
    for parts in itertools.product(*tokens):
        yield ''.join(parts)


def generate_random_words(count, make_word):
    """Collect up to `count` unique random words produced by make_word()."""
    words = []
    seen = set()
    attempts = 0
    max_attempts = count * 100 + 1000
    start_time = time.time()

    while len(words) < count and attempts < max_attempts:
        word = make_word()
        attempts += 1
        if word in seen:
            continue
        seen.add(word)
        words.append(word)
        if len(words) % 1000 == 0:
            show_progress(len(words), count, start_time, "Generating: ")

    show_progress(len(words), count, start_time, "Generating: ")
    sys.stdout.write('\n')
    sys.stdout.flush()
    return words


def create_wordlist(count, charset=None, min_length=0, max_length=0, tokens=None):
    """Generate up to `count` unique words for the given wordlist settings.

    Returns the list of words, or None when the request is refused (the reason
    is printed). Fewer words than requested are never returned silently: a
    warning is printed whenever the settings cannot fill the request.
    """
    space = wordlist_space(charset, min_length, max_length, tokens)
    print(f"\n{space:,} unique word(s) possible with these settings.")

    if count > space:
        print(f"Warning: only {space:,} unique word(s) can be produced, "
              f"but {count:,} were requested.")
        if space > MAX_WORDLIST_WORDS:
            print(f"Refusing to generate {space:,} words in one run "
                  f"(limit: {MAX_WORDLIST_WORDS:,}). Lower the count, or narrow "
                  f"the length range or pattern.")
            return None
        count = space
        print(f"Generating all {space:,} possible word(s) instead.")
    elif count > MAX_WORDLIST_WORDS:
        print(f"Refusing to generate {count:,} words in one run "
              f"(limit: {MAX_WORDLIST_WORDS:,}). Lower the count.")
        return None

    if count == space:
        print("Enumerating every possible word...")
        if tokens is not None:
            words = list(enumerate_pattern_words(tokens))
        else:
            words = list(enumerate_charset_words(charset, min_length, max_length))
    elif tokens is not None:
        words = generate_random_words(
            count, lambda: ''.join(random.choice(token) for token in tokens)
        )
    else:
        def make_word():
            length = random.randint(min_length, max_length)
            return ''.join(random.choice(charset) for _ in range(length))

        words = generate_random_words(count, make_word)

    if len(words) < count:
        print(f"Warning: only {len(words):,} unique word(s) could be generated "
              f"out of {count:,} requested; duplicates were discarded and the "
              f"word space was exhausted.")

    return words


def ask_positive_int(prompt, default=None):
    """Prompt until the user enters a positive integer."""
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            value = int(raw)
            if value > 0:
                return value
            print("Please enter a positive number.")
        except ValueError:
            print("Invalid input. Please enter a number.")


def generate_wordlist_flow():
    """Prompt for wordlist options, generate the words and save them to a file."""
    print("\n=== Wordlist Generator ===\n")

    print("Select wordlist type:")
    print(" 1. Numeric only (0-9)")
    print(" 2. Alphanumeric only (letters + digits)")
    print(" 3. Alphanumeric + symbols (letters + digits + !@#$%)")
    print(" 4. Alphanumeric + symbols in a custom pattern")
    while True:
        word_type = input("Enter choice (1-4) [2]: ").strip() or '2'
        if word_type in WORDLIST_MENU_CHOICES or word_type == '4':
            break
        print("Invalid choice. Enter 1-4.")

    tokens = None
    charset = None
    min_length = 0
    max_length = 0
    type_label = ""
    length_label = ""

    if word_type == '4':
        print("\nPattern tokens (each one produces a single character):")
        print("  ?l lowercase letter   ?u uppercase letter   ?d digit")
        print("  ?s symbol (!@#$%)     ?a alphanumeric        ?b alphanumeric + symbols")
        print("  ?? literal '?'        any other character is kept as-is")
        while True:
            pattern = input("Enter pattern (e.g. ?l?l?l?l?d?d?s): ").strip()
            try:
                tokens = parse_wordlist_pattern(pattern)
                break
            except ValueError as error:
                print(f"Invalid pattern: {error}")
        type_label = "PATTERN"
        length_label = f"PATTERN{len(tokens)}"
    else:
        type_label, charset = WORDLIST_CHARSETS[WORDLIST_MENU_CHOICES[word_type]]
        print("\nLength options:")
        print("1. Single length")
        print("2. Range of lengths (min-max)")
        while True:
            length_mode = input("Enter choice (1-2) [1]: ").strip() or '1'
            if length_mode in ('1', '2'):
                break
            print("Invalid choice. Enter 1 or 2.")

        if length_mode == '1':
            min_length = ask_positive_int("Enter word length: ")
            max_length = min_length
        else:
            min_length = ask_positive_int("Enter minimum length: ")
            max_length = ask_positive_int("Enter maximum length: ")
            if max_length < min_length:
                min_length, max_length = max_length, min_length
                print(f"Swapped to {min_length}-{max_length}.")
        length_label = str(min_length) if min_length == max_length else f"L{min_length}-{max_length}"

    while True:
        count = ask_positive_int("Enter number of words to generate: ")
        words = create_wordlist(count, charset=charset, min_length=min_length,
                                max_length=max_length, tokens=tokens)
        if words is not None:
            break
        print("Nothing was generated. Please enter a smaller number of words.")

    filepath = write_wordlist_file(words, type_label, length_label)
    print(f"\nSuccessfully generated {len(words):,} words")
    print(f"Output saved to: {filepath}")


def get_user_input():
    """Get all required inputs from user."""
    print("=== Combo List Generator ===\n")
    
    # Number of pairs
    while True:
        try:
            count = int(input("Enter number of key:value pairs to generate: "))
            if count > 0:
                break
            print("Please enter a positive number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
    
    # Length of key and value (for non-MAC types)
    print("\nLength options:")
    print("1. Same length for key and value")
    print("2. Different lengths for key and value")
    while True:
        length_mode = input("Enter choice (1-2) [1]: ").strip() or '1'
        if length_mode in ['1', '2']:
            break
        print("Invalid choice. Enter 1 or 2.")
    
    key_length = 0
    value_length = 0
    
    if length_mode == '1':
        while True:
            try:
                key_length = int(input("Enter length for both key & value: "))
                if key_length > 0:
                    value_length = key_length
                    break
                print("Please enter a positive number.")
            except ValueError:
                print("Invalid input. Please enter a number.")
    else:
        while True:
            try:
                key_length = int(input("Enter key length: "))
                if key_length > 0:
                    break
                print("Please enter a positive number.")
            except ValueError:
                print("Invalid input. Please enter a number.")
        
        while True:
            try:
                value_length = int(input("Enter value length: "))
                if value_length > 0:
                    break
                print("Please enter a positive number.")
            except ValueError:
                print("Invalid input. Please enter a number.")
    
    # Type of pair
    print("\nSelect pair type:")
    print(" 1. Email:Password (random email:pass)")
    print(" 2. Username:Password (random alphanumeric user:pass)")
    print(" 3. Key:Value (different) - Random alphanumeric")
    print(" 4. Key:Key (same) - Random alphanumeric")
    print(" 5. Key:Value (different) - Random numeric only")
    print(" 6. Key:Key (same) - Random numeric only")
    print(" 7. IPTV Portal Defaults (admin:admin, mag:mag, etc.)")
    print(" 8. MAC Address pairs (MAC:MAC, MAC:PIN, MAC:Portal, MAC:User:Pass)")
    print(" 9. Portal User:Pass (IPTV panel login combos)")
    print("10. MAC:M3U_URL (MAC with m3u playlist URL)")
    print("11. Xtream Codes URL (user:pass@url format)")
    print("12. Server:User:Pass:Expire (multi-line server format)")
    print("13. M3U Plus URL (direct playlist URL)")
    print("14. Name-based combos (Indian/Pakistani/European/American names)")
    print("15. Numeric patterns (same, similar, from samples)")
    print("16. MAC addresses only (one per line, custom prefix)")
    print("17. Alphanumeric Key : Numeric Value (different lengths)")
    print("18. Numeric Key : Alphanumeric Value (different lengths)")
    print("19. Name:name@separator (name + name with 1-3 char separator)")
    print("20. Number:number@separator (number + number with 1-3 char separator)")
    while True:
        pair_type = input("Enter choice (1-20): ").strip()
        if pair_type in [str(i) for i in range(1, 21)]:
            break
        print("Invalid choice. Enter 1-20.")
    
    # Threading option for large counts
    use_threads = False
    num_threads = 1
    if count > 1000:
        print(f"\nLarge count ({count:,}) detected. Use multi-threading for faster generation?")
        threading_choice = input("Use multi-threading? (y/n) [y]: ").strip().lower()
        if threading_choice in ['', 'y', 'yes']:
            use_threads = True
            max_threads = min(32, os.cpu_count() * 2 if os.cpu_count() else 4)
            while True:
                try:
                    num_threads = int(input(f"Number of threads (1-{max_threads}) [{max_threads}]: ").strip() or max_threads)
                    if 1 <= num_threads <= max_threads:
                        break
                    print(f"Please enter a number between 1 and {max_threads}.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
    
    return count, key_length, value_length, pair_type, use_threads, num_threads


def show_progress(current, total, start_time, prefix=""):
    """Display progress bar with percentage and ETA. Compatible with Windows, Android/Termux."""
    if total == 0:
        return
    percent = (current / total) * 100
    elapsed = time.time() - start_time
    if current > 0:
        eta = (elapsed / current) * (total - current)
        eta_str = f" ETA: {int(eta)}s"
    else:
        eta_str = ""
    bar_len = 30
    filled = int(bar_len * current // total)
    # Use ASCII chars for better compatibility
    bar = '#' * filled + '-' * (bar_len - filled)
    # Use carriage return for progress update
    sys.stdout.write(f'\r{prefix}[{bar}] {percent:.1f}% ({current}/{total}){eta_str}')
    sys.stdout.flush()


def generate_single(args):
    """Worker function for parallel generation."""
    i, count, key_length, value_length, pair_type, prefix = args
    # Each worker needs its own random state
    local_random = random.Random()
    local_random.seed(threading.current_thread().ident + i)
    
    if pair_type == '1':
        # Random Alphanumeric Key:Value (different)
        key = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '2':
        # Random Alphanumeric Key:Key (same)
        key = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
        return f"{key}:{key}"
    elif pair_type == '3':
        # Random Numeric Key:Value (different)
        key = ''.join(local_random.choice(string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '4':
        # Random Numeric Key:Key (same)
        key = ''.join(local_random.choice(string.digits) for _ in range(key_length))
        return f"{key}:{key}"
    elif pair_type == '5':
        # Mixed Key:Value (Alphanumeric key : Numeric value)
        key = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '6':
        # Mixed Key:Value (Numeric key : Alphanumeric value)
        key = ''.join(local_random.choice(string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '7':
        # Known IPTV Portal Defaults
        if i < len(IPTV_PORTAL_DEFAULTS):
            user, pwd = IPTV_PORTAL_DEFAULTS[i]
            return f"{user}:{pwd}"
        else:
            user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
            pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
            return f"{user}:{pwd}"
    elif pair_type == '8':
        # MAC Address pairs - return placeholder, actual format handled in sequential
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        return mac  # Sequential will format
    elif pair_type == '9':
        # Portal User:Pass - return placeholder
        user = local_random.choice(NAME_BASED_USERNAMES) + ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(3, 5)))
        pwd = user + local_random.choice(PASSWORD_SUFFIXES)
        return f"{user}:{pwd}"
    elif pair_type == '10':
        # MAC:M3U_URL - return placeholder
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        ip = f"{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}"
        port = local_random.choice(IPTV_PORTS)
        user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(6, 12)))
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        protocol = "https" if port == 443 else "http"
        m3u_url = f"{protocol}://{ip}:{port}/get.php?username={user}&password={pwd}&type=m3u_plus"
        return f"{mac}:{m3u_url}"
    elif pair_type == '11':
        # Xtream Codes URL
        ip = f"{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}"
        port = local_random.choice(IPTV_PORTS)
        user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(6, 12)))
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        protocol = "https" if port == 443 else "http"
        url = f"{protocol}://{ip}:{port}"
        return f"{user}:{pwd}@{url}"
    elif pair_type == '12':
        # Server:User:Pass:Expire
        server = local_random.choice(IPTV_SERVER_DOMAINS)
        if not server.startswith('http'):
            server = f"http://server"
        username = local_random.choice(NAME_BASED_USERNAMES)
        if local_random.random() < 0.4:
            username = username + ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(2, 4)))
        pwd_pattern = local_random.randint(1, 4)
        if pwd_pattern == 1:
            password = username + local_random.choice(PASSWORD_SUFFIXES)
        elif pwd_pattern == 2:
            password = ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(6, 10)))
        elif pwd_pattern == 3:
            password = local_random.choice(NUMERIC_PATTERNS)
        else:
            password = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 12)))
        year = local_random.randint(2026, 2027)
        month = local_random.randint(1, 12)
        day = local_random.randint(1, 28)
        expire = f"{year}-{month:02d}-{day:02d}"
        return f"Server:{server}\nUsername:{username}\nPassword:{password}\nExpire:{expire}"
    elif pair_type == '13':
        # M3U Plus URL
        domain = local_random.choice(IPTV_SERVER_DOMAINS)
        user = local_random.choice(NAME_BASED_USERNAMES)
        if local_random.random() < 0.5:
            user = user + ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(2, 4)))
        pwd = user + local_random.choice(PASSWORD_SUFFIXES)
        if ':' in domain and domain.split(':')[-1].isdigit():
            url = f"http://{domain}/get.php?username={user}&password={pwd}&type=m3u_plus"
        else:
            port = local_random.choice([80, 8080, 8888, 25461])
            url = f"http://{domain}:{port}/get.php?username={user}&password={pwd}&type=m3u_plus"
        return url
    elif pair_type == '14':
        # Name-based Key:Value - return simple format, sequential handles sub-options
        region = local_random.choice(['indian', 'pakistani', 'european', 'american'])
        first_names = {'indian': INDIAN_FIRST_NAMES, 'pakistani': PAKISTANI_FIRST_NAMES, 'european': EUROPEAN_FIRST_NAMES, 'american': AMERICAN_FIRST_NAMES}[region]
        last_names = {'indian': INDIAN_LAST_NAMES, 'pakistani': PAKISTANI_LAST_NAMES, 'european': EUROPEAN_LAST_NAMES, 'american': AMERICAN_LAST_NAMES}[region]
        first = local_random.choice(first_names).capitalize()
        last = local_random.choice(last_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([f"{first}{last}{num}", f"{first}.{last}{num}", f"{first}_{last}{num}"])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '15':
        # Numeric Patterns - return simple format
        r = local_random.random()
        if r < 0.4:
            # Same
            if key_length:
                num = ''.join(local_random.choice(string.digits) for _ in range(key_length))
            else:
                num = local_random.choice(NUMERIC_PATTERNS) if local_random.random() < 0.3 else ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(6, 8)))
            return f"{num}:{num}"
        elif r < 0.7:
            # Similar
            if key_length:
                base = ''.join(local_random.choice(string.digits) for _ in range(key_length))
            else:
                base = local_random.choice(NUMERIC_PATTERNS) if local_random.random() < 0.5 else ''.join(local_random.choice(string.digits) for _ in range(6))
            if len(base) >= 4:
                prefix = base[:-2]
                suffix1 = base[-2:]
                suffix2 = f"{local_random.randint(0, 99):02d}"
                while suffix2 == suffix1:
                    suffix2 = f"{local_random.randint(0, 99):02d}"
                return f"{prefix}{suffix1}:{prefix}{suffix2}"
            else:
                return f"{base}:{base}"
        else:
            # From samples
            num = local_random.choice(NUMERIC_PATTERNS)
            return f"{num}:{num}"
    elif pair_type == '16':
        # MAC addresses only
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        return mac
    elif pair_type == '17':
        # Email:Password
        email = ''.join(local_random.choice(string.ascii_lowercase) for _ in range(local_random.randint(6, 12))) + '@' + local_random.choice(EMAIL_DOMAINS)
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        return f"{email}:{pwd}"
    elif pair_type == '18':
        # Random Username:Password
        user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(6, 12)))
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        return f"{user}:{pwd}"
    elif pair_type == '19':
        # Name:name@separator (separator: 1-3 chars, no ',",^~`)
        name1 = local_random.choice(NAME_BASED_USERNAMES)
        name2 = local_random.choice(NAME_BASED_USERNAMES)
        if local_random.random() < 0.5:
            name1 = name1 + ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(2, 4)))
        if local_random.random() < 0.5:
            name2 = name2 + ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(2, 4)))
        sep_length = local_random.randint(1, 3)
        # Exclude problematic chars: ',",^~` + +,*,<,>,/,\,?
        separator = ''.join(local_random.choice(SAFE_CHARS) for _ in range(sep_length))
        return f"{name1}:{name2}{separator}"
    elif pair_type == '20':
        # Number:number@separator (separator: 1-3 chars, no ',",^~` + +,*,<,>,/,\,?)
        if local_random.random() < 0.5:
            num1 = local_random.choice(NUMERIC_PATTERNS)
        else:
            num1 = ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(6, 8)))
        if local_random.random() < 0.5:
            num2 = local_random.choice(NUMERIC_PATTERNS)
        else:
            num2 = ''.join(local_random.choice(string.digits) for _ in range(local_random.randint(6, 8)))
        sep_length = local_random.randint(1, 3)
        # Exclude problematic chars: ',",^~` + +,*,<,>,/,\,?
        separator = ''.join(local_random.choice(SAFE_CHARS) for _ in range(sep_length))
        return f"{num1}:{num2}{separator}"
    return ""


def generate_combos_parallel(count, key_length, value_length, pair_type, prefix=None, num_threads=None):
    """Generate combos using multiple threads."""
    if num_threads is None:
        num_threads = min(32, (os.cpu_count() or 4) * 4)
    
    combos = [None] * count
    start_time = time.time()
    
    # Prepare arguments for each worker
    args_list = [(i, count, key_length, value_length, pair_type, prefix) for i in range(count)]
    
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_to_index = {executor.submit(generate_single, args): args[0] for args in args_list}
        
        completed = 0
        for future in as_completed(future_to_index):
            index = future_to_index[future]
            try:
                result = future.result()
                combos[index] = result
            except Exception as e:
                combos[index] = ""
            completed += 1
            show_progress(completed, count, start_time, "Generating: ")
    
    sys.stdout.write('\n')
    sys.stdout.flush()
    return [c for c in combos if c]


def generate_combos_sequential(count, key_length, value_length, pair_type):
    """Generate combos sequentially (original method)."""
    combos = []
    start_time = time.time()
    
    def update_progress(i):
        show_progress(i + 1, count, start_time, "Generating: ")
    
    if pair_type == '1':
        # Random Alphanumeric Key:Value (different)
        type_label = "ALPHANUM"
        pair_label = "KEYVALUE"
        for i in range(count):
            key = generate_alphanumeric(key_length)
            value = generate_alphanumeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '2':
        # Random Alphanumeric Key:Key (same)
        type_label = "ALPHANUM"
        pair_label = "KEYKEY"
        for i in range(count):
            key = generate_alphanumeric(key_length)
            combos.append(f"{key}:{key}")
            update_progress(i)
    
    elif pair_type == '3':
        # Random Numeric Key:Value (different)
        type_label = "NUMERIC"
        pair_label = "KEYVALUE"
        for i in range(count):
            key = generate_numeric(key_length)
            value = generate_numeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '4':
        # Random Numeric Key:Key (same)
        type_label = "NUMERIC"
        pair_label = "KEYKEY"
        for i in range(count):
            key = generate_numeric(key_length)
            combos.append(f"{key}:{key}")
            update_progress(i)
    
    elif pair_type == '5':
        # Mixed Key:Value (Alphanumeric key : Numeric value)
        type_label = "MIXED"
        pair_label = "ALPHANUM_NUMERIC"
        for i in range(count):
            key = generate_alphanumeric(key_length)
            value = generate_numeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '6':
        # Mixed Key:Value (Numeric key : Alphanumeric value)
        type_label = "MIXED"
        pair_label = "NUMERIC_ALPHANUM"
        for i in range(count):
            key = generate_numeric(key_length)
            value = generate_alphanumeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '7':
        # Known IPTV Portal Defaults
        type_label = "IPTV"
        pair_label = "PORTALDEFAULTS"
        for i, (user, pwd) in enumerate(IPTV_PORTAL_DEFAULTS):
            if i >= count:
                break
            combos.append(f"{user}:{pwd}")
            update_progress(i)
        while len(combos) < count:
            user = generate_alphanumeric(key_length)
            pwd = generate_alphanumeric(value_length)
            combos.append(f"{user}:{pwd}")
            update_progress(len(combos) - 1)
    
    elif pair_type == '8':
        # MAC Address pairs - sub-menu for specific format
        mac_format = input("  MAC format:\n   1. MAC:MAC\n   2. MAC:PIN\n   3. MAC:PortalURL\n   4. MAC:User:Pass\n   Enter choice (1-4) [1]: ").strip() or '1'
        if mac_format == '1':
            type_label = "IPTV"
            pair_label = "MACMAC"
            for i in range(count):
                mac = generate_mac_address()
                combos.append(f"{mac}:{mac}")
                update_progress(i)
        elif mac_format == '2':
            type_label = "IPTV"
            pair_label = "MACPIN"
            for i in range(count):
                mac = generate_mac_address()
                pin = random.choice(IPTV_COMMON_PINS)
                combos.append(f"{mac}:{pin}")
                update_progress(i)
        elif mac_format == '3':
            type_label = "IPTV"
            pair_label = "MACPORTAL"
            for i in range(count):
                mac = generate_mac_address()
                portal = generate_portal_url()
                combos.append(f"{mac}:{portal}")
                update_progress(i)
        elif mac_format == '4':
            type_label = "IPTV"
            pair_label = "MACUSERPASS"
            for i in range(count):
                mac = generate_mac_address()
                user, pwd = random.choice(IPTV_PORTAL_DEFAULTS)
                combos.append(f"{mac}:{user}:{pwd}")
                update_progress(i)
    
    elif pair_type == '9':
        # Portal User:Pass (IPTV panel login combos)
        portal_format = input("  Portal format:\n   1. Name-based (waleed:waleed1)\n   2. Numeric same (232312:232312)\n   3. Numeric similar (232312:232399)\n   4. From samples (mixed patterns)\n   Enter choice (1-4) [4]: ").strip() or '4'
        type_label = "IPTV"
        pair_label = "PORTALUSERPASS"
        for i in range(count):
            if portal_format == '1':
                combo = generate_name_password_suffix()
            elif portal_format == '2':
                combo = generate_numeric_username_password_same(key_length)
            elif portal_format == '3':
                combo = generate_numeric_username_password_similar(key_length)
            else:
                combo = generate_portal_user_pass()
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '10':
        # MAC:M3U_URL (MAC with m3u playlist URL)
        type_label = "IPTV"
        pair_label = "MACM3U"
        for i in range(count):
            mac = generate_mac_address()
            ip = f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
            port = random.choice(IPTV_PORTS)
            user = generate_alphanumeric(random.randint(6, 12))
            pwd = generate_alphanumeric(random.randint(8, 16))
            protocol = "https" if port == 443 else "http"
            m3u_url = f"{protocol}://{ip}:{port}/get.php?username={user}&password={pwd}&type=m3u_plus"
            combos.append(f"{mac}:{m3u_url}")
            update_progress(i)
    
    elif pair_type == '11':
        # Xtream Codes URL (user:pass@url format)
        type_label = "IPTV"
        pair_label = "XTREAMCODES"
        for i in range(count):
            ip = f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
            port = random.choice(IPTV_PORTS)
            user = generate_alphanumeric(random.randint(6, 12))
            pwd = generate_alphanumeric(random.randint(8, 16))
            protocol = "https" if port == 443 else "http"
            url = f"{protocol}://{ip}:{port}"
            combos.append(f"{user}:{pwd}@{url}")
            update_progress(i)
    
    elif pair_type == '12':
        # Server:User:Pass:Expire (multi-line server format)
        type_label = "IPTV"
        pair_label = "SERVERUSERPASS"
        for i in range(count):
            combo = generate_server_user_pass_expire()
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '13':
        # M3U Plus URL (direct playlist URL)
        type_label = "IPTV"
        pair_label = "M3UPLUS"
        for i in range(count):
            combo = generate_m3u_plus_url()
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '14':
        # Name-based Key:Value (Indian/Pakistani/European/American names)
        name_region = input("  Region:\n   1. Indian\n   2. Pakistani\n   3. European\n   4. American\n   Enter choice (1-4) [1]: ").strip() or '1'
        name_type = input("  Type:\n   1. Name:Name (both names)\n   2. Name:Password (name with password)\n   3. FirstName:FirstName (first names only)\n   4. FirstName:Password (first names with password)\n   Enter choice (1-4) [1]: ").strip() or '1'
        
        regions = {'1': 'indian', '2': 'pakistani', '3': 'european', '4': 'american'}
        region = regions.get(name_region, 'indian')
        
        if name_type == '1':
            type_label = "NAMES"
            pair_label = f"{region.upper()}_NAMES"
            for i in range(count):
                combo = generate_name_pair(region, key_length, value_length)
                combos.append(combo)
                update_progress(i)
        elif name_type == '2':
            type_label = "NAMES"
            pair_label = f"{region.upper()}_NAME_PASS"
            for i in range(count):
                combo = generate_name_password_pair(region, key_length, value_length)
                combos.append(combo)
                update_progress(i)
        elif name_type == '3':
            type_label = "NAMES"
            pair_label = f"{region.upper()}_FIRSTONLY_NAMES"
            for i in range(count):
                combo = generate_firstname_only_pair(region, key_length, value_length)
                combos.append(combo)
                update_progress(i)
        else:
            type_label = "NAMES"
            pair_label = f"{region.upper()}_FIRSTONLY_PASS"
            for i in range(count):
                combo = generate_firstname_password_pair(region, key_length, value_length)
                combos.append(combo)
                update_progress(i)
    
    elif pair_type == '15':
        # Numeric Patterns (same, similar, from samples)
        num_format = input("  Format:\n   1. Same (232312:232312)\n   2. Similar (232312:232399)\n   3. From samples (mixed)\n   Enter choice (1-3) [3]: ").strip() or '3'
        type_label = "IPTV"
        if num_format == '1':
            pair_label = "NUMSAME"
            for i in range(count):
                combo = generate_numeric_username_password_same(key_length)
                combos.append(combo)
                update_progress(i)
        elif num_format == '2':
            pair_label = "NUMSIMILAR"
            for i in range(count):
                combo = generate_numeric_username_password_similar(key_length)
                combos.append(combo)
                update_progress(i)
        else:
            pair_label = "NUMSAMPLES"
            for i in range(count):
                # Mixed: 40% same, 30% similar, 30% from sample patterns
                r = random.random()
                if r < 0.4:
                    combo = generate_numeric_username_password_same(key_length)
                elif r < 0.7:
                    combo = generate_numeric_username_password_similar(key_length)
                else:
                    num = random.choice(NUMERIC_PATTERNS)
                    combo = f"{num}:{num}"
                combos.append(combo)
                update_progress(i)
    
    elif pair_type == '16':
        # MAC addresses only (one per line, custom prefix)
        type_label = "IPTV"
        pair_label = "MACONLY"
        prefix = input("  Enter MAC prefix pattern (e.g., 00:1A:79, 00:1B:44) or press Enter for random: ").strip()
        if prefix and not re.match(r'^([0-9A-Fa-f]{2}:){2,5}[0-9A-Fa-f]{2}$', prefix) and not re.match(r'^([0-9A-Fa-f]{2}:){2,5}$', prefix):
            print("  Invalid prefix format. Using random prefixes.")
            prefix = None
        for i in range(count):
            mac = generate_mac_address(prefix if prefix else None)
            combos.append(mac)
            update_progress(i)
    
    elif pair_type == '17':
        # Email:Password (random email:pass combos)
        type_label = "EMAILPASS"
        pair_label = "EMAILPASS"
        for i in range(count):
            email = generate_email()
            pwd = generate_password()
            combos.append(f"{email}:{pwd}")
            update_progress(i)
    
    elif pair_type == '18':
        # Random Username:Password (alphanumeric)
        type_label = "USERPASS"
        pair_label = "USERPASS"
        for i in range(count):
            user = generate_alphanumeric(random.randint(6, 12))
            pwd = generate_alphanumeric(random.randint(8, 16))
            combos.append(f"{user}:{pwd}")
            update_progress(i)
    
    elif pair_type == '19':
        # Name:name@separator (name + name with 1-3 char separator)
        type_label = "NAMESEP"
        pair_label = "NAME_NAME_SEP"
        for i in range(count):
            combo = generate_name_name_separator()
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '20':
        # Number:number@separator (number + number with 1-3 char separator)
        type_label = "NUMSEP"
        pair_label = "NUM_NUM_SEP"
        for i in range(count):
            combo = generate_number_number_separator()
            combos.append(combo)
            update_progress(i)
    
    sys.stdout.write('\n')
    sys.stdout.flush()
    return combos, type_label, pair_label


def generate_combos_parallel(count, key_length, value_length, pair_type, prefix=None, num_threads=None):
    """Generate combos using multiple threads."""
    if num_threads is None:
        num_threads = min(32, (os.cpu_count() or 4) * 4)
    
    combos = [None] * count
    start_time = time.time()
    
    # Prepare arguments for each worker
    args_list = [(i, count, key_length, value_length, pair_type, prefix) for i in range(count)]
    
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_to_index = {executor.submit(generate_single, args): args[0] for args in args_list}
        
        completed = 0
        for future in as_completed(future_to_index):
            index = future_to_index[future]
            try:
                result = future.result()
                combos[index] = result
            except Exception as e:
                combos[index] = ""
            completed += 1
            show_progress(completed, count, start_time, "Generating: ")
    
    sys.stdout.write('\n')
    sys.stdout.flush()
    return [c for c in combos if c]


def get_output_dir():
    """Return the directory generated files are written to, creating it if needed."""
    if IS_ANDROID or IS_TERMUX:
        output_dir = os.path.join("/sdcard", "combo")
    else:
        output_dir = os.path.join(os.getcwd(), "output")

    try:
        os.makedirs(output_dir, exist_ok=True)
    except (OSError, PermissionError):
        output_dir = os.getcwd()

    return output_dir


def write_output_file(combos, type_label, pair_label, key_length, value_length):
    """Write combos to file with specified naming pattern."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M")
    if key_length == value_length:
        filename = f"YS_COMBO_{type_label}_{pair_label}_{key_length}_{timestamp}.txt"
    else:
        filename = f"YS_COMBO_{type_label}_{pair_label}_K{key_length}_V{value_length}_{timestamp}.txt"

    filepath = os.path.join(get_output_dir(), filename)

    with open(filepath, 'w') as f:
        for combo in combos:
            f.write(combo + '\n')

    return filepath


def write_words_to_file(words, filepath):
    """Write one word per line to filepath, creating its directory if needed."""
    parent = os.path.dirname(os.path.abspath(filepath))
    os.makedirs(parent, exist_ok=True)

    with open(filepath, 'w') as f:
        for word in words:
            f.write(word + '\n')

    return filepath


def write_wordlist_file(words, type_label, length_label):
    """Write a wordlist (one word per line) to file with specified naming pattern."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M")
    filename = f"YS_WORDLIST_{type_label}_{length_label}_{timestamp}.txt"
    return write_words_to_file(words, os.path.join(get_output_dir(), filename))


# ---------------------------------------------------------------------------
# Command line interface (non-interactive wordlist generation)
# ---------------------------------------------------------------------------

def build_arg_parser():
    """Build the argument parser; running without arguments stays interactive."""
    parser = argparse.ArgumentParser(
        prog="combo_generator.py",
        description=(
            "YS Combo Generator - combo list and wordlist generator. "
            "Run without arguments for the interactive menu."
        ),
        epilog=(
            "examples:\n"
            "  python combo_generator.py --wordlist numeric --length 6 -n 100000\n"
            "  python combo_generator.py --wordlist alphanumeric --min-length 6 --max-length 9 -n 50000\n"
            "  python combo_generator.py --wordlist alphanumeric-symbols --length 8 -n 20000\n"
            "  python combo_generator.py --wordlist pattern --pattern '?l?l?l?l?d?d?s' -n 10000\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--wordlist",
        choices=list(WORDLIST_CHARSETS) + ["pattern"],
        help="generate a wordlist non-interactively with this character set",
    )
    parser.add_argument("-n", "--count", type=int, help="number of words to generate")
    parser.add_argument("--length", type=int, help="single word length")
    parser.add_argument("--min-length", type=int,
                        help="minimum word length (use with --max-length)")
    parser.add_argument("--max-length", type=int,
                        help="maximum word length (use with --min-length)")
    parser.add_argument("--pattern",
                        help="wordlist mask, e.g. '?l?l?d?d?s' (use with --wordlist pattern)")
    parser.add_argument("-o", "--output",
                        help="write to this file instead of the auto-named file in the output folder")
    return parser


def resolve_cli_lengths(args, parser):
    """Return (min_length, max_length) from --length or --min-length/--max-length."""
    if args.length is not None:
        if args.min_length is not None or args.max_length is not None:
            parser.error("use either --length or --min-length/--max-length, not both")
        if args.length < 1:
            parser.error("--length must be a positive number")
        return args.length, args.length

    if args.min_length is None or args.max_length is None:
        parser.error("--length, or both --min-length and --max-length, is required")
    if args.min_length < 1 or args.max_length < 1:
        parser.error("--min-length and --max-length must be positive numbers")

    min_length, max_length = args.min_length, args.max_length
    if max_length < min_length:
        min_length, max_length = max_length, min_length
        print(f"Swapped lengths to {min_length}-{max_length}.")

    return min_length, max_length


def run_wordlist_cli(args, parser):
    """Generate a wordlist from command-line flags and return an exit code."""
    if args.count is None:
        parser.error("--count/-n is required with --wordlist")
    if args.count < 1:
        parser.error("--count must be a positive number")

    tokens = None
    charset = None
    min_length = 0
    max_length = 0

    if args.wordlist == 'pattern':
        if not args.pattern:
            parser.error("--pattern is required with --wordlist pattern")
        if args.length is not None or args.min_length is not None or args.max_length is not None:
            parser.error("--length/--min-length/--max-length cannot be used with --wordlist pattern")
        try:
            tokens = parse_wordlist_pattern(args.pattern)
        except ValueError as error:
            parser.error(f"invalid --pattern: {error}")
        type_label = "PATTERN"
        length_label = f"PATTERN{len(tokens)}"
    else:
        if args.pattern:
            parser.error("--pattern can only be used with --wordlist pattern")
        type_label, charset = WORDLIST_CHARSETS[args.wordlist]
        min_length, max_length = resolve_cli_lengths(args, parser)
        length_label = str(min_length) if min_length == max_length else f"L{min_length}-{max_length}"

    words = create_wordlist(args.count, charset=charset, min_length=min_length,
                            max_length=max_length, tokens=tokens)
    if words is None:
        return 1

    if args.output:
        filepath = write_words_to_file(words, args.output)
    else:
        filepath = write_wordlist_file(words, type_label, length_label)

    print(f"\nSuccessfully generated {len(words):,} words")
    print(f"Output saved to: {filepath}")
    return 0


def main(argv=None):
    try:
        parser = build_arg_parser()
        args = parser.parse_args(argv)

        if args.wordlist:
            return run_wordlist_cli(args, parser)

        if any(value is not None for value in (args.count, args.length,
                                                args.min_length, args.max_length,
                                                args.pattern, args.output)):
            parser.error(
                "--count, --length, --min-length, --max-length, --pattern and "
                "--output require --wordlist"
            )

        print("What do you want to generate?")
        print("1. Combo list (key:value pairs)")
        print("2. Wordlist (one word per line)")
        while True:
            mode = input("Enter choice (1-2) [1]: ").strip() or '1'
            if mode in ('1', '2'):
                break
            print("Invalid choice. Enter 1 or 2.")

        if mode == '2':
            generate_wordlist_flow()
            return 0

        count, key_length, value_length, pair_type, use_threads, num_threads = get_user_input()
        
        if use_threads and count > 100:
            print(f"\nGenerating {count:,} combos using {num_threads} threads...")
            combos = generate_combos_parallel(count, key_length, value_length, pair_type, num_threads=num_threads)
            # Get labels for parallel generation
            type_labels = {
                '1': ('ALPHANUM', 'KEYVALUE'),
                '2': ('ALPHANUM', 'KEYKEY'),
                '3': ('NUMERIC', 'KEYVALUE'),
                '4': ('NUMERIC', 'KEYKEY'),
                '5': ('MIXED', 'ALPHANUM_NUMERIC'),
                '6': ('MIXED', 'NUMERIC_ALPHANUM'),
                '7': ('IPTV', 'PORTALDEFAULTS'),
                '8': ('IPTV', 'MACMIXED'),
                '9': ('IPTV', 'PORTALUSERPASS'),
                '10': ('IPTV', 'MACM3U'),
                '11': ('IPTV', 'XTREAMCODES'),
                '12': ('IPTV', 'SERVERUSERPASS'),
                '13': ('IPTV', 'M3UPLUS'),
                '14': ('NAMES', 'NAMES_MIXED'),
                '15': ('IPTV', 'NUMPATTERNS'),
                '16': ('IPTV', 'MACONLY'),
                '17': ('EMAILPASS', 'EMAILPASS'),
                '18': ('USERPASS', 'USERPASS'),
                '19': ('NAMESEP', 'NAME_NAME_SEP'),
                '20': ('NUMSEP', 'NUM_NUM_SEP'),
            }
            type_label, pair_label = type_labels.get(pair_type, ('UNKNOWN', 'UNKNOWN'))
        else:
            combos, type_label, pair_label = generate_combos_sequential(count, key_length, value_length, pair_type)
        
        filename = write_output_file(combos, type_label, pair_label, key_length, value_length)
        
        print(f"\nSuccessfully generated {len(combos):,} combos")
        print(f"Output saved to: {filename}")

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main())
