"""
CUE file parser module.

Parses CUE sheet files and extracts track metadata including:
- Track numbers
- Track titles
- Index timestamps (converted from CD frames to decimal seconds)
"""

import os
import re
from typing import List, Dict


class CueParser:
    """Parser for CUE sheet files."""

    def __init__(self, cue_file_path: str):
        """
        Initialize parser with path to CUE file.

        Args:
            cue_file_path: Absolute path to the .cue file
        """
        self.cue_file_path = cue_file_path
        self.tracks: List[Dict[str, any]] = []

    def parse(self) -> List[Dict[str, any]]:
        """
        Parse the CUE file and extract track information.

        Returns:
            List of track dictionaries with keys: 'time', 'number', 'title'

        Raises:
            FileNotFoundError: If CUE file does not exist
            IOError: If file cannot be read
        """
        if not os.path.exists(self.cue_file_path):
            raise FileNotFoundError(f"CUE file not found: {self.cue_file_path}")

        self.tracks = []
        current_track_number = None
        current_track_title = None

        # Try multiple encodings to handle CUE files from different sources
        encodings = ["utf-8", "utf-8-sig", "windows-1252", "latin-1", "cp1252"]
        file_content = None

        for encoding in encodings:
            try:
                with open(self.cue_file_path, "r", encoding=encoding) as f:
                    file_content = f.read()
                    break  # Successfully read, exit loop
            except (UnicodeDecodeError, LookupError):
                continue  # Try next encoding

        if file_content is None:
            raise IOError(f"Could not decode CUE file with any supported encoding: {self.cue_file_path}")

        # Parse all lines from the file content
        for line in file_content.split("\n"):
            line = line.strip()

            # Extract TRACK number
            # Example: TRACK 02 AUDIO
            if line.startswith("TRACK"):
                parts = line.split()
                current_track_number = parts[1]
                current_track_title = None  # Reset for new track

            # Extract TITLE (only when we have a track number)
            # Example: TITLE "Song Name"
            elif line.startswith("TITLE") and current_track_number is not None:
                match = re.search(r'"(.*)"', line)
                if match:
                    current_track_title = match.group(1)

            # Extract INDEX 01 (track start time)
            # Example: INDEX 01 02:34:50
            elif line.startswith("INDEX 01") and current_track_number is not None:
                match = re.search(r"INDEX 01 (\d+):(\d+):(\d+)", line)
                if match:
                    mm, ss, ff = map(int, match.groups())

                    # Convert CD frames to decimal seconds
                    # CD standard: 75 frames per second
                    t_seconds = mm * 60 + ss + (ff / 75)

                    # Use fallback title if none provided
                    title = current_track_title or f"Track {current_track_number}"

                    # Store track data
                    self.tracks.append({
                        "time": t_seconds,
                        "number": current_track_number,
                        "title": title
                    })

        return self.tracks

    def get_tracks(self) -> List[Dict[str, any]]:
        """
        Get parsed tracks (parse must be called first).

        Returns:
            List of track dictionaries
        """
        return self.tracks

    def write_labels(self, output_path: str) -> None:
        """
        Write parsed tracks to Audacity label file.

        Args:
            output_path: Absolute path where label file should be written
        """
        if not self.tracks:
            raise ValueError("No tracks to write. Call parse() first.")

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                for track in self.tracks:
                    f.write(f"{track['time']:.3f}\t{track['number']} {track['title']}\n")
        except IOError as e:
            raise IOError(f"Error writing label file: {e}")
