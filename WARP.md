# WARP.md - CUE File Prepper Project Rules

## Code Style

- **Comments**: Richly comment all code for legibility. Update existing comments as necessary.
- **Language**: Python 3.x
- **Format**: Single-file script design (no external dependencies)

## Project Structure

- `Prep__CUE_file`: Main script (Python)
- `README.md`: User documentation
- `DESIGN.md`: Technical design and architecture
- `WARP.md`: This file - project-specific rules

## Configuration

The script uses hardcoded configuration at the top for simplicity:
- `folder`: Path to directory containing CUE file
- `filename`: Base filename without extension

Users modify these values directly in the script before running.

## Output

- Generated label files use tab-separated format: `<time>\t<track_number> <track_title>`
- Output files are UTF-8 encoded
- Timestamps are formatted to 3 decimal places

## Future Enhancements

Potential improvements (if needed):
- Command-line arguments for folder and filename
- Error handling for malformed CUE files
- Batch processing of multiple CUE files
- Configuration file support (JSON/YAML)
