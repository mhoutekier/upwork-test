"""Nickname and name equivalence mappings."""

NAME_EQUIVALENTS = {
    "robert": {"robert", "bob", "bobby", "rob", "robbie"},
    "william": {"william", "will", "bill", "billy", "willy"},
    "elizabeth": {"elizabeth", "liz", "lizzy", "beth", "betty", "eliza", "ellie"},
    "katherine": {"katherine", "catherine", "kate", "katie", "kathy", "cathy", "kat"},
    "michael": {"michael", "mike", "mikey", "mick"},
    "richard": {"richard", "rick", "ricky", "dick", "rich"},
    "james": {"james", "jim", "jimmy", "jamie"},
    "thomas": {"thomas", "tom", "tommy"},
    "joseph": {"joseph", "joe", "joey"},
    "daniel": {"daniel", "dan", "danny"},
    "edward": {"edward", "ed", "eddie", "ted", "teddy", "ned"},
    "alexander": {"alexander", "alex", "xander", "lex", "sasha", "aleksandr"},
    "jonathan": {"jonathan", "jon", "jonny", "jonathon"},
    "steven": {"steven", "steve", "stephen", "stephan"},
    "anthony": {"anthony", "tony", "ant"},
    "benjamin": {"benjamin", "ben", "benny", "benji"},
    "christopher": {"christopher", "chris", "topher"},
    "nicholas": {"nicholas", "nick", "nicky", "nicolas"},
    "patricia": {"patricia", "pat", "patty", "tricia"},
    "margaret": {"margaret", "maggie", "meg", "peggy", "marge"},
    "jennifer": {"jennifer", "jen", "jenny"},
    "samantha": {"samantha", "sam", "sammy"},
    "victoria": {"victoria", "vicky", "vic", "tori"},
    "theodore": {"theodore", "theo", "ted", "teddy"},
    "matthew": {"matthew", "matt", "matty"},
    "sean": {"sean", "shawn", "shaun"},
    
    "mohammed": {"mohammed", "muhammad", "mohamed", "mohammad", "muhammed"},
    "ahmed": {"ahmed", "ahmad"},
    "yusuf": {"yusuf", "youssef", "yousef", "joseph", "yosef"},
    "omar": {"omar", "umar"},
    "ali": {"ali"},
    "hassan": {"hassan", "hasan"},
    "hussein": {"hussein", "husain", "hussain"},
    "abdul": {"abdul", "abdel"},
    "abdulrahman": {"abdulrahman", "abdul rahman", "abdel rahman"},
    "fatima": {"fatima", "fatimah"},
    "aisha": {"aisha", "ayesha", "aishah"},
    
    "mikhail": {"mikhail", "michael", "misha"},
    "ivan": {"ivan", "john"},
    "aleksandr": {"aleksandr", "alexander", "alex", "sasha"},
    "dmitri": {"dmitri", "dmitry", "dimitri"},
    "nikolai": {"nikolai", "nicholas", "nikolay"},
    "sergei": {"sergei", "sergey", "serge"},
    "yuri": {"yuri", "yury", "yuriy"},
    "vladimir": {"vladimir", "vlad"},
    
    "jean": {"jean", "john"},
    "pierre": {"pierre", "peter"},
    "jacques": {"jacques", "james", "jack"},
    "guillaume": {"guillaume", "william"},
    
    "jose": {"jose", "joseph", "pepe"},
    "juan": {"juan", "john"},
    "carlos": {"carlos", "charles"},
    "diego": {"diego", "james"},
}

_VARIANT_TO_CANONICAL = {}
for canonical, variants in NAME_EQUIVALENTS.items():
    for variant in variants:
        if variant not in _VARIANT_TO_CANONICAL:
            _VARIANT_TO_CANONICAL[variant] = set()
        _VARIANT_TO_CANONICAL[variant].add(canonical)


def get_equivalent_names(name: str) -> set:
    name_lower = name.lower().strip()
    equivalents = {name_lower}
    
    if name_lower in _VARIANT_TO_CANONICAL:
        for canonical in _VARIANT_TO_CANONICAL[name_lower]:
            equivalents.update(NAME_EQUIVALENTS.get(canonical, set()))
    
    return equivalents


def are_names_equivalent(name1: str, name2: str) -> bool:
    n1, n2 = name1.lower().strip(), name2.lower().strip()
    if n1 == n2:
        return True
    return bool(get_equivalent_names(n1) & get_equivalent_names(n2))
