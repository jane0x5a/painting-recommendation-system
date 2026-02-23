import os
import sys
from pymongo import MongoClient, UpdateOne

ARTWORKS = [
    {
        "title":
        "Starry Night",
        "artist":
        "Vincent van Gogh",
        "year":
        1889,
        "tags": [
            "impressionism", "night", "sky", "stars", "swirling", "blue",
            "landscape"
        ]
    },
    {
        "title": "The Persistence of Memory",
        "artist": "Salvador Dali",
        "year": 1931,
        "tags":
        ["surrealism", "melting", "clocks", "time", "dreamlike", "desert"]
    },
    {
        "title": "Girl with a Pearl Earring",
        "artist": "Johannes Vermeer",
        "year": 1665,
        "tags":
        ["portrait", "dutch", "golden age", "earring", "baroque", "light"]
    },
    {
        "title": "The Great Wave off Kanagawa",
        "artist": "Katsushika Hokusai",
        "year": 1831,
        "tags":
        ["japanese", "woodblock", "wave", "ocean", "mount fuji", "nature"]
    },
    {
        "title":
        "Mona Lisa",
        "artist":
        "Leonardo da Vinci",
        "year":
        1503,
        "tags":
        ["portrait", "renaissance", "smile", "italian", "woman", "mysterious"]
    },
    {
        "title":
        "The Scream",
        "artist":
        "Edvard Munch",
        "year":
        1893,
        "tags": [
            "expressionism", "anxiety", "sky", "figure", "anguish",
            "norwegian", "emotion"
        ]
    },
    {
        "title":
        "Water Lilies",
        "artist":
        "Claude Monet",
        "year":
        1906,
        "tags": [
            "impressionism", "pond", "flowers", "nature", "water", "serene",
            "garden", "french"
        ]
    },
    {
        "title":
        "The Birth of Venus",
        "artist":
        "Sandro Botticelli",
        "year":
        1485,
        "tags": [
            "renaissance", "mythology", "venus", "goddess", "sea", "italian",
            "beauty"
        ]
    },
    {
        "title":
        "Guernica",
        "artist":
        "Pablo Picasso",
        "year":
        1937,
        "tags": [
            "cubism", "war", "suffering", "spanish", "monochrome", "figures",
            "chaos", "political"
        ]
    },
    {
        "title":
        "American Gothic",
        "artist":
        "Grant Wood",
        "year":
        1930,
        "tags": [
            "american", "regionalism", "portrait", "rural", "couple",
            "pitchfork", "farm"
        ]
    },
    {
        "title":
        "The Last Supper",
        "artist":
        "Leonardo da Vinci",
        "year":
        1498,
        "tags": [
            "renaissance", "religious", "jesus", "apostles", "italian",
            "fresco", "dramatic"
        ]
    },
    {
        "title":
        "The Night Watch",
        "artist":
        "Rembrandt van Rijn",
        "year":
        1642,
        "tags": [
            "baroque", "dutch", "militia", "portrait", "group", "light",
            "shadow"
        ]
    },
    {
        "title":
        "Las Meninas",
        "artist":
        "Diego Velázquez",
        "year":
        1656,
        "tags": [
            "baroque", "spanish", "royal", "portrait", "court", "mirror",
            "perspective"
        ]
    },
    {
        "title":
        "The Creation of Adam",
        "artist":
        "Michelangelo",
        "year":
        1512,
        "tags": [
            "renaissance", "religious", "fresco", "sistine", "god", "italian",
            "ceiling"
        ]
    },
    {
        "title":
        "A Sunday on La Grande Jatte",
        "artist":
        "Georges Seurat",
        "year":
        1886,
        "tags": [
            "pointillism", "french", "park", "leisure", "dots", "people",
            "river"
        ]
    },
    {
        "title":
        "Impression, Sunrise",
        "artist":
        "Claude Monet",
        "year":
        1872,
        "tags": [
            "impressionism", "harbor", "sunrise", "boats", "orange", "french",
            "fog"
        ]
    },
    {
        "title":
        "The Swing",
        "artist":
        "Jean-Honoré Fragonard",
        "year":
        1767,
        "tags": [
            "rococo", "french", "garden", "playful", "aristocratic", "pastel",
            "swing"
        ]
    },
    {
        "title":
        "Arrangement in Grey and Black No. 1",
        "artist":
        "James McNeill Whistler",
        "year":
        1871,
        "tags": [
            "portrait", "mother", "grey", "american", "minimalist", "seated",
            "tonal"
        ]
    },
    {
        "title":
        "The Hay Wain",
        "artist":
        "John Constable",
        "year":
        1821,
        "tags": [
            "romanticism", "english", "landscape", "rural", "river", "cart",
            "nature"
        ]
    },
    {
        "title":
        "Saturn Devouring His Son",
        "artist":
        "Francisco Goya",
        "year":
        1823,
        "tags": [
            "dark", "mythology", "saturn", "horror", "spanish", "monster",
            "black paintings"
        ]
    },
    {
        "title":
        "Self-Portrait with Thorn Necklace",
        "artist":
        "Frida Kahlo",
        "year":
        1940,
        "tags": [
            "surrealism", "self-portrait", "mexican", "pain", "symbolism",
            "animals", "woman"
        ]
    },
    {
        "title":
        "Campbell's Soup Cans",
        "artist":
        "Andy Warhol",
        "year":
        1962,
        "tags": [
            "pop art", "american", "consumerism", "repetition", "commercial",
            "silkscreen"
        ]
    },
]


def main():
    uri = os.environ.get("MONGODB_URI")
    db_name = os.environ.get("MONGODB_DB")

    if not uri:
        print("ERROR: MONGODB_URI is not set.", file=sys.stderr)
        sys.exit(1)
    if not db_name:
        print("ERROR: MONGODB_DB is not set.", file=sys.stderr)
        sys.exit(1)

    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    collection = client[db_name]["artworks"]

    ops = [
        UpdateOne(
            {
                "title": a["title"],
                "artist": a["artist"]
            },
            {"$setOnInsert": a},
            upsert=True,
        ) for a in ARTWORKS
    ]

    result = collection.bulk_write(ops, ordered=False)
    print(
        f"Inserted: {result.upserted_count}  Already existed (skipped): {len(ARTWORKS) - result.upserted_count}"
    )


if __name__ == "__main__":
    main()
