import random
import string
import datetime
import sys
import time
import threading
import os
import platform
from concurrent.futures import ThreadPoolExecutor, as_completed
import re


"""
YS Combo Generator - Advanced Combo List Generator
===================================================

A Python tool for generating combo lists (key:value pairs) for various use cases
including IPTV, account testing, and security research.

FEATURES:
---------
1. Multiple Combo Types (17 total):
   - email:password (random email:pass combos)
   - username:password (random user:pass combos)
   - key:value (different) - Random alphanumeric
   - key:key (same) - Random alphanumeric
   - key:value (different) - Random numeric only
   - key:key (same) - Random numeric only
   - Known IPTV portal defaults (admin:admin, mag:mag, etc.)
   - MAC:MAC pairs (MAG/STB device MAC addresses)
   - MAC:PIN pairs (MAC with common IPTV PIN codes)
   - MAC:PortalURL (MAC with portal URL)
   - MAC:User:Pass (MAC with portal credentials)
   - Portal User:Pass (IPTV panel login combos)
   - MAC:M3U_URL (MAC with m3u playlist URL)
   - User:Pass@URL (Xtream Codes format: user:pass@url)
   - MAC addresses only (one per line, custom prefix)
   - Alphanumeric Key : Numeric Value (separate lengths)
   - Numeric Key : Alphanumeric Value (separate lengths)

2. Flexible Length Options:
   - Same length for key and value
   - Separate custom lengths for key and value
   - NEW: Alphanumeric key with numeric value (different lengths)
   - NEW: Numeric key with alphanumeric value (different lengths)

3. Multi-threading Support:
   - Parallel generation for large batches (1000+ combos)
   - Configurable thread count
   - Progress tracking with ETA

4. IPTV-Specific Features:
   - Known MAG/Infomir MAC prefixes (00:1A:79, 00:1B:44, etc.)
   - Common portal default credentials
   - Common PIN codes for parental locks
   - Portal paths and ports from real deployments

5. Output:
   - Auto-named files: YS_COMBO_[TYPE]_[PAIR]_[LENGTH]_[TIMESTAMP].txt
   - Different lengths: YS_COMBO_[TYPE]_[PAIR]_K{key_len}_V{val_len}_[TIMESTAMP].txt
   - On Android/Termux: Saved to /sdcard/combo/ folder

USAGE:
------
Run interactively: python combo_generator.py
Follow prompts to select type, count, lengths, and threading options.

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
        return random.choice(COMMON_PASSWORDS) + random.choice("!@#$%^&*")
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
    print("1.  email:password (random email:pass combos)")
    print("2.  username:password (random user:pass combos)")
    print("3.  key:value (different) - Random alphanumeric")
    print("4.  key:key (same) - Random alphanumeric")
    print("5.  key:value (different) - Random numeric only")
    print("6.  key:key (same) - Random numeric only")
    print("7.  Known IPTV portal defaults (admin:admin, mag:mag, etc.)")
    print("8.  MAC:MAC pairs (MAG/STB device MAC addresses)")
    print("9.  MAC:PIN pairs (MAC with common IPTV PIN codes)")
    print("10. MAC:PortalURL (MAC with portal URL)")
    print("11. MAC:User:Pass (MAC with portal credentials)")
    print("12. Portal User:Pass (IPTV panel login combos)")
    print("13. MAC:M3U_URL (MAC with m3u playlist URL)")
    print("14. User:Pass@URL (Xtream Codes format: user:pass@url)")
    print("15. MAC addresses only (one per line, custom prefix)")
    print("16. Alphanumeric key : Numeric value (different lengths)")
    print("17. Numeric key : Alphanumeric value (different lengths)")
    print("18. Indian names : names (e.g., RahulSharma123:AnitaPatel456)")
    print("19. Pakistani names : names (e.g., AliKhan456:FatimaAli789)")
    print("20. European names : names (e.g., HansMueller789:AnnaSchmidt123)")
    print("21. American names : names (e.g., JohnSmith999:EmilyJohnson456)")
    print("22. Indian names : passwords (e.g., RahulSharma123:Pass1234)")
    print("23. Pakistani names : passwords (e.g., AliKhan456:Pass4567)")
    print("24. European names : passwords (e.g., HansMueller789:Pass7890)")
    print("25. American names : passwords (e.g., JohnSmith999:Pass9999)")
    print("26. Indian first names only : names (variations)")
    print("27. Pakistani first names only : names (variations)")
    print("28. European first names only : names (variations)")
    print("29. American first names only : names (variations)")
    print("30. Indian first names only : passwords (variations)")
    print("31. Pakistani first names only : passwords (variations)")
    print("32. European first names only : passwords (variations)")
    print("33. American first names only : passwords (variations)")
    while True:
        pair_type = input("Enter choice (1-33): ").strip()
        if pair_type in [str(i) for i in range(1, 34)]:
            break
        print("Invalid choice. Enter 1-33.")
    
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
        email = ''.join(local_random.choice(string.ascii_lowercase) for _ in range(local_random.randint(6, 12))) + '@' + local_random.choice(EMAIL_DOMAINS)
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        return f"{email}:{pwd}"
    elif pair_type == '2':
        user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(6, 12)))
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        return f"{user}:{pwd}"
    elif pair_type == '3':
        key = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '4':
        key = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
        return f"{key}:{key}"
    elif pair_type == '5':
        key = ''.join(local_random.choice(string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '6':
        key = ''.join(local_random.choice(string.digits) for _ in range(key_length))
        return f"{key}:{key}"
    elif pair_type == '7':
        if i < len(IPTV_PORTAL_DEFAULTS):
            user, pwd = IPTV_PORTAL_DEFAULTS[i]
            return f"{user}:{pwd}"
        else:
            user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
            pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
            return f"{user}:{pwd}"
    elif pair_type == '8':
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        return f"{mac}:{mac}"
    elif pair_type == '9':
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        pin = local_random.choice(IPTV_COMMON_PINS)
        return f"{mac}:{pin}"
    elif pair_type == '10':
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        ip = f"{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}"
        port = local_random.choice(IPTV_PORTS)
        path = local_random.choice(IPTV_PORTAL_PATHS)
        protocol = "https" if port == 443 else "http"
        portal = f"{protocol}://{ip}:{port}{path}"
        return f"{mac}:{portal}"
    elif pair_type == '11':
        prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
        mac_parts = prefix_choice.split(':')
        remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        user, pwd = local_random.choice(IPTV_PORTAL_DEFAULTS)
        return f"{mac}:{user}:{pwd}"
    elif pair_type == '12':
        if i < len(IPTV_PORTAL_DEFAULTS):
            user, pwd = IPTV_PORTAL_DEFAULTS[i]
            return f"{user}:{pwd}"
        else:
            user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
            pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
            return f"{user}:{pwd}"
    elif pair_type == '13':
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
    elif pair_type == '14':
        ip = f"{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}.{local_random.randint(1, 255)}"
        port = local_random.choice(IPTV_PORTS)
        user = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(6, 12)))
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(local_random.randint(8, 16)))
        protocol = "https" if port == 443 else "http"
        url = f"{protocol}://{ip}:{port}"
        return f"{user}:{pwd}@{url}"
    elif pair_type == '15':
        if prefix:
            mac_parts = prefix.split(':')
            remaining = 6 - len(mac_parts)
        else:
            prefix_choice = local_random.choice(IPTV_MAC_PREFIXES)
            mac_parts = prefix_choice.split(':')
            remaining = 6 - len(mac_parts)
        for _ in range(remaining):
            mac_parts.append(f"{local_random.randint(0, 255):02X}")
        mac = ':'.join(mac_parts)
        return mac
    elif pair_type == '16':
        key = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '17':
        key = ''.join(local_random.choice(string.digits) for _ in range(key_length))
        value = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{value}"
    elif pair_type == '18':
        # Indian names : names
        first_names = INDIAN_FIRST_NAMES
        last_names = INDIAN_LAST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        last1 = local_random.choice(last_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        last2 = local_random.choice(last_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{last1}{num1}",
            f"{first1}.{last1}{num1}",
            f"{first1}_{last1}{num1}",
        ])
        value = local_random.choice([
            f"{first2}{last2}{num2}",
            f"{first2}.{last2}{num2}",
            f"{first2}_{last2}{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '19':
        # Pakistani names : names
        first_names = PAKISTANI_FIRST_NAMES
        last_names = PAKISTANI_LAST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        last1 = local_random.choice(last_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        last2 = local_random.choice(last_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{last1}{num1}",
            f"{first1}.{last1}{num1}",
            f"{first1}_{last1}{num1}",
        ])
        value = local_random.choice([
            f"{first2}{last2}{num2}",
            f"{first2}.{last2}{num2}",
            f"{first2}_{last2}{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '20':
        # European names : names
        first_names = EUROPEAN_FIRST_NAMES
        last_names = EUROPEAN_LAST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        last1 = local_random.choice(last_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        last2 = local_random.choice(last_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{last1}{num1}",
            f"{first1}.{last1}{num1}",
            f"{first1}_{last1}{num1}",
        ])
        value = local_random.choice([
            f"{first2}{last2}{num2}",
            f"{first2}.{last2}{num2}",
            f"{first2}_{last2}{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '21':
        # American names : names
        first_names = AMERICAN_FIRST_NAMES
        last_names = AMERICAN_LAST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        last1 = local_random.choice(last_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        last2 = local_random.choice(last_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{last1}{num1}",
            f"{first1}.{last1}{num1}",
            f"{first1}_{last1}{num1}",
        ])
        value = local_random.choice([
            f"{first2}{last2}{num2}",
            f"{first2}.{last2}{num2}",
            f"{first2}_{last2}{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '22':
        # Indian names : passwords
        first_names = INDIAN_FIRST_NAMES
        last_names = INDIAN_LAST_NAMES
        first = local_random.choice(first_names).capitalize()
        last = local_random.choice(last_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{last}{num}",
            f"{first}.{last}{num}",
            f"{first}_{last}{num}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '23':
        # Pakistani names : passwords
        first_names = PAKISTANI_FIRST_NAMES
        last_names = PAKISTANI_LAST_NAMES
        first = local_random.choice(first_names).capitalize()
        last = local_random.choice(last_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{last}{num}",
            f"{first}.{last}{num}",
            f"{first}_{last}{num}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '24':
        # European names : passwords
        first_names = EUROPEAN_FIRST_NAMES
        last_names = EUROPEAN_LAST_NAMES
        first = local_random.choice(first_names).capitalize()
        last = local_random.choice(last_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{last}{num}",
            f"{first}.{last}{num}",
            f"{first}_{last}{num}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '25':
        # American names : passwords
        first_names = AMERICAN_FIRST_NAMES
        last_names = AMERICAN_LAST_NAMES
        first = local_random.choice(first_names).capitalize()
        last = local_random.choice(last_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{last}{num}",
            f"{first}.{last}{num}",
            f"{first}_{last}{num}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '26':
        # Indian first names only : names (variations)
        first_names = INDIAN_FIRST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{num1}",
            f"{first1}{num1}{first1[:3].lower()}",
            f"{first1.lower()}{num1}",
            f"{first1[0].lower()}{first1[1:]}{num1}",
            f"{first1}_{num1}",
            f"{first1}.{num1}",
            f"{first1}{num1}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        value = local_random.choice([
            f"{first2}{num2}",
            f"{first2}{num2}{first2[:3].lower()}",
            f"{first2.lower()}{num2}",
            f"{first2[0].lower()}{first2[1:]}{num2}",
            f"{first2}_{num2}",
            f"{first2}.{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '27':
        # Pakistani first names only : names (variations)
        first_names = PAKISTANI_FIRST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{num1}",
            f"{first1}{num1}{first1[:3].lower()}",
            f"{first1.lower()}{num1}",
            f"{first1[0].lower()}{first1[1:]}{num1}",
            f"{first1}_{num1}",
            f"{first1}.{num1}",
            f"{first1}{num1}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        value = local_random.choice([
            f"{first2}{num2}",
            f"{first2}{num2}{first2[:3].lower()}",
            f"{first2.lower()}{num2}",
            f"{first2[0].lower()}{first2[1:]}{num2}",
            f"{first2}_{num2}",
            f"{first2}.{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '28':
        # European first names only : names (variations)
        first_names = EUROPEAN_FIRST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{num1}",
            f"{first1}{num1}{first1[:3].lower()}",
            f"{first1.lower()}{num1}",
            f"{first1[0].lower()}{first1[1:]}{num1}",
            f"{first1}_{num1}",
            f"{first1}.{num1}",
            f"{first1}{num1}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        value = local_random.choice([
            f"{first2}{num2}",
            f"{first2}{num2}{first2[:3].lower()}",
            f"{first2.lower()}{num2}",
            f"{first2[0].lower()}{first2[1:]}{num2}",
            f"{first2}_{num2}",
            f"{first2}.{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '29':
        # American first names only : names (variations)
        first_names = AMERICAN_FIRST_NAMES
        first1 = local_random.choice(first_names).capitalize()
        first2 = local_random.choice(first_names).capitalize()
        num1 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        num2 = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first1}{num1}",
            f"{first1}{num1}{first1[:3].lower()}",
            f"{first1.lower()}{num1}",
            f"{first1[0].lower()}{first1[1:]}{num1}",
            f"{first1}_{num1}",
            f"{first1}.{num1}",
            f"{first1}{num1}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        value = local_random.choice([
            f"{first2}{num2}",
            f"{first2}{num2}{first2[:3].lower()}",
            f"{first2.lower()}{num2}",
            f"{first2[0].lower()}{first2[1:]}{num2}",
            f"{first2}_{num2}",
            f"{first2}.{num2}",
        ])
        return f"{key}:{value}"
    elif pair_type == '30':
        # Indian first names only : passwords (variations)
        first_names = INDIAN_FIRST_NAMES
        first = local_random.choice(first_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{num}",
            f"{first}{num}{first[:3].lower()}",
            f"{first.lower()}{num}",
            f"{first[0].lower()}{first[1:]}{num}",
            f"{first}_{num}",
            f"{first}.{num}",
            f"{first}{num}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '31':
        # Pakistani first names only : passwords (variations)
        first_names = PAKISTANI_FIRST_NAMES
        first = local_random.choice(first_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{num}",
            f"{first}{num}{first[:3].lower()}",
            f"{first.lower()}{num}",
            f"{first[0].lower()}{first[1:]}{num}",
            f"{first}_{num}",
            f"{first}.{num}",
            f"{first}{num}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '32':
        # European first names only : passwords (variations)
        first_names = EUROPEAN_FIRST_NAMES
        first = local_random.choice(first_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{num}",
            f"{first}{num}{first[:3].lower()}",
            f"{first.lower()}{num}",
            f"{first[0].lower()}{first[1:]}{num}",
            f"{first}_{num}",
            f"{first}.{num}",
            f"{first}{num}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
    elif pair_type == '33':
        # American first names only : passwords (variations)
        first_names = AMERICAN_FIRST_NAMES
        first = local_random.choice(first_names).capitalize()
        num = str(local_random.randint(1, 9999)) if local_random.random() < 0.7 else ""
        key = local_random.choice([
            f"{first}{num}",
            f"{first}{num}{first[:3].lower()}",
            f"{first.lower()}{num}",
            f"{first[0].lower()}{first[1:]}{num}",
            f"{first}_{num}",
            f"{first}.{num}",
            f"{first}{num}{local_random.choice('abcdefghijklmnopqrstuvwxyz')}",
        ])
        pwd = ''.join(local_random.choice(string.ascii_letters + string.digits) for _ in range(value_length))
        return f"{key}:{pwd}"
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
        # email:password
        type_label = "EMAILPASS"
        pair_label = "EMAILPASS"
        for i in range(count):
            email = generate_email()
            pwd = generate_password()
            combos.append(f"{email}:{pwd}")
            update_progress(i)
    
    elif pair_type == '2':
        # username:password
        type_label = "USERPASS"
        pair_label = "USERPASS"
        for i in range(count):
            user = generate_alphanumeric(random.randint(6, 12))
            pwd = generate_password()
            combos.append(f"{user}:{pwd}")
            update_progress(i)
    
    elif pair_type == '3':
        # key:value (different) - alphanumeric
        type_label = "ALPHANUM"
        pair_label = "KEYVALUE"
        for i in range(count):
            key = generate_alphanumeric(key_length)
            value = generate_alphanumeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '4':
        # key:key (same) - alphanumeric
        type_label = "ALPHANUM"
        pair_label = "KEYKEY"
        for i in range(count):
            key = generate_alphanumeric(key_length)
            combos.append(f"{key}:{key}")
            update_progress(i)
    
    elif pair_type == '5':
        # key:value (different) - numeric
        type_label = "NUMERIC"
        pair_label = "KEYVALUE"
        for i in range(count):
            key = generate_numeric(key_length)
            value = generate_numeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '6':
        # key:key (same) - numeric
        type_label = "NUMERIC"
        pair_label = "KEYKEY"
        for i in range(count):
            key = generate_numeric(key_length)
            combos.append(f"{key}:{key}")
            update_progress(i)
    
    elif pair_type == '7':
        # Known IPTV portal defaults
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
        # MAC:MAC pairs
        type_label = "IPTV"
        pair_label = "MACMAC"
        for i in range(count):
            mac = generate_mac_address()
            combos.append(f"{mac}:{mac}")
            update_progress(i)
    
    elif pair_type == '9':
        # MAC:PIN pairs
        type_label = "IPTV"
        pair_label = "MACPIN"
        for i in range(count):
            mac = generate_mac_address()
            pin = random.choice(IPTV_COMMON_PINS)
            combos.append(f"{mac}:{pin}")
            update_progress(i)
    
    elif pair_type == '10':
        # MAC:PortalURL
        type_label = "IPTV"
        pair_label = "MACPORTAL"
        for i in range(count):
            mac = generate_mac_address()
            portal = generate_portal_url()
            combos.append(f"{mac}:{portal}")
            update_progress(i)
    
    elif pair_type == '11':
        # MAC:User:Pass
        type_label = "IPTV"
        pair_label = "MACUSERPASS"
        for i in range(count):
            mac = generate_mac_address()
            user, pwd = random.choice(IPTV_PORTAL_DEFAULTS)
            combos.append(f"{mac}:{user}:{pwd}")
            update_progress(i)
    
    elif pair_type == '12':
        # Portal User:Pass
        type_label = "IPTV"
        pair_label = "PORTALUSERPASS"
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
    
    elif pair_type == '13':
        # MAC:M3U_URL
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
    
    elif pair_type == '14':
        # User:Pass@URL (Xtream Codes format)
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
    
    elif pair_type == '15':
        # MAC addresses only with custom prefix
        type_label = "IPTV"
        pair_label = "MACONLY"
        prefix = input("Enter MAC prefix pattern (e.g., 00:1A:79, 00:1B:44) or press Enter for random: ").strip()
        if prefix and not re.match(r'^([0-9A-Fa-f]{2}:){2,5}[0-9A-Fa-f]{2}$', prefix) and not re.match(r'^([0-9A-Fa-f]{2}:){2,5}$', prefix):
            print("Invalid prefix format. Using random prefixes.")
            prefix = None
        for i in range(count):
            mac = generate_mac_address(prefix if prefix else None)
            combos.append(mac)
            update_progress(i)
    
    elif pair_type == '16':
        # Alphanumeric key : Numeric value (different lengths)
        type_label = "MIXED"
        pair_label = "ALPHANUM_NUMERIC"
        for i in range(count):
            key = generate_alphanumeric(key_length)
            value = generate_numeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '17':
        # Numeric key : Alphanumeric value (different lengths)
        type_label = "MIXED"
        pair_label = "NUMERIC_ALPHANUM"
        for i in range(count):
            key = generate_numeric(key_length)
            value = generate_alphanumeric(value_length)
            combos.append(f"{key}:{value}")
            update_progress(i)
    
    elif pair_type == '18':
        # Indian names : names
        type_label = "NAMES"
        pair_label = "INDIAN_NAMES"
        for i in range(count):
            combo = generate_name_pair('indian', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '19':
        # Pakistani names : names
        type_label = "NAMES"
        pair_label = "PAKISTANI_NAMES"
        for i in range(count):
            combo = generate_name_pair('pakistani', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '20':
        # European names : names
        type_label = "NAMES"
        pair_label = "EUROPEAN_NAMES"
        for i in range(count):
            combo = generate_name_pair('european', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '21':
        # American names : names
        type_label = "NAMES"
        pair_label = "AMERICAN_NAMES"
        for i in range(count):
            combo = generate_name_pair('american', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '22':
        # Indian names : passwords
        type_label = "NAMES"
        pair_label = "INDIAN_NAME_PASS"
        for i in range(count):
            combo = generate_name_password_pair('indian', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '23':
        # Pakistani names : passwords
        type_label = "NAMES"
        pair_label = "PAKISTANI_NAME_PASS"
        for i in range(count):
            combo = generate_name_password_pair('pakistani', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '24':
        # European names : passwords
        type_label = "NAMES"
        pair_label = "EUROPEAN_NAME_PASS"
        for i in range(count):
            combo = generate_name_password_pair('european', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '25':
        # American names : passwords
        type_label = "NAMES"
        pair_label = "AMERICAN_NAME_PASS"
        for i in range(count):
            combo = generate_name_password_pair('american', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '26':
        # Indian first names only : names
        type_label = "NAMES"
        pair_label = "INDIAN_FIRSTONLY_NAMES"
        for i in range(count):
            combo = generate_firstname_only_pair('indian', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '27':
        # Pakistani first names only : names
        type_label = "NAMES"
        pair_label = "PAKISTANI_FIRSTONLY_NAMES"
        for i in range(count):
            combo = generate_firstname_only_pair('pakistani', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '28':
        # European first names only : names
        type_label = "NAMES"
        pair_label = "EUROPEAN_FIRSTONLY_NAMES"
        for i in range(count):
            combo = generate_firstname_only_pair('european', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '29':
        # American first names only : names
        type_label = "NAMES"
        pair_label = "AMERICAN_FIRSTONLY_NAMES"
        for i in range(count):
            combo = generate_firstname_only_pair('american', key_length, value_length)
            combos.append(combo)
            update_progress(i)
    
    elif pair_type == '30':
        # Indian first names only : passwords
        type_label = "NAMES"
        pair_label = "INDIAN_FIRSTONLY_PASS"
        for i in range(count):
            first_names = INDIAN_FIRST_NAMES
            first = random.choice(first_names).capitalize()
            num = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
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
            pwd = generate_alphanumeric(value_length) if value_length else generate_password()
            combos.append(f"{key}:{pwd}")
            update_progress(i)
    
    elif pair_type == '31':
        # Pakistani first names only : passwords
        type_label = "NAMES"
        pair_label = "PAKISTANI_FIRSTONLY_PASS"
        for i in range(count):
            first_names = PAKISTANI_FIRST_NAMES
            first = random.choice(first_names).capitalize()
            num = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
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
            pwd = generate_alphanumeric(value_length) if value_length else generate_password()
            combos.append(f"{key}:{pwd}")
            update_progress(i)
    
    elif pair_type == '32':
        # European first names only : passwords
        type_label = "NAMES"
        pair_label = "EUROPEAN_FIRSTONLY_PASS"
        for i in range(count):
            first_names = EUROPEAN_FIRST_NAMES
            first = random.choice(first_names).capitalize()
            num = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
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
            pwd = generate_alphanumeric(value_length) if value_length else generate_password()
            combos.append(f"{key}:{pwd}")
            update_progress(i)
    
    elif pair_type == '33':
        # American first names only : passwords
        type_label = "NAMES"
        pair_label = "AMERICAN_FIRSTONLY_PASS"
        for i in range(count):
            first_names = AMERICAN_FIRST_NAMES
            first = random.choice(first_names).capitalize()
            num = str(random.randint(1, 9999)) if random.random() < 0.7 else ""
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
            pwd = generate_alphanumeric(value_length) if value_length else generate_password()
            combos.append(f"{key}:{pwd}")
            update_progress(i)
    
    sys.stdout.write('\n')
    sys.stdout.flush()
    return combos, type_label, pair_label


def write_output_file(combos, type_label, pair_label, key_length, value_length):
    """Write combos to file with specified naming pattern."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M")
    if key_length == value_length:
        filename = f"YS_COMBO_{type_label}_{pair_label}_{key_length}_{timestamp}.txt"
    else:
        filename = f"YS_COMBO_{type_label}_{pair_label}_K{key_length}_V{value_length}_{timestamp}.txt"
    
    # Determine output directory
    if IS_ANDROID or IS_TERMUX:
        output_dir = os.path.join("/sdcard", "combo")
    else:
        output_dir = os.path.join(os.getcwd(), "output")
    
    try:
        os.makedirs(output_dir, exist_ok=True)
    except (OSError, PermissionError):
        output_dir = os.getcwd()
    
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w') as f:
        for combo in combos:
            f.write(combo + '\n')
    
    return filepath


