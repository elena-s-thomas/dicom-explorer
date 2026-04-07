import pytest
from dicom_parser import DicomTag
from tag_categories import categorize_tags, filter_tags, highlight_text, CATEGORY_TAGS, UNCATEGORIZED_LABEL


def make_tag(keyword: str, tag_number: str = "(0000,0000)", value: str = "test") -> DicomTag:
    return DicomTag(keyword=keyword, tag_number=tag_number, name=keyword, vr="LO", value=value)


def test_category_tags_has_required_categories():
    required = {"Patient Information", "Study Information", "Series Information",
                "Equipment", "Image Parameters", "DICOM Encoding"}
    assert required.issubset(set(CATEGORY_TAGS.keys()))


def test_categorize_places_patient_name_in_patient():
    tags = [make_tag("PatientName", "(0010,0010)")]
    result = categorize_tags(tags)
    assert "PatientName" in [t.keyword for t in result["Patient Information"]]


def test_categorize_places_modality_in_series():
    tags = [make_tag("Modality", "(0008,0060)", "CT")]
    result = categorize_tags(tags)
    assert "Modality" in [t.keyword for t in result["Series Information"]]


def test_categorize_unknown_tag_goes_to_uncategorized():
    tags = [make_tag("UnknownPrivateTag", "(0009,0001)")]
    result = categorize_tags(tags)
    assert "UnknownPrivateTag" in [t.keyword for t in result[UNCATEGORIZED_LABEL]]


def test_categorize_all_input_tags_appear_in_output():
    tags = [
        make_tag("PatientName", "(0010,0010)"),
        make_tag("Modality", "(0008,0060)"),
        make_tag("UnknownTag", "(0009,0001)"),
    ]
    result = categorize_tags(tags)
    all_output = [t for group in result.values() for t in group]
    assert len(all_output) == len(tags)


def test_filter_tags_by_keyword():
    tags = [make_tag("PatientName"), make_tag("Modality"), make_tag("Rows")]
    result = filter_tags(tags, "patient")
    assert len(result) == 1
    assert result[0].keyword == "PatientName"


def test_filter_tags_by_tag_number():
    tags = [make_tag("PatientName", "(0010,0010)"), make_tag("Modality", "(0008,0060)")]
    result = filter_tags(tags, "0010,0010")
    assert len(result) == 1
    assert result[0].keyword == "PatientName"


def test_filter_tags_by_value():
    tags = [make_tag("Modality", value="CT"), make_tag("Rows", value="512")]
    result = filter_tags(tags, "CT")
    assert len(result) == 1
    assert result[0].keyword == "Modality"


def test_filter_empty_query_returns_all():
    tags = [make_tag("PatientName"), make_tag("Modality")]
    assert filter_tags(tags, "") == tags


def test_filter_case_insensitive():
    tags = [make_tag("PatientName")]
    assert len(filter_tags(tags, "PATIENT")) == 1
    assert len(filter_tags(tags, "patient")) == 1


def test_highlight_text_wraps_match():
    result = highlight_text("PatientName", "patient")
    assert "<mark>" in result.lower()


def test_highlight_text_empty_query_unchanged():
    assert highlight_text("PatientName", "") == "PatientName"


def test_filter_tags_by_name():
    tags = [DicomTag(keyword="PatientName", tag_number="(0010,0010)", name="Patient's Name", vr="PN", value="SMITH")]
    result = filter_tags(tags, "patient's name")
    assert len(result) == 1


def test_highlight_text_case_insensitive_uppercase():
    result = highlight_text("PatientName", "PATIENT")
    assert "<mark>" in result.lower()
