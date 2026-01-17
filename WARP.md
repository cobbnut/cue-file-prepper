# WARP.md - CUE File Prepper Project Rules

## Code Style

- **Comments**: Richly comment all code for legibility. Update existing comments as necessary.
- **Language**: Python 3.x
- **Format**: Single-file script design (no external dependencies)

## Project Structure

- `cue_parser.py`: Core parser module (reusable class)
- `Prep__CUE_file`: CLI script for batch processing
- `gui.py`: PySide6 GUI application with drag-and-drop
- `README.md`: User documentation
- `DESIGN.md`: Technical design and architecture
- `WARP.md`: This file - project-specific rules

## Dependencies

**GUI Only**:
- PySide6: `pip install PySide6`

**CLI**: No external dependencies (uses stdlib only)

## Configuration

**CLI (Prep__CUE_file)**:
- Uses hardcoded configuration at the top
- `folder`: Path to directory containing CUE file
- `filename`: Base filename without extension
- Users modify these values directly in script

**GUI (gui.py)**:
- Configuration via drag-and-drop interface
- No hardcoded paths needed

## Output

- Generated label files use tab-separated format: `<time>\t<track_number> <track_title>`
- Output files are UTF-8 encoded
- Timestamps are formatted to 3 decimal places
- Saved to same directory as input CUE file

## Architecture

- **Modular design**: Core parsing logic in `CueParser` class
- **Separation of concerns**: Parser, CLI, and GUI are independent
- **Reusability**: Both CLI and GUI use same parser module
- **Backward compatible**: CLI interface maintained for batch workflows

## Future Enhancements

Potential improvements (if needed):
- Command-line arguments for CLI (--folder, --filename)
- Batch processing of multiple CUE files in GUI
- Configuration file support (JSON/YAML)
- Additional validation for malformed CUE files
- Export formats besides Audacity labels
