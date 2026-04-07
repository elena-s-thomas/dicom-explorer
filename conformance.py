from __future__ import annotations

from dataclasses import dataclass, field

from dicom_parser import ParsedDicom

# UID → human-readable transfer syntax name
TRANSFER_SYNTAX_NAMES: dict[str, str] = {
    "1.2.840.10008.1.2":       "Implicit VR Little Endian",
    "1.2.840.10008.1.2.1":     "Explicit VR Little Endian",
    "1.2.840.10008.1.2.2":     "Explicit VR Big Endian (Retired)",
    "1.2.840.10008.1.2.4.50":  "JPEG Baseline (Lossy)",
    "1.2.840.10008.1.2.4.51":  "JPEG Extended (Lossy)",
    "1.2.840.10008.1.2.4.70":  "JPEG Lossless",
    "1.2.840.10008.1.2.4.90":  "JPEG 2000 Lossless",
    "1.2.840.10008.1.2.4.91":  "JPEG 2000 (Lossy)",
    "1.2.840.10008.1.2.5":     "RLE Lossless",
}

# UID → human-readable SOP class name
SOP_CLASS_NAMES: dict[str, str] = {
    "1.2.840.10008.5.1.4.1.1.1":     "Computed Radiography Image Storage",
    "1.2.840.10008.5.1.4.1.1.1.1":   "Digital X-Ray Image Storage (Presentation)",
    "1.2.840.10008.5.1.4.1.1.2":     "CT Image Storage",
    "1.2.840.10008.5.1.4.1.1.4":     "MR Image Storage",
    "1.2.840.10008.5.1.4.1.1.6.1":   "Ultrasound Image Storage",
    "1.2.840.10008.5.1.4.1.1.12.1":  "X-Ray Angiographic Image Storage",
    "1.2.840.10008.5.1.4.1.1.20":    "Nuclear Medicine Image Storage",
    "1.2.840.10008.5.1.4.1.1.128":   "Positron Emission Tomography Image Storage",
    "1.2.840.10008.5.1.4.1.1.481.2": "RT Dose Storage",
    "1.2.840.10008.5.1.4.1.1.481.3": "RT Structure Set Storage",
    "1.2.840.10008.5.1.4.1.1.481.5": "RT Plan Storage",
    "1.2.840.10008.5.1.4.1.1.66":    "Raw Data Storage",
    "1.2.840.10008.5.1.4.1.1.7":     "Secondary Capture Image Storage",
}

# Tags that must be present for the file to be considered compliant
REQUIRED_TAGS = [
    "SOPClassUID",
    "SOPInstanceUID",
    "PatientName",
    "PatientID",
    "StudyDate",
    "StudyInstanceUID",
    "SeriesInstanceUID",
    "Modality",
]


@dataclass
class ConformanceSummary:
    modality: str
    sop_class_uid: str
    sop_class_name: str
    transfer_syntax_uid: str
    transfer_syntax_name: str
    is_compliant: bool
    warnings: list[str] = field(default_factory=list)
    total_tags: int = 0


def check_conformance(parsed: ParsedDicom) -> ConformanceSummary:
    """Check a ParsedDicom for presence of required tags and return a ConformanceSummary."""
    present_keywords = {t.keyword for t in parsed.tags}
    warnings: list[str] = []

    for required in REQUIRED_TAGS:
        if required not in present_keywords:
            warnings.append(f"Missing required tag: {required}")

    # TransferSyntaxUID is in file_meta, not the main dataset tags
    if not parsed.transfer_syntax_uid:
        warnings.append("Missing required tag: TransferSyntaxUID")

    sop_class_name = SOP_CLASS_NAMES.get(parsed.sop_class_uid, parsed.sop_class_uid)
    transfer_syntax_name = TRANSFER_SYNTAX_NAMES.get(
        parsed.transfer_syntax_uid, parsed.transfer_syntax_uid
    )

    return ConformanceSummary(
        modality=parsed.modality,
        sop_class_uid=parsed.sop_class_uid,
        sop_class_name=sop_class_name,
        transfer_syntax_uid=parsed.transfer_syntax_uid,
        transfer_syntax_name=transfer_syntax_name,
        is_compliant=len(warnings) == 0,
        warnings=warnings,
        total_tags=parsed.total_tags,
    )
