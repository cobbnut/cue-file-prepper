"""
PySide6 GUI application for CUE file processing.

Provides a drag-and-drop interface for processing CUE files:
1. User drags CUE file onto window
2. App parses file and displays tracks
3. User clicks "Save" to generate Audacity label file
"""

import os
import sys
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox,
    QFrame
)
from PySide6.QtCore import Qt, QMimeData
from PySide6.QtGui import QFont, QColor, QDropEvent, QDragEnterEvent

from cue_parser import CueParser


class DropZone(QFrame):
    """Custom frame that accepts drag-and-drop files."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f5f5f5;
                padding: 20px;
            }
            QFrame:hover {
                border: 2px dashed #0078d4;
                background-color: #e8f4f8;
            }
        """)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        """Handle drop event - override in subclass."""
        pass


class CueProcessorApp(QMainWindow):
    """Main application window for CUE file processing."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("CUE File Prepper")
        self.setGeometry(100, 100, 900, 700)

        # State variables
        self.current_cue_path: Optional[str] = None
        self.current_tracks: list = []

        # Setup UI
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Title
        title = QLabel("CUE File Prepper")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)

        # Drag-drop zone
        self.drop_zone = self._create_drop_zone()
        main_layout.addWidget(self.drop_zone, 1)

        # File info section
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel("Current file:"))
        self.file_label = QLabel("(No file selected)")
        self.file_label.setStyleSheet("color: #666; font-style: italic;")
        info_layout.addWidget(self.file_label)
        info_layout.addStretch()
        main_layout.addLayout(info_layout)

        # Table for tracks
        self.tracks_table = QTableWidget()
        self.tracks_table.setColumnCount(3)
        self.tracks_table.setHorizontalHeaderLabels(["Time", "Track #", "Title"])
        self.tracks_table.setColumnWidth(0, 100)
        self.tracks_table.setColumnWidth(1, 80)
        self.tracks_table.setColumnWidth(2, 600)
        self.tracks_table.setMaximumHeight(350)
        main_layout.addWidget(QLabel("Parsed Tracks:"))
        main_layout.addWidget(self.tracks_table)

        # Button layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.save_button = QPushButton("Save Label File")
        self.save_button.setEnabled(False)
        self.save_button.clicked.connect(self._on_save_clicked)
        self.save_button.setMinimumWidth(150)
        button_layout.addWidget(self.save_button)

        button_layout.addSpacing(10)

        clear_button = QPushButton("Clear")
        clear_button.clicked.connect(self._on_clear_clicked)
        clear_button.setMinimumWidth(100)
        button_layout.addWidget(clear_button)

        main_layout.addLayout(button_layout)

    def _create_drop_zone(self) -> DropZone:
        """Create and setup drop zone widget."""
        drop_zone = DropZone()
        drop_layout = QVBoxLayout()
        drop_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label = QLabel("Drag and drop a .cue file here")
        label_font = QFont()
        label_font.setPointSize(14)
        label.setFont(label_font)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.addWidget(label)

        drop_zone.setLayout(drop_layout)

        # Override dropEvent
        def on_drop(event: QDropEvent) -> None:
            self._on_file_dropped(event)

        drop_zone.dropEvent = on_drop

        return drop_zone

    def _on_file_dropped(self, event: QDropEvent) -> None:
        """Handle file drop event."""
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()

            # Validate it's a CUE file
            if not file_path.lower().endswith(".cue"):
                QMessageBox.warning(self, "Invalid File", "Please drop a .cue file")
                return

            self._process_cue_file(file_path)

    def _process_cue_file(self, file_path: str) -> None:
        """Parse and display CUE file."""
        try:
            # Parse CUE file
            parser = CueParser(file_path)
            tracks = parser.parse()

            # Store for later use
            self.current_cue_path = file_path
            self.current_tracks = tracks

            # Update UI
            self.file_label.setText(file_path)
            self._populate_tracks_table(tracks)
            self.save_button.setEnabled(True)

            # Update drop zone appearance
            self.drop_zone.setStyleSheet("""
                QFrame {
                    border: 2px solid #28a745;
                    border-radius: 8px;
                    background-color: #f0fff4;
                    padding: 20px;
                }
            """)

        except FileNotFoundError as e:
            QMessageBox.critical(self, "File Not Found", str(e))
        except IOError as e:
            QMessageBox.critical(self, "Read Error", f"Failed to read CUE file: {e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unexpected error: {e}")

    def _populate_tracks_table(self, tracks: list) -> None:
        """Populate tracks table with parsed data."""
        self.tracks_table.setRowCount(len(tracks))

        for row, track in enumerate(tracks):
            # Time column (formatted to 3 decimals)
            time_item = QTableWidgetItem(f"{track['time']:.3f}")
            time_item.setFlags(time_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.tracks_table.setItem(row, 0, time_item)

            # Track number column
            number_item = QTableWidgetItem(track['number'])
            number_item.setFlags(number_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.tracks_table.setItem(row, 1, number_item)

            # Title column
            title_item = QTableWidgetItem(track['title'])
            title_item.setFlags(title_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.tracks_table.setItem(row, 2, title_item)

    def _on_save_clicked(self) -> None:
        """Save label file when button clicked."""
        if not self.current_cue_path or not self.current_tracks:
            QMessageBox.warning(self, "No Data", "No CUE file loaded")
            return

        try:
            # Generate output path in same directory as CUE file
            cue_dir = os.path.dirname(self.current_cue_path)
            cue_name = Path(self.current_cue_path).stem
            output_path = os.path.join(cue_dir, f"{cue_name}.txt")

            # Write label file
            parser = CueParser(self.current_cue_path)
            parser.tracks = self.current_tracks
            parser.write_labels(output_path)

            QMessageBox.information(
                self,
                "Success",
                f"Label file saved:\n{output_path}"
            )

        except IOError as e:
            QMessageBox.critical(self, "Write Error", f"Failed to save label file: {e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unexpected error: {e}")

    def _on_clear_clicked(self) -> None:
        """Clear all data and reset UI."""
        self.current_cue_path = None
        self.current_tracks = []
        self.file_label.setText("(No file selected)")
        self.tracks_table.setRowCount(0)
        self.save_button.setEnabled(False)

        # Reset drop zone appearance
        self.drop_zone.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f5f5f5;
                padding: 20px;
            }
            QFrame:hover {
                border: 2px dashed #0078d4;
                background-color: #e8f4f8;
            }
        """)


def main():
    """Run the application."""
    app = QApplication(sys.argv)
    window = CueProcessorApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
