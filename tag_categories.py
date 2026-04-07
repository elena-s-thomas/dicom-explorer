from __future__ import annotations

import re
from dicom_parser import DicomTag

UNCATEGORIZED_LABEL = "All Other Tags"

# Maps display category name → list of DICOM keywords belonging to that category
CATEGORY_TAGS: dict[str, list[str]] = {
    "Patient Information": [
        "PatientName", "PatientID", "PatientBirthDate", "PatientSex",
        "PatientAge", "PatientSize", "PatientWeight", "PatientComments",
    ],
    "Study Information": [
        "StudyDate", "StudyTime", "StudyDescription", "AccessionNumber",
        "ReferringPhysicianName", "StudyInstanceUID", "StudyID",
        "ModalitiesInStudy", "RequestedProcedureDescription",
    ],
    "Series Information": [
        "SeriesDescription", "Modality", "BodyPartExamined", "ProtocolName",
        "SeriesInstanceUID", "SeriesNumber", "SeriesDate", "SeriesTime",
        "PerformingPhysicianName",
    ],
    "Equipment": [
        "Manufacturer", "ManufacturerModelName", "StationName",
        "DeviceSerialNumber", "SoftwareVersions", "InstitutionName",
        "InstitutionalDepartmentName",
    ],
    "Image Parameters": [
        "Rows", "Columns", "PixelSpacing", "SliceThickness",
        "WindowCenter", "WindowWidth", "BitsAllocated", "BitsStored",
        "PhotometricInterpretation", "SamplesPerPixel",
        "RepetitionTime", "EchoTime", "MagneticFieldStrength",
        "KVP", "ExposureTime", "XRayTubeCurrent", "ImagePositionPatient",
        "ImageOrientationPatient", "SliceLocation",
    ],
    "DICOM Encoding": [
        "TransferSyntaxUID", "SOPClassUID", "SOPInstanceUID",
        "SpecificCharacterSet", "MediaStorageSOPClassUID",
        "MediaStorageSOPInstanceUID", "FileMetaInformationVersion",
        "ImplementationClassUID", "ImplementationVersionName",
    ],
}

# Build reverse lookup: keyword → category name
_KEYWORD_TO_CATEGORY: dict[str, str] = {
    keyword: category
    for category, keywords in CATEGORY_TAGS.items()
    for keyword in keywords
}


def categorize_tags(tags: list[DicomTag]) -> dict[str, list[DicomTag]]:
    """Group tags into clinical categories. Unknown tags go to UNCATEGORIZED_LABEL."""
    result: dict[str, list[DicomTag]] = {cat: [] for cat in CATEGORY_TAGS}
    result[UNCATEGORIZED_LABEL] = []
    for tag in tags:
        category = _KEYWORD_TO_CATEGORY.get(tag.keyword, UNCATEGORIZED_LABEL)
        result[category].append(tag)
    return result


def filter_tags(tags: list[DicomTag], query: str) -> list[DicomTag]:
    """Return tags matching query against keyword, tag number, or value (case-insensitive)."""
    if not query:
        return tags
    q = query.lower()
    return [
        t for t in tags
        if q in t.keyword.lower()
        or q in t.tag_number.lower()
        or q in t.value.lower()
        or q in t.name.lower()
    ]


def highlight_text(text: str, query: str) -> str:
    """Wrap occurrences of query in <mark> tags for HTML rendering."""
    if not query:
        return text
    return re.sub(
        f"({re.escape(query)})",
        r"<mark>\1</mark>",
        text,
        flags=re.IGNORECASE,
    )
