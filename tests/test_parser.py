import pytest
from pydicom.dataset import Dataset
from dicom_parser import DicomTag, ParsedDicom, parse_dicom_file


def make_minimal_dataset() -> Dataset:
    """Create a minimal in-memory DICOM dataset for testing."""
    ds = Dataset()
    ds.file_meta = Dataset()
    ds.file_meta.TransferSyntaxUID = "1.2.840.10008.1.2.1"
    ds.file_meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.2"
    ds.file_meta.MediaStorageSOPInstanceUID = "1.2.3.4.5.6"
    ds.PatientName = "SMITH^JOHN"
    ds.PatientID = "MRN001"
    ds.StudyDate = "20240315"
    ds.Modality = "CT"
    ds.SOPClassUID = "1.2.840.10008.5.1.4.1.1.2"
    ds.SOPInstanceUID = "1.2.3.4.5.6"
    ds.Rows = 512
    ds.Columns = 512
    return ds


def test_parse_returns_parsed_dicom():
    result = parse_dicom_file(make_minimal_dataset())
    assert isinstance(result, ParsedDicom)


def test_parse_returns_tags():
    result = parse_dicom_file(make_minimal_dataset())
    assert len(result.tags) > 0
    assert all(isinstance(t, DicomTag) for t in result.tags)


def test_parse_tag_number_format():
    result = parse_dicom_file(make_minimal_dataset())
    patient_name_tag = next(t for t in result.tags if t.keyword == "PatientName")
    assert patient_name_tag.tag_number == "(0010,0010)"


def test_parse_tag_value():
    result = parse_dicom_file(make_minimal_dataset())
    patient_name_tag = next(t for t in result.tags if t.keyword == "PatientName")
    assert "SMITH" in patient_name_tag.value


def test_parse_modality():
    result = parse_dicom_file(make_minimal_dataset())
    assert result.modality == "CT"


def test_parse_sop_class_uid():
    result = parse_dicom_file(make_minimal_dataset())
    assert result.sop_class_uid == "1.2.840.10008.5.1.4.1.1.2"


def test_parse_transfer_syntax_uid():
    result = parse_dicom_file(make_minimal_dataset())
    assert result.transfer_syntax_uid == "1.2.840.10008.1.2.1"


def test_parse_total_tags_matches_list():
    result = parse_dicom_file(make_minimal_dataset())
    assert result.total_tags == len(result.tags)


def test_parse_skips_pixel_data():
    ds = make_minimal_dataset()
    ds.PixelData = b"\x00" * 512  # fake pixel data at tag (7FE0,0010)
    result = parse_dicom_file(ds)
    keywords = [t.keyword for t in result.tags]
    assert "PixelData" not in keywords


def test_parse_skips_sequences():
    ds = make_minimal_dataset()
    from pydicom.sequence import Sequence
    inner = Dataset()
    inner.ReferencedSOPClassUID = "1.2.3"
    ds.ReferencedStudySequence = Sequence([inner])
    result = parse_dicom_file(ds)
    keywords = [t.keyword for t in result.tags]
    assert "ReferencedStudySequence" not in keywords


def test_parse_without_file_meta():
    """Dataset without file_meta should not raise and should have empty transfer_syntax_uid."""
    ds = Dataset()
    ds.PatientName = "TEST^PATIENT"
    ds.Modality = "CT"
    result = parse_dicom_file(ds)
    assert result.transfer_syntax_uid == ""
    assert len(result.tags) > 0