def main():
    try:
        count, key_length, value_length, pair_type, use_threads, num_threads = get_user_input()
        
        if use_threads and count > 100:
            print(f"\nGenerating {count:,} combos using {num_threads} threads...")
            combos = generate_combos_parallel(count, key_length, value_length, pair_type, num_threads=num_threads)
            # Get labels for parallel generation
            type_labels = {
                '1': ('EMAILPASS', 'EMAILPASS'),
                '2': ('USERPASS', 'USERPASS'),
                '3': ('ALPHANUM', 'KEYVALUE'),
                '4': ('ALPHANUM', 'KEYKEY'),
                '5': ('NUMERIC', 'KEYVALUE'),
                '6': ('NUMERIC', 'KEYKEY'),
                '7': ('IPTV', 'PORTALDEFAULTS'),
                '8': ('IPTV', 'MACMAC'),
                '9': ('IPTV', 'MACPIN'),
                '10': ('IPTV', 'MACPORTAL'),
                '11': ('IPTV', 'MACUSERPASS'),
                '12': ('IPTV', 'PORTALUSERPASS'),
                '13': ('IPTV', 'MACM3U'),
                '14': ('IPTV', 'XTREAMCODES'),
                '15': ('IPTV', 'MACONLY'),
                '16': ('MIXED', 'ALPHANUM_NUMERIC'),
                '17': ('MIXED', 'NUMERIC_ALPHANUM'),
                '18': ('NAMES', 'INDIAN_NAMES'),
                '19': ('NAMES', 'PAKISTANI_NAMES'),
                '20': ('NAMES', 'EUROPEAN_NAMES'),
                '21': ('NAMES', 'AMERICAN_NAMES'),
                '22': ('NAMES', 'INDIAN_PASS'),
                '23': ('NAMES', 'PAKISTANI_PASS'),
                '24': ('NAMES', 'EUROPEAN_PASS'),
                '25': ('NAMES', 'AMERICAN_PASS'),
                '26': ('NAMES', 'INDIAN_FIRSTONLY_NAMES'),
                '27': ('NAMES', 'PAKISTANI_FIRSTONLY_NAMES'),
                '28': ('NAMES', 'EUROPEAN_FIRSTONLY_NAMES'),
                '29': ('NAMES', 'AMERICAN_FIRSTONLY_NAMES'),
                '30': ('NAMES', 'INDIAN_FIRSTONLY_PASS'),
                '31': ('NAMES', 'PAKISTANI_FIRSTONLY_PASS'),
                '32': ('NAMES', 'EUROPEAN_FIRSTONLY_PASS'),
                '33': ('NAMES', 'AMERICAN_FIRSTONLY_PASS'),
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
    main()