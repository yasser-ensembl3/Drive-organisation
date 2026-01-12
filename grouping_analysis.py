#!/usr/bin/env python3
"""
Analyze files in a Drive folder and suggest intelligent groupings
to minimize loose files.
"""

import json
import re
from collections import defaultdict
from datetime import datetime

def load_resources_data():
    with open('resources_to_organize.json', 'r') as f:
        return json.load(f)

def analyze_and_group(data):
    """Analyze items and return suggested groupings."""

    # Get items, excluding already-processed ones
    items = data.get('items', [])

    # IDs already processed (duplicates, recordings, test files)
    processed_ids = set()
    for dup_list in data.get('duplicates', {}).values():
        for item in dup_list[1:]:  # Keep first, mark others as processed
            processed_ids.add(item['id'])
    for rec in data.get('recordings', []):
        processed_ids.add(rec['id'])
    for test in data.get('test_files', []):
        processed_ids.add(test['id'])

    # Filter out processed items and folders
    remaining = [
        item for item in items
        if item['id'] not in processed_ids and item['type'] == 'file'
    ]

    # Keep track of folders (already organized)
    folders = [item for item in items if item['type'] == 'folder']

    # Define grouping patterns
    groupings = {
        'Tao Te Ching Book': {
            'patterns': [
                r'chapter\s*\d',
                r'chapitre\s*\d',
                r'preface',
                r'tao te ching',
                r'道德经',
                r'contents$',
                r'to love$',
                r'titre$',
                r'backcover translation',
            ],
            'files': []
        },
        'Tao Business Resources': {
            'patterns': [
                r'tao.*(founder|business|marketing)',
                r'(founder|business).*tao',
                r'strat.*maketing.*tao',
                r'tao.*canvas',
                r'excerpts.*tao',
            ],
            'files': []
        },
        'E-commerce Product Data': {
            'patterns': [
                r'wedding.*\.csv',
                r'home.*garden.*\.csv',
                r'gifts.*special.*\.csv',
                r'toys.*hobbies.*\.csv',
                r'produits.*vari',
                r'samples_export',
                r'scraping.*produit',
                r'product.*scraping',
                r'données.*boutiques',
            ],
            'files': []
        },
        'Real Estate Analysis': {
            'patterns': [
                r'real estate',
                r'centris',
                r'inspection.*renovation',
                r'comparable.*immeuble',
                r'capture.*écran.*2025-08-05',  # Screenshots from that date
            ],
            'files': []
        },
        'Travel Planning': {
            'patterns': [
                r'trip.*mexico',
                r'voyage.*mexique',
                r'croisière',
            ],
            'files': []
        },
        'Financial Documents': {
            'patterns': [
                r'trading.*db',
                r'bet.*list',
                r'annual.*return',
                r'investor.*certification',
                r'power.*attorney',
            ],
            'files': []
        },
        'Customer Data Exports': {
            'patterns': [
                r'customer.*export',
                r'customer.*template',
                r'^mila',
                r'yasser.*tomba',
            ],
            'files': []
        },
        'API Credentials': {
            'patterns': [
                r'client_secret',
                r'1password.*emergency',
            ],
            'files': []
        },
        'Psychology & Content': {
            'patterns': [
                r'psychologie.*entrepren',
                r'pain.*point.*psychologie',
                r'comment.*faire.*posts',
            ],
            'files': []
        },
        'Personal CVs & Contacts': {
            'patterns': [
                r'guillaume.*racine',
                r'ilyas.*bakouch',
            ],
            'files': []
        },
        'Project Documents LMS': {
            'patterns': [
                r'fellow.*project.*lms',
            ],
            'files': []
        },
    }

    # Match files to groups
    matched_ids = set()

    for item in remaining:
        name_lower = item['name'].lower()

        for group_name, group_data in groupings.items():
            for pattern in group_data['patterns']:
                if re.search(pattern, name_lower, re.IGNORECASE):
                    group_data['files'].append(item)
                    matched_ids.add(item['id'])
                    break
            if item['id'] in matched_ids:
                break

    # Files that didn't match any pattern
    unmatched = [item for item in remaining if item['id'] not in matched_ids]

    return groupings, unmatched, folders

def generate_classification(groupings, source_id):
    """Generate classification.json for the groupings."""
    classifications = []

    for group_name, group_data in groupings.items():
        files = group_data['files']
        if len(files) >= 2:  # Only group if 2+ files
            classifications.append({
                'group': group_name,
                'category': '3-Resources',  # Stay in Resources, just organize
                'parent_id': source_id,
                'files': [f['id'] for f in files],
                'file_names': [f['name'] for f in files],
                'reason': f'Grouping {len(files)} related files'
            })

    return {'classifications': classifications}

def main():
    data = load_resources_data()
    groupings, unmatched, folders = analyze_and_group(data)

    print("=" * 60)
    print("GROUPING ANALYSIS FOR 3-RESOURCES")
    print("=" * 60)

    print(f"\nExisting folders (already organized): {len(folders)}")
    for f in folders:
        print(f"  - {f['name']}")

    print("\n" + "-" * 60)
    print("SUGGESTED GROUPINGS:")
    print("-" * 60)

    total_grouped = 0
    for group_name, group_data in groupings.items():
        files = group_data['files']
        if files:
            print(f"\n📁 {group_name} ({len(files)} files)")
            for f in files:
                print(f"   • {f['name']}")
            total_grouped += len(files)

    print("\n" + "-" * 60)
    print(f"UNMATCHED FILES ({len(unmatched)} files - will stay as loose files):")
    print("-" * 60)
    for f in unmatched:
        print(f"   • {f['name']}")

    print("\n" + "=" * 60)
    print("SUMMARY:")
    print(f"  - Files to be grouped: {total_grouped}")
    print(f"  - Files remaining loose: {len(unmatched)}")
    print(f"  - Existing folders: {len(folders)}")
    print("=" * 60)

    # Generate classification
    classification = generate_classification(groupings, data['source_id'])

    with open('resources_grouping.json', 'w') as f:
        json.dump(classification, f, indent=2, ensure_ascii=False)

    print(f"\nClassification saved to: resources_grouping.json")
    print("Review and run: python3 drive_para_organizer.py import resources_grouping.json")

if __name__ == '__main__':
    main()
