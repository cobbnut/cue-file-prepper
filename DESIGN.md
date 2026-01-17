# CUE File Prepper - Technical Design

## Overview

The CUE File Prepper provides both CLI and GUI interfaces for converting CUE sheet metadata into audio label files. The architecture separates parsing logic from user interfaces for maintainability and reusability.

## Architecture

### Modular Design

The project is organized into three main components:

1. **cue_parser.py**: Core parsing module
   - `CueParser` class encapsulates all CUE file processing logic
   - Reusable across CLI and GUI interfaces
   - Provides `parse()` and `write_labels()` methods

2. **Prep__CUE_file**: CLI interface
   - Command-line tool for batch processing
   - Uses CueParser module
   - Configured via hardcoded variables at top of file

3. **gui.py**: PySide6 GUI interface
   - User-friendly drag-and-drop application
   - Real-time file processing and display
   - Displays parsed tracks in table format

### CueParser: Single-Pass State Machine

The parser uses a line-by-line state machine approach:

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

### CueParser Class (cue_parser.py)

**Public Methods**:
- `parse()`: Parse CUE file and return list of track dictionaries
- `write_labels(output_path)`: Write tracks to label file
- `get_tracks()`: Get parsed tracks without re-parsing

**Parsing Patterns**:

**TRACK pattern**:
- Detects: `TRACK <number> AUDIO`
- Extracts track number from second element

**TITLE pattern**:
- Detects: `TITLE "<text>"`
- Uses regex to extract quoted string content
- Only processed when `current_track_number` is set

**INDEX pattern**:
- Detects: `INDEX 01 mm:ss:ff`
- Extracts milliseconds, seconds, and frames
- Converts to decimal seconds: `mm * 60 + ss + (ff / 75)`
- Creates track dictionary with time, number, and title

### GUI Application (gui.py)

**Key Classes**:
- `DropZone`: Custom QFrame that accepts drag-and-drop files
- `CueProcessorApp`: Main application window

**Features**:
- Drag-and-drop CUE file onto window
- Validates file extension (.cue)
- Displays parsed tracks in QTableWidget
- Shows current file path
- Save button writes label file to same directory as CUE file
- Visual feedback (green border when file loaded)
- Clear button to reset UI

### CLI Interface (Prep__CUE_file)

- Hardcoded configuration for batch processing
- Uses CueParser class
- Error handling with try/except blocks

## CD Frame Conversion

CD audio uses 75 frames per second, so the conversion formula:
```
seconds = minutes * 60 + seconds + (frames / 75)
```

Example: `02:34:50` → `2 * 60 + 34 + 50/75` → `154.667 seconds`

## Error Handling

**CueParser Module**:
- FileNotFoundError: Raised if CUE file doesn't exist
- IOError: Raised for file read/write failures
- ValueError: Raised if write_labels() called before parse()

**GUI Application**:
- File extension validation (only .cue files)
- Try/except blocks for parsing and writing operations
- User-friendly error dialogs
- Graceful fallback for missing track titles

## Design Rationale

- **Modular architecture**: Separates concerns, enables reuse
- **Class-based parser**: Clear API and error handling
- **Regex-based parsing**: Flexible and simple for CUE format
- **State machine**: Efficient single-pass processing
- **Direct file I/O**: Minimal memory footprint for large files
- **PySide6 GUI**: Cross-platform, professional appearance
- **Drag-and-drop**: Intuitive UX for file processing
- **Backward compatible**: CLI still available for batch workflows
