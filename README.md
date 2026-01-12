# Google Drive PARA Organizer

Automatically organize your Google Drive using the **PARA methodology** (Projects, Areas, Resources, Archives) with AI-powered classification via Claude.

## Table of Contents

- [Overview](#overview)
- [PARA Methodology](#para-methodology)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Google Cloud Setup](#google-cloud-setup)
- [Usage](#usage)
  - [Export Mode](#export-mode)
  - [Import Mode](#import-mode)
  - [Analyze Mode](#analyze-mode)
  - [Migrate Mode](#migrate-mode)
- [Classification Format](#classification-format)
- [Supported File Types](#supported-file-types)
- [Move History & Restore](#move-history--restore)
- [Configuration](#configuration)
- [Workflow Example](#workflow-example)

---

## Overview

This script helps you organize your Google Drive root folder by:

1. **Exporting** all items at the root with enriched metadata and content previews
2. **Classifying** items into PARA categories (manually or with Claude AI)
3. **Importing** the classification to move/organize files automatically
4. **Tracking** all moves for potential restoration

## PARA Methodology

PARA is a organizational system created by Tiago Forte:

| Folder | Description | Examples |
|--------|-------------|----------|
| **1-Projects** | Active work with clear deadlines/goals | Q3 Analysis, Website Redesign, Tax Filing 2025 |
| **2-Areas** | Ongoing responsibilities (no deadline) | Finance, Health, Career, Admin |
| **3-Resources** | Reference materials, learning content | Books, Tutorials, Templates, Documentation |
| **4-Archives** | Inactive or completed items | Old projects, Outdated docs, Completed work |

## Features

- **Rich metadata extraction**: creation date, last viewed date, starred status, description
- **Content preview extraction**:
  - Google Docs/Sheets/Slides (via API export)
  - PDF files (via PyPDF2)
  - Text files (.md, .txt, .json, .csv, .xml, .html, .yml)
- **Folder analysis**: analyzes folder contents to classify the entire folder
- **Smart grouping**: can group related loose files into new subfolders
- **Move history**: tracks all moves for potential restoration
- **Non-destructive testing**: supports shortcuts for testing before actual moves

## Prerequisites

- Python 3.8+
- Google Cloud Platform account
- Google Drive API enabled
- OAuth 2.0 credentials

## Installation

1. **Clone or download** this folder

2. **Create a virtual environment**:
   ```bash
   cd "PARA + Drive organisation"
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)

2. Create a new project or select an existing one

3. Enable the **Google Drive API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Drive API"
   - Click "Enable"

4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Select "Desktop application"
   - Download the JSON file
   - Rename it to `credentials.json` and place it in this folder

5. Configure OAuth consent screen:
   - Go to "OAuth consent screen"
   - Add your email as a test user (if in testing mode)

## Usage

### Export Mode

Generates a JSON file with all items at the root of your Drive, including metadata and content previews.

```bash
python3 drive_para_organizer.py export
```

**Output**: `files_to_classify.json`

This file contains:
- Item metadata (name, dates, starred status, etc.)
- Content previews (first 500 characters)
- Folder contents summary
- Classification hints (age, activity signals)

### Import Mode

Reads a classification file and executes the moves.

```bash
python3 drive_para_organizer.py import
# or specify a custom file:
python3 drive_para_organizer.py import my_classification.json
```

**Input**: `classification.json` (see [Classification Format](#classification-format))

**Output**: Files/folders moved to PARA categories + `move_history.json`

### Analyze Mode

Shows what's at the root of your Drive without making changes.

```bash
python3 drive_para_organizer.py analyze
# or just:
python3 drive_para_organizer.py
```

### Migrate Mode

Uses built-in keyword-based rules to classify and move files (no AI needed).

```bash
python3 drive_para_organizer.py migrate
```

**Warning**: This uses simple keyword matching and may not be as accurate as AI classification.

## Classification Format

The `classification.json` file should follow this structure:

```json
{
  "classifications": [
    {
      "id": "google-drive-file-id",
      "name": "My Folder",
      "type": "folder",
      "category": "1-Projects",
      "reason": "Active project with recent activity"
    },
    {
      "id": "another-file-id",
      "name": "Invoice.pdf",
      "type": "file",
      "category": "2-Areas",
      "reason": "Financial document - ongoing responsibility"
    },
    {
      "group": "Q3 2025 Analysis",
      "category": "1-Projects",
      "files": ["file-id-1", "file-id-2", "file-id-3"],
      "reason": "Related earnings reports - grouped together"
    }
  ]
}
```

### Classification Types

| Type | Description | Required Fields |
|------|-------------|-----------------|
| **Folder** | Move entire folder | `id`, `name`, `type: "folder"`, `category` |
| **File** | Move single file | `id`, `name`, `type: "file"`, `category` |
| **Group** | Create new folder and move files into it | `group` (folder name), `category`, `files` (array of IDs) |

### Categories

- `1-Projects` - Active projects with deadlines
- `2-Areas` - Ongoing responsibilities
- `3-Resources` - Reference materials
- `4-Archives` - Inactive/completed items

## Supported File Types

### Content Extraction

| File Type | Method | Notes |
|-----------|--------|-------|
| Google Docs | API Export | Converted to plain text |
| Google Sheets | API Export | Converted to CSV |
| Google Slides | API Export | Converted to plain text |
| PDF | PyPDF2 | First pages until 500 chars |
| .md, .txt | Download | First 500 characters |
| .json, .csv | Download | First 500 characters |
| .xml, .html | Download | First 500 characters |
| .yml, .yaml | Download | First 500 characters |

### Metadata Always Available

For all file types:
- Name, ID, MIME type
- Created time, Modified time, Viewed time
- Starred status
- Description (if set)
- File size, extension
- Web view link

## Move History & Restore

Every move is logged in `move_history.json`:

```json
{
  "timestamp": "2026-01-12T18:02:17.692103+00:00",
  "actions": [
    {
      "action": "move",
      "id": "file-or-folder-id",
      "name": "Quarterly result",
      "from": "root",
      "to": "1-Projects",
      "to_id": "target-folder-id",
      "previous_parents": "original-parent-id"
    }
  ]
}
```

This allows you to restore files to their original location if needed.

## Configuration

### Excluded Folders

Edit `EXCLUDED_FOLDER_IDS` in `drive_para_organizer.py` to exclude specific folders:

```python
EXCLUDED_FOLDER_IDS = ['folder-id-to-exclude']
```

### Text File Extensions

Edit `TEXT_FILE_EXTENSIONS` to add more text file types:

```python
TEXT_FILE_EXTENSIONS = ['md', 'txt', 'json', 'csv', 'xml', 'html', 'yml', 'yaml']
```

## Workflow Example

### With Claude AI (Recommended)

1. **Export** your Drive contents:
   ```bash
   source venv/bin/activate
   python3 drive_para_organizer.py export
   ```

2. **Share** `files_to_classify.json` with Claude and ask it to classify

3. **Save** Claude's response as `classification.json`

4. **Import** to execute the moves:
   ```bash
   python3 drive_para_organizer.py import
   ```

5. **Check** `move_history.json` for the move log

### Testing with Shortcuts

Before committing to moves, you can test with shortcuts:

```python
# In Python, create a shortcut instead of moving:
shortcut_metadata = {
    'name': 'Folder Name',
    'mimeType': 'application/vnd.google-apps.shortcut',
    'shortcutDetails': {'targetId': 'original-folder-id'},
    'parents': ['target-para-folder-id']
}
service.files().create(body=shortcut_metadata).execute()
```

---

## Files in This Project

| File | Description |
|------|-------------|
| `drive_para_organizer.py` | Main script |
| `requirements.txt` | Python dependencies |
| `credentials.json` | Google OAuth credentials (you provide) |
| `token.json` | OAuth token (auto-generated on first run) |
| `files_to_classify.json` | Export output (generated) |
| `classification.json` | Classification input (you create or AI generates) |
| `move_history.json` | Move log (generated) |

---

## Troubleshooting

### Token Expired

If you get a token expired error, delete `token.json` and run again:

```bash
rm token.json
python3 drive_para_organizer.py export
```

This will open a browser for re-authentication.

### Rate Limiting

The script includes small delays to avoid Google API rate limits. If you hit limits, wait a few minutes and try again.

### PDF Not Readable

Some PDFs (especially scanned documents) may not have extractable text. The script will show "(PDF non lisible)" for these.

---

## License

MIT License - Feel free to modify and use as needed.

## Credits

- PARA methodology by [Tiago Forte](https://fortelabs.com/)
- Built to work with [Claude AI](https://claude.ai/) for intelligent classification
