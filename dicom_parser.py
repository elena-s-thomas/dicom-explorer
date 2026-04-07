from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Union

import pydicom
from pydicom.dataset import Dataset


@dataclass
class DicomTag:
    keyword: str      # e.g. "PatientName"
    tag_number: str   # "(GGGG,EEEE)" format
    name: str         # human-readable e.g. "Patient's Name"
    vr: str           # value representation e.g. "PN"
    value: str        # stringified value


@dataclass
class ParsedDicom:
    tags: list[DicomTag]
    modality: str
    sop_class_uid: str
    transfer_syntax_uid: str
    total_tags: int


def parse_dicom_file(source: Union[str, Path, Dataset]) -> ParsedDicom:
    """Parse a DICOM file path or in-memory Dataset into a ParsedDicom."""
    if isinstance(source, (str, Path)):
        ds = pydicom.dcmread(str(source))
    else:
        ds = source

    tags: list[DicomTag] = []

    # Include file meta header tags if present
    if hasattr(ds, "file_meta"):
        for elem in ds.file_meta:
            tags.append(_elem_to_tag(elem))

    for elem in ds:
        if elem.tag.group == 0x7FE0:  # Skip pixel data (can be many MB)
            continue
        if elem.VR == "SQ":           # Skip sequences (nested datasets)
            continue
        tags.append(_elem_to_tag(elem))

    modality = str(getattr(ds, "Modality", ""))
    sop_class_uid = str(getattr(ds, "SOPClassUID", ""))

    transfer_syntax_uid = ""
    if hasattr(ds, "file_meta") and hasattr(ds.file_meta, "TransferSyntaxUID"):
        transfer_syntax_uid = str(ds.file_meta.TransferSyntaxUID)

    return ParsedDicom(
        tags=tags,
        modality=modality,
        sop_class_uid=sop_class_uid,
        transfer_syntax_uid=transfer_syntax_uid,
        total_tags=len(tags),
    )


def _elem_to_tag(elem: pydicom.DataElement) -> DicomTag:
    tag_number = f"({elem.tag.group:04X},{elem.tag.element:04X})"
    keyword = elem.keyword if elem.keyword else f"Private_{elem.tag.group:04X}_{elem.tag.element:04X}"
    name = elem.name if elem.name else keyword
    vr = elem.VR if elem.VR else ""
    try:
        value = str(elem.value)
    except Exception:
        value = "<unable to decode>"
    return DicomTag(keyword=keyword, tag_number=tag_number, name=name, vr=vr, value=value)
