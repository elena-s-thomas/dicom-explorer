"""Locate sample DICOM files from pydicom's bundled test data."""
from __future__ import annotations

from pathlib import Path

import pydicom

# pydicom ships test files inside its package directory
_PYDICOM_DATA_DIR = Path(pydicom.__file__).parent / "data" / "test_files"

# Map display label → filename within pydicom's test_files directory
_SAMPLE_FILENAMES: dict[str, str] = {
    "CT (Small Sample)": "CT_small.dcm",
    "MRI (Small Sample)": "MR_small.dcm",
    "CR / Chest X-Ray": "CR-MONO1-10-chest.dcm",
    "Ultrasound": "US-MONO2-8-8x-execho.dcm",
}


def get_sample_files() -> dict[str, Path]:
    """Return display_label → Path for sample DICOM files that exist on disk."""
    result: dict[str, Path] = {}
    for label, filename in _SAMPLE_FILENAMES.items():
        path = _PYDICOM_DATA_DIR / filename
        if path.exists():
            result[label] = path
    return result
