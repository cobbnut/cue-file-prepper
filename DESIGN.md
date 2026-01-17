# CUE File Prepper - Technical Design

## Overview

The CUE File Prepper is a single-file Python script that parses CUE sheet metadata and converts it into audio label files. The design prioritizes simplicity and reliability for batch processing audio metadata.

## Architecture

### Single-Pass Parser

The script uses a line-by-line state machine approach:

1. **State Variables**:
   - `current_track_number`: Tracks the TRACK number being parsed
   - `current_track_title`: Stores the TITLE for the current track
   - `tracks`: Array accumulating parsed track data

2. **Parsing Strategy**:
   - Iterate through CUE file line by line
   - Match patterns for TRACK, TITLE, and INDEX 01 entries
   - Use regex to extract quoted strings (titles) and numeric data (timestamps)
   - Build track objects incrementally as data is encountered

### Data Flow

```
CUE File
   ↓
Parse Lines (regex pattern matching)
   ├─ TRACK line → set current_track_number
   ├─ TITLE line → set current_track_title
   └─ INDEX 01 line → create track object, append to tracks array
   ↓
Convert Timestamps (CD frames to seconds)
   └─ mm * 60 + ss + (ff / 75)
   ↓
Output Label File (tab-separated format)
```

## Key Components

### Configuration Section (Lines 4-10)

User-configurable parameters:
- `folder`: Directory path containing CUE file
- `filename`: Base filename (extension added automatically)

### Parsing Logic (Lines 19-51)

**TRACK pattern** (Line 24-27):
- Detects: `TRACK <number> AUDIO`
- Extracts track number from second element

**TITLE pattern** (Line 30-34):
- Detects: `TITLE "<text>"`
- Uses regex to extract quoted string content
- Only processed when `current_track_number` is set

**INDEX pattern** (Line 37-51):
- Detects: `INDEX 01 mm:ss:ff`
- Extracts milliseconds, seconds, and frames
- Converts to decimal seconds: `mm * 60 + ss + (ff / 75)`
- Creates track dictionary with time, number, and title

### Output Generation (Lines 53-55)

- Iterates through parsed tracks
- Formats as tab-separated: `{time:.3f}\t{number} {title}`
- Writes to label file with UTF-8 encoding

## CD Frame Conversion

CD audio uses 75 frames per second, so the conversion formula:
```
seconds = minutes * 60 + seconds + (frames / 75)
```

Example: `02:34:50` → `2 * 60 + 34 + 50/75` → `154.667 seconds`

## Error Handling

Current implementation assumes:
- Well-formed CUE file with valid syntax
- Files exist and are readable/writable
- All regex patterns match expected CUE format

Potential improvements for robustness:
- Try/except for file operations
- Fallback handling for missing TITLE entries (currently implemented at line 44)
- Validation of track number sequencing

## Design Rationale

- **Single file**: No external dependencies, easy to distribute
- **Regex-based parsing**: Flexible and simple for CUE format
- **State machine**: Efficient single-pass processing
- **Direct file I/O**: Minimal memory footprint for large files
- **Hardcoded config**: Simplicity for one-off audio prep tasks
