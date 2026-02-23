ARTWORKS = [
    {"id": 1, "title": "Starry Night", "artist": "Vincent van Gogh", "tags": ["impressionism", "night", "sky", "swirling", "blue", "stars", "moon", "landscape"]},
    {"id": 2, "title": "The Persistence of Memory", "artist": "Salvador Dali", "tags": ["surrealism", "melting", "clocks", "time", "dreamlike", "desert"]},
    {"id": 3, "title": "Girl with a Pearl Earring", "artist": "Johannes Vermeer", "tags": ["portrait", "dutch", "golden age", "earring", "girl", "baroque", "light"]},
    {"id": 4, "title": "The Great Wave off Kanagawa", "artist": "Katsushika Hokusai", "tags": ["japanese", "woodblock", "wave", "ocean", "sea", "mount fuji", "nature"]},
    {"id": 5, "title": "Mona Lisa", "artist": "Leonardo da Vinci", "tags": ["portrait", "renaissance", "smile", "italian", "woman", "mysterious", "landscape"]},
    {"id": 6, "title": "The Scream", "artist": "Edvard Munch", "tags": ["expressionism", "anxiety", "sky", "figure", "anguish", "norwegian", "emotion"]},
    {"id": 7, "title": "Water Lilies", "artist": "Claude Monet", "tags": ["impressionism", "pond", "flowers", "nature", "water", "serene", "garden", "french"]},
    {"id": 8, "title": "The Birth of Venus", "artist": "Sandro Botticelli", "tags": ["renaissance", "mythology", "venus", "goddess", "sea", "italian", "beauty"]},
    {"id": 9, "title": "Guernica", "artist": "Pablo Picasso", "tags": ["cubism", "war", "suffering", "spanish", "monochrome", "figures", "chaos", "political"]},
    {"id": 10, "title": "American Gothic", "artist": "Grant Wood", "tags": ["american", "regionalism", "portrait", "rural", "couple", "pitchfork", "farm"]},
]


def _score(artwork: dict, terms: list[str]) -> int:
    haystack = " ".join(
        [artwork["title"], artwork["artist"]] + artwork["tags"]
    ).lower()
    return sum(1 for term in terms if term in haystack)


def rank(candidates: list[dict], query: str) -> list[dict]:
    terms = query.lower().split()
    scored = sorted(
        [{"score": _score(a, terms), **a} for a in candidates],
        key=lambda x: x["score"],
        reverse=True,
    )
    return [
        {"id": a["id"], "title": a["title"], "artist": a["artist"], "score": a["score"]}
        for a in scored[:5]
    ]
