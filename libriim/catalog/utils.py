import unicodedata


def normalize(text):
    """Lowercase and drop accents, so 'femije' matches 'Fëmijë'."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))
