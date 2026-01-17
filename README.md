# CUE File Prepper

A utility for converting CUE sheet metadata into audio label files for use with audio editing software. Provides both GUI and CLI interfaces.

## Purpose

This tool automates the conversion of CUE files (CD cue sheets) into label files compatible with audio editors like Audacity. It's particularly useful when working with lossless audio rips that include CUE sheet metadata.

## How It Works

1. **Reads** a CUE file containing track metadata and timing information
2. **Parses** the CUE file to extract:
   - Track numbers
   - Track titles
   - Timestamp indices (CD frame format: MM:SS:FF)
3. **Converts** CD frame timestamps to decimal seconds
4. **Writes** output as a tab-separated label file

## Output Format

The generated `.txt` label file uses this format:
```
<time_in_seconds><tab><track_number> <track_title>
```

Example:
```
0.000	01 Opening Track
123.456	02 Second Track
245.789	03 Final Track
```

## Usage

### GUI (Recommended)

**Requirements**: PySide6

```bash
pip install PySide6
python gui.py
```

**Workflow**:
1. Drag and drop a `.cue` file onto the application window
2. The app parses the file and displays all tracks in a table
3. Click "Save Label File" to generate the label file in the same directory
4. Success dialog shows the output path
5. Click "Clear" to process another file

### CLI (Batch Processing)

1. Edit `Prep__CUE_file` to configure:
   - `folder`: Path to the directory containing your CUE file
   - `filename`: Base filename without extension
2. Run: `python Prep__CUE_file`
3. The label file will be generated in the same directory as the CUE file

## Requirements

- Python 3.x
- Access to CUE and source audio files

## Typical Workflow

Used when preparing EAC-FLAC audio rips for re-encoding or processing:
- Extract CUE sheet from audio rip
- Run this tool to generate label markers
- Import labels into audio editing software for precise track boundary marking
