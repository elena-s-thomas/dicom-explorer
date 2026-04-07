import pytest
from dicom_parser import DicomTag, ParsedDicom
from conformance import check_conformance, ConformanceSummary


def make_parsed_dicom(
    modality: str = "CT",
    sop_class_uid: str = "1.2.840.10008.5.1.4.1.1.2",
    transfer_syntax_uid: str = "1.2.840.10008.1.2.1",
    extra_keywords: list[str] | None = None,
) -> ParsedDicom:
    required_keywords = [
        "SOPClassUID", "SOPInstanceUID", "PatientName", "PatientID",
        "StudyDate", "StudyInstanceUID", "SeriesInstanceUID", "Modality",
    ]
    all_keywords = required_keywords + (extra_keywords or [])
    tags = [
        DicomTag(keyword=kw, tag_number="(0000,0000)", name=kw, vr="LO", value="TEST")
        for kw in all_keywords
    ]
    return ParsedDicom(
        tags=tags,
        modality=modality,
        sop_class_uid=sop_class_uid,
        transfer_syntax_uid=transfer_syntax_uid,
        total_tags=len(tags),
    )


def test_check_conformance_returns_conformance_summary():
    result = check_conformance(make_parsed_dicom())
    assert isinstance(result, ConformanceSummary)


def test_known_sop_class_uid_returns_name():
    result = check_conformance(make_parsed_dicom(sop_class_uid="1.2.840.10008.5.1.4.1.1.2"))
    assert result.sop_class_name == "CT Image Storage"


def test_unknown_sop_class_uid_returns_uid():
    result = check_conformance(make_parsed_dicom(sop_class_uid="9.9.9.9.9"))
    assert result.sop_class_name == "9.9.9.9.9"


def test_known_transfer_syntax_returns_name():
    result = check_conformance(make_parsed_dicom(transfer_syntax_uid="1.2.840.10008.1.2.1"))
    assert result.transfer_syntax_name == "Explicit VR Little Endian"


def test_unknown_transfer_syntax_returns_uid():
    result = check_conformance(make_parsed_dicom(transfer_syntax_uid="9.9.9.9.9"))
    assert result.transfer_syntax_name == "9.9.9.9.9"


def test_compliant_when_all_required_tags_present():
    result = check_conformance(make_parsed_dicom())
    assert result.is_compliant is True
    assert result.warnings == []


def test_warning_when_required_tag_missing():
    # Remove SOPClassUID from the tags
    parsed = make_parsed_dicom()
    parsed.tags = [t for t in parsed.tags if t.keyword != "SOPClassUID"]
    result = check_conformance(parsed)
    assert result.is_compliant is False
    assert any("SOPClassUID" in w for w in result.warnings)


def test_modality_passed_through():
    result = check_conformance(make_parsed_dicom(modality="MR"))
    assert result.modality == "MR"


def test_total_tags_passed_through():
    parsed = make_parsed_dicom()
    result = check_conformance(parsed)
    assert result.total_tags == parsed.total_tags


def test_warning_when_transfer_syntax_missing():
    parsed = make_parsed_dicom(transfer_syntax_uid="")
    result = check_conformance(parsed)
    assert result.is_compliant is False
    assert any("TransferSyntaxUID" in w for w in result.warnings)
