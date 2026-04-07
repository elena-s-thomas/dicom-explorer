from tag_descriptions import TAG_DESCRIPTIONS, get_tag_description

CLINICALLY_IMPORTANT_TAGS = [
    "PatientName", "PatientID", "AccessionNumber", "Modality",
    "SOPClassUID", "TransferSyntaxUID", "StudyInstanceUID",
    "WindowCenter", "WindowWidth", "PixelSpacing",
]


def test_tag_descriptions_has_at_least_40_entries():
    assert len(TAG_DESCRIPTIONS) >= 40


def test_clinically_important_tags_have_descriptions():
    for keyword in CLINICALLY_IMPORTANT_TAGS:
        assert keyword in TAG_DESCRIPTIONS, f"Missing description for {keyword}"


def test_descriptions_are_non_empty_strings():
    for keyword, desc in TAG_DESCRIPTIONS.items():
        assert isinstance(desc, str) and len(desc) > 10, f"Bad description for {keyword}"


def test_get_tag_description_returns_known():
    result = get_tag_description("PatientID")
    assert "MRN" in result or "record" in result.lower() or "identifier" in result.lower()


def test_get_tag_description_unknown_returns_empty():
    assert get_tag_description("NonExistentTag12345") == ""
