"""Allowlisted decorative room themes; never affects game rules."""
THEMES = ('default', 'space', 'royal', 'library', 'neon', 'ice', 'detective')

def normalize_theme(value):
    return value if isinstance(value, str) and value in THEMES else 'default'
