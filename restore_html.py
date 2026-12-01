#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import glob

# Create reverse mapping to fix the emoji corruption
emoji_to_char = {
    '📋': '',  # Remove clipboard emoji
    '🔑': '<',  # Replace key emoji with less than
    '🧾': '>',  # Replace receipt emoji with greater than
    '🚪': '=',  # Replace door emoji with equals
    'İ': '0',  # Turkish I to 0
    'ı': '1',  # Turkish dotless i to 1
    'ö': 'o',  # Turkish o with umlaut
    'ü': 'u',  # Turkish u with umlaut
    'ş': 's',  # Turkish s with cedilla


 'ğ': 'g',  # Turkish g with breve
    'ç': 'c',  # Turkish c with cedilla
}

def restore_file(filepath):
    """Restore a corrupted HTML file"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # Remove all emoji corruption
        for emoji, char in emoji_to_char.items():
            content = content.replace(emoji, char)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✓ Restored: {filepath}")
        return True
    except Exception as e:
        print(f"✗ Error: {filepath}: {e}")
        return False

def main():
    base_dir = '/Users/ahmedtahacetintas/Desktop/apartmanai/frontend'
    html_files = glob.glob(os.path.join(base_dir, '**/*.html'), recursive=True)

    print(f"Restoring {len(html_files)} HTML files\n")

    for filepath in sorted(html_files):
        restore_file(filepath)

    print("\n" + "="*50)
    print("Restoration complete")
    print("="*50)

if __name__ == '__main__':
    main()
