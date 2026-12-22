"""Work out a listing's brand from its title.

1. A brand name written anywhere in the title, in any capitalisation or spelling (the first one wins).
2. Otherwise a model name that only one brand makes ("TACKS XR 70 SKATES 9" is CCM).
3. Otherwise a brand name that is also an everyday word, only when it starts the title.
4. Otherwise "" - the site then leaves the listing out of the brand list instead of inventing a brand."""
import re

# brand -> spellings, matched as whole words in any case
NAMES = {
    "Bauer": r"(?:nike )?bauer\w*|baurr|baue|bau", "CCM": r"ccm(?:ft\d+|xbarbie)?", "Warrior": r"warrior", "True": r"true",
    "Sherwood": r"sherr?[- ]?wood\w*|shrwd", "Vaughn": r"vaughn?|vaugh", "Brian's": r"brian'?s", "Easton": r"easton",
    "Reebok": r"reebok|rbk", "Winnwell": r"winn*well", "Howies": r"howie'?s?", "A&R": r"a ?& ?r", "TronX": r"tron ?x|tron",
    "Mission": r"mission", "Itech": r"i-?tech", "Hespeler": r"[hk]espeler", "Koho": r"koho", "Jofa": r"jofa", "Graf": r"graf",
    "Tour": r"tour", "Alkali": r"alkali", "Mylec": r"mylec", "Franklin": r"franklin", "TPS": r"tps", "Tackla": r"tackla|takla",
    "STX": r"stx", "Shock Doctor": r"shock doctor|shock dr\.?|shockdoctor|shdr|gel max", "Pure Hockey": r"pure hockey|phx",
    "Pro Blackout": r"pro blackout", "Champro": r"champro", "Tuffterrys": r"tuff ?terr?ys", "Daoust": r"daoust",
    "Labeda": r"l[ae]beda", "Marsblade": r"marsblade", "Konixx": r"konixx", "Oakley": r"oakley", "Renfrew": r"renfrew",
    "Lizard Skins": r"lizard skins?", "Salming": r"salming", "Powertek": r"powertek", "Blue Sports": r"blue sports?",
    "Lake Placid": r"lake placid", "American Athletic": r"american athletic\w*", "Total Hockey": r"total hockey",
    "Riedell": r"riedell", "Ferland": r"ferland", "Bladerunner": r"bladerunner", "Rollerblade": r"rollerblade",
    "Roces": r"roces", "Cooper": r"cooper", "Louisville": r"louisville|tph", "Heaton": r"heaton", 
    "Sonic": r"sonic", "Helo": r"helo", "Lowry": r"lowry'?s?", "Tacki-Mac": r"tacki-?mac", "Buttendz": r"buttendz",
    "ProGuard": r"pro-?guard", "Verbero": r"verbero", "Torspo": r"torspo", "HockeyShot": r"hockeyshot", "Tovi": r"tovi",
    "Sportmask": r"sportmask", "Obo": r"obo", "EvoShield": r"evoshield", "McDavid": r"mcdavid", "Under Armour": r"under armou?r",
    "Superfeet": r"superfeet", "Harrow": r"harrow", "Passau": r"passau", "Simmons": r"simmons", "McKenney": r"mckenn[ea]?y|mckinney",
    "Bladetech": r"blade ?tech", "Fox 40": r"fox ?40", "Comp-O-Stik": r"comp-o-sti(?:k|ck)", "VukGripz": r"vukgripz",
    "Aegis": r"aegis", "Gongshow": r"gongshow", "Warroad": r"warroad", "Rebellion": r"rebellion|rebellinon",
    "Frontier": r"frontier", "Christian": r"christian", "Vic": r"vic", "Playmaker": r"playmaker", "Skaboots": r"skaboots",
    "Rollergard": r"roller-?guard|roller-?gard", "Stark": r"stark", "Mr. Zog's": r"mr\.? ?zogs?'?s?", "Nash": r"nash",
    "Hyperlite Sports": r"hyperlite sports", "Nike": r"nike", "Adidas": r"adidas", "Volt": r"volt hockey", "Green Biscuit": r"green biscuit",
    "Fischer": r"fischer", "Jamm": r"jamm", "Pearsox": r"pearsox", "Sisu": r"sisu", "Zippy's": r"zippy'?s",
}

# everyday words, model names, or first names that are also brands: only at the start of the title
START = {
    "Elite": r"elite", "Jackson": r"jackson", "Snipe": r"snipe", "Grit": r"grit",
    "Eagle": r"eagle", "DR": r"dr(?= )", "DBX": r"dbx", "Goon Guard": r"goon guard", "Crease": r"crease", "Infinity": r"infinity",
    "Cascade": r"cascade", "Force": r"force", "K2": r"k2", "Revision": r"revision",
    "Snipers Edge": r"snipers edge", "Hoser": r"hoser", "Lange": r"lange", "Swift": r"swift",
    "Canadien": r"canadien", "Flite": r"flite", "Striker": r"striker lace", "Pacific Rink": r"pacific rink",
    "Kemistry": r"kemistry", "HockeyStickMan": r"hsm(?= )", "Better Hockey": r"better hockey", "xHockeyProducts": r"x(?=[A-Z][a-z]+)",
}

