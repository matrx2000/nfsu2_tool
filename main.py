"""
NFSU2 Tool

Edits the game credits value stored in a Need For Speed: Underground 2 save file.
Game credits are a signed 32-bit little-endian integer at offset 0xA16A.
A timestamped backup of the original save is created before any write.
"""

from __future__ import annotations

import os
import shutil
import struct
import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

NFSU2_CREDITS_FILE_OFFSET = 0xA16A
CREDITS_MIN = 0
CREDITS_MAX = 2_147_483_647
VERSION = "2.0-py"


def default_save_dir() -> Path | None:
    local = os.environ.get("LOCALAPPDATA")
    if not local:
        return None
    candidate = Path(local) / "NFS Underground 2"
    return candidate if candidate.is_dir() else None


def read_credits(save_file: Path) -> int:
    with save_file.open("rb") as f:
        f.seek(NFSU2_CREDITS_FILE_OFFSET)
        data = f.read(4)
    if len(data) != 4:
        raise IOError(
            f"Save file is too small to contain game credits at offset 0x{NFSU2_CREDITS_FILE_OFFSET:X}"
        )
    return struct.unpack("<i", data)[0]


def backup_save_file(save_file: Path) -> Path:
    if not save_file.is_file():
        raise IOError(f"Not a regular file: {save_file}")
    timestamp = datetime.now().isoformat(timespec="seconds").replace(":", ".")
    backup_path = save_file.with_name(f"{save_file.name}.{timestamp}.backup")
    shutil.copy2(save_file, backup_path)
    return backup_path


def write_credits(save_file: Path, credits: int) -> None:
    if not (CREDITS_MIN <= credits <= CREDITS_MAX):
        raise ValueError(
            f"Game credits must be between {CREDITS_MIN} and {CREDITS_MAX}, got {credits}"
        )
    data = struct.pack("<i", credits)
    with save_file.open("r+b") as f:
        f.seek(NFSU2_CREDITS_FILE_OFFSET)
        f.write(data)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"NFSU2 Tool  v{VERSION}")
        self.setMinimumWidth(560)

        self._save_path: Path | None = None

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        header = QLabel(
            "<b>Need For Speed: Underground 2 — Game Credits Editor</b><br>"
            "<span style='color:#a33'>You are modifying your save files at your own risk.</span>"
        )
        header.setTextFormat(Qt.RichText)
        root.addWidget(header)

        file_row = QHBoxLayout()
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Path to NFSU2 save file...")
        self.path_edit.editingFinished.connect(self._on_path_changed)
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._on_browse)
        file_row.addWidget(QLabel("Save file:"))
        file_row.addWidget(self.path_edit, 1)
        file_row.addWidget(browse_btn)
        root.addLayout(file_row)

        current_row = QHBoxLayout()
        current_row.addWidget(QLabel("Current game credits:"))
        self.current_credits_label = QLabel("—")
        self.current_credits_label.setStyleSheet("font-weight: bold;")
        current_row.addWidget(self.current_credits_label)
        current_row.addStretch(1)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self._refresh_current_credits)
        current_row.addWidget(refresh_btn)
        root.addLayout(current_row)

        new_row = QHBoxLayout()
        new_row.addWidget(QLabel("New game credits:"))
        self.credits_edit = QLineEdit()
        self.credits_edit.setValidator(QIntValidator(CREDITS_MIN, CREDITS_MAX, self))
        self.credits_edit.setPlaceholderText(f"0 – {CREDITS_MAX:,}")
        new_row.addWidget(self.credits_edit, 1)
        root.addLayout(new_row)

        action_row = QHBoxLayout()
        action_row.addStretch(1)
        self.save_btn = QPushButton("Backup && Save")
        self.save_btn.setEnabled(False)
        self.save_btn.clicked.connect(self._on_save)
        action_row.addWidget(self.save_btn)
        root.addLayout(action_row)

        self.setStatusBar(QStatusBar())

        default = default_save_dir()
        if default is not None:
            self._status(f"Default save folder: {default}")

    def _status(self, msg: str) -> None:
        self.statusBar().showMessage(msg, 8000)

    def _on_browse(self) -> None:
        start_dir = ""
        if self._save_path and self._save_path.parent.is_dir():
            start_dir = str(self._save_path.parent)
        else:
            default = default_save_dir()
            if default is not None:
                start_dir = str(default)
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select NFSU2 save file",
            start_dir,
            "All files (*.*);;All files (*)",
        )
        if path:
            self.path_edit.setText(path)
            self._on_path_changed()

    def _on_path_changed(self) -> None:
        text = self.path_edit.text().strip()
        if not text:
            self._save_path = None
            self.current_credits_label.setText("—")
            self.save_btn.setEnabled(False)
            return
        self._save_path = Path(text)
        self._refresh_current_credits()

    def _refresh_current_credits(self) -> None:
        if self._save_path is None:
            return
        if not self._save_path.is_file():
            self.current_credits_label.setText("—")
            self.save_btn.setEnabled(False)
            self._status(f"File not found: {self._save_path}")
            return
        try:
            credits = read_credits(self._save_path)
        except (OSError, IOError) as e:
            self.current_credits_label.setText("—")
            self.save_btn.setEnabled(False)
            QMessageBox.critical(self, "Read error", str(e))
            return
        self.current_credits_label.setText(f"{credits:,}")
        self.save_btn.setEnabled(True)
        if not self.credits_edit.text():
            self.credits_edit.setText(str(credits))

    def _on_save(self) -> None:
        if self._save_path is None or not self._save_path.is_file():
            QMessageBox.warning(self, "No save file", "Select a valid save file first.")
            return
        text = self.credits_edit.text().strip()
        if not text:
            QMessageBox.warning(self, "No value", "Enter a game credits amount first.")
            return
        try:
            credits = int(text)
        except ValueError:
            QMessageBox.warning(self, "Invalid value", "Game credits must be a whole number.")
            return
        if not (CREDITS_MIN <= credits <= CREDITS_MAX):
            QMessageBox.warning(
                self,
                "Out of range",
                f"Game credits must be between {CREDITS_MIN} and {CREDITS_MAX:,}.",
            )
            return

        confirm = QMessageBox.question(
            self,
            "Confirm",
            f"Set game credits to {credits:,} in:\n{self._save_path}\n\n"
            "A timestamped backup of the original file will be created first.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes,
        )
        if confirm != QMessageBox.Yes:
            return

        try:
            backup_path = backup_save_file(self._save_path)
        except OSError as e:
            QMessageBox.critical(self, "Backup failed", str(e))
            return

        try:
            write_credits(self._save_path, credits)
        except (OSError, ValueError) as e:
            QMessageBox.critical(
                self,
                "Write failed",
                f"{e}\n\nYour original file is preserved at:\n{backup_path}",
            )
            return

        self._refresh_current_credits()
        QMessageBox.information(
            self,
            "Done",
            f"Game credits set to {credits:,}.\n\nBackup saved at:\n{backup_path}",
        )


def main() -> int:
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