# model names that one brand makes: (pattern, brand, model line)
MODELS = [
    (r"super ?tacks|ultra ?tacks|tacks?(?:70)?(?!i)|xf ?(?:pro|70|80|90|ghost)|xr ?(?:pro|7\d|8\d)", "CCM", "Tacks"),
    (r"jet ?spe?e?d\w*|ft\d{1,3}|ftw", "CCM", "Jetspeed"), (r"rib ?c(?:i)?ore?|rib (?=t)|trigger", "CCM", "Ribcor"),
    (r"next ?\d\d|^next", "CCM", "Next"),
    (r"axis", "CCM", "Axis"), (r"e-?flex|extreme flex", "CCM", "EFLEX"), (r"ytflex", "CCM", "YTFlex"), (r"phenom", "CCM", "Phenom"),
    (r"vapor\w*|hyperlite|flylite|fly ?(?:30|40|60|70|80|90|x|ti|pro)", "Bauer", "Vapor"),
    (r"sup?reme|ultrasonic|supra", "Bauer", "Supreme"), (r"supreme mach|mach", "Bauer", "Supreme"),
    (r"nexus", "Bauer", "Nexus"), (r"x-lp", "Bauer", "X-LP"), (r"x-?ls", "Bauer", "X-LS"), (r"gsx", "Bauer", "GSX"),
    (r"re-?akt", "Bauer", "Re-Akt"), (r"konekt", "Bauer", "Konekt"), (r"prodigy", "Bauer", "Prodigy"),
    (r"pulse ?2?", "Bauer", "Pulse"), (r"rsx", "Bauer", "RSX"), (r"^x(?= (?:hockey|skates?|goalie|senior|junior|int))", "Bauer", "X"),
    (r"proto(?: ?r)?(?= ?\d)|proto-?r", "Bauer", "Proto"), (r"nlp ?\d|tuuk|contour", "Bauer", ""),
    (r"covert|qr[estl]*[- ]?\d+t?", "Warrior", "Covert"), (r"alpha|lx ?\d*t?|lx3|lx2", "Warrior", "Alpha"),
    (r"novium ?2?", "Warrior", "Novium"), (r"ritual|ritaul", "Warrior", "Ritual"), (r"swagger", "Warrior", "Swagger"),
    (r"^rise", "Warrior", ""),
    (r"synergy|stealth(?= ?(?:rs|cx|s\d))", "Easton", ""), (r"ag5nt", "Bauer", ""), (r"sickick|ai nine", "Reebok", ""),
    (r"catalyst|cat ?\dx\d\w*", "True", "Catalyst"), (r"hzrdus", "True", "HZRDUS"), (r"project x", "True", "Project X"),
    (r"(?:hs ?)?code ?(?:tmp|encrypt|photon|ion)\w*|encrypt ?\d?", "Sherwood", "Code"), (r"(?:hs)?rekker\w*", "Sherwood", "Rekker"),
    (r"(?:hs)?pla?yrite|t60x?|5030|hs3092", "Sherwood", ""),
    (r"code ?(?:gx|\d+)", "Tour", ""), (r"amp ?\d{3}|[gr]xw\d|gw150", "Winnwell", ""), (r"slr ?\d|ventus", "Vaughn", "SLR / Ventus"), (r"^velocity", "Vaughn", "Velocity"), (r"^ion(?=.*goalie)", "Vaughn", "Ion"),
]


def _w(p):
    return re.compile(r"(?<![A-Za-z0-9])(?:" + p + r")(?![A-Za-z0-9])", re.I)


_NAMES = [(b, _w(p)) for b, p in NAMES.items()]
_START = [(b, re.compile(p) if p.startswith("x(") else re.compile("(?:" + p + r")(?![A-Za-z0-9])", re.I)) for b, p in START.items()]
_MODELS = [(_w(p), b, l) for p, b, l in MODELS]
FIRST_NAMES = {"Easton", "Jackson", "Mission", "Franklin", "Vaughn", "Nash", "Cooper", "Graf", "Simmons", "Christian", "Vic"}


def _prep(name):
    """Drop what only looks like a brand: the paint job on a pro stick, the player, the season code, the condition."""
    n = name.replace("\u2019", "'").replace("\u2122", " ").replace("\u00ae", " ")
    n = re.sub(r"'?\bdressed as\b[^']*'?", " ", n, flags=re.I)
    player = False
    m = re.match(r"\s*(?:left|right)\s+-\s+", n, re.I)            # "Left - Mark Stone Covert QRE 10 Pro ..."
    if m:
        n, player = n[m.end():], True
    m = re.match(r".{3,40}?\bpro stock\s*[-:]\s+(?=\S)", n, re.I)  # "Easton Cowan Pro Stock - Sherwood Code ..."
    if m:
        n = n[m.end():]
    n = re.sub(r"^[\s*\-]*(?:(?:new|used|like-new|s\d\d|20\d\d|nib|bar|in box|in store)\b[\s*:\-]*)+", "", n, flags=re.I)
    return n.strip() or name, player


def _model(n):
    best = None
    for rx, b, l in _MODELS:
        m = rx.search(n)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), b, l)
    return best


def brand(name):
    n, player = _prep(name)
    return _find(n, player) or _find(name, player)


def _find(n, player):
    hit = _model(n)
    if player and hit:
        return hit[1]
    best = None
    for b, rx in _NAMES:
        m = rx.search(n)
        if m and not (player and b in FIRST_NAMES) and (best is None or m.start() < best[0]):
            best = (m.start(), b)
    if best:
        return best[1]
    if hit:
        return hit[1]
    for b, rx in _START:
        if rx.match(n):
            return b
    return ""


def line(name, br):
    """Model line for titles the main rules miss ("TACKS XR 70"), only when it belongs to the listing's brand."""
    hit = _model(_prep(name)[0])
    return hit[2] if hit and hit[1] == br else ""
