TAG_DESCRIPTIONS: dict[str, str] = {
    # Patient Information
    "PatientName": (
        "Patient's full name in DICOM format: LastName^FirstName^MiddleName^Prefix^Suffix. "
        "Used by PACS to identify studies and populate worklists."
    ),
    "PatientID": (
        "Hospital Medical Record Number (MRN). The primary key linking images to the "
        "patient's record in the HIS/RIS. Critical for PACS-EMR integration."
    ),
    "PatientBirthDate": (
        "Patient's date of birth in YYYYMMDD format. Used with PatientName to "
        "disambiguate records and calculate age-at-study."
    ),
    "PatientSex": (
        "Patient's sex: M=Male, F=Female, O=Other. Used in hanging protocols and "
        "some modality-specific display settings."
    ),
    "PatientAge": (
        "Patient's age at the time of the study, e.g., '045Y' for 45 years, '006M' "
        "for 6 months. Often derived from PatientBirthDate and StudyDate."
    ),
    "PatientSize": "Patient height in meters at time of study.",
    "PatientWeight": "Patient weight in kilograms at time of study.",
    "PatientComments": "Free-text field for additional patient notes. Often empty.",

    # Study Information
    "StudyDate": (
        "Date the study was performed (YYYYMMDD). Key field for PACS timeline views, "
        "priors matching, and RIS order reconciliation."
    ),
    "StudyTime": "Time the study started (HHMMSS.FFFFFF). Used with StudyDate for ordering.",
    "StudyDescription": (
        "Free-text description of the study, e.g., 'MRI BRAIN WITHOUT CONTRAST'. "
        "Set by the technologist or protocol. Used in PACS worklist display."
    ),
    "AccessionNumber": (
        "Unique identifier assigned by the RIS/HIS to link images to the radiology order. "
        "The primary key for PACS-RIS integration and report linking."
    ),
    "ReferringPhysicianName": (
        "Name of the ordering physician. Determines which provider receives study "
        "completion notifications and finalized reports."
    ),
    "StudyInstanceUID": (
        "Globally unique identifier (UID) for the entire study. The primary routing "
        "key used by PACS to associate series and images with one study."
    ),
    "StudyID": "Institution-assigned identifier for the study. Less unique than StudyInstanceUID.",
    "ModalitiesInStudy": "Comma-separated list of all modality types present in the study.",
    "RequestedProcedureDescription": "Description of the ordered procedure from the RIS/HIS.",

    # Series Information
    "SeriesDescription": (
        "Description of this image series, e.g., 'SAGITTAL T2 FLAIR'. "
        "Set by the scanning protocol. Used in PACS hanging protocols."
    ),
    "Modality": (
        "Type of imaging equipment: CT=Computed Tomography, MR=Magnetic Resonance, "
        "US=Ultrasound, CR=Computed Radiography, DR=Digital Radiography, "
        "NM=Nuclear Medicine, PT=PET, DX=Digital X-ray. "
        "The primary field driving PACS routing rules and hanging protocols."
    ),
    "BodyPartExamined": (
        "Standardized body part code, e.g., 'BRAIN', 'CHEST', 'ABDOMEN'. "
        "Used by PACS hanging protocols to select the correct display layout."
    ),
    "ProtocolName": (
        "Scanner protocol name used to acquire this series. Important for protocol "
        "management, dose tracking, and cross-scanner consistency."
    ),
    "SeriesInstanceUID": (
        "Globally unique identifier for this series. Used to group related images "
        "and distinguish reconstructions from the same acquisition."
    ),
    "SeriesNumber": "Numeric sequence identifier for this series within the study.",
    "SeriesDate": "Date this series was acquired (YYYYMMDD).",
    "SeriesTime": "Time this series was acquired (HHMMSS.FFFFFF).",
    "PerformingPhysicianName": "Name of the physician or technologist who performed the scan.",

    # Equipment
    "Manufacturer": (
        "Equipment manufacturer, e.g., Siemens Healthineers, GE HealthCare, Philips. "
        "Used for service records, compatibility checks, and upgrade planning."
    ),
    "ManufacturerModelName": (
        "Scanner model name, e.g., 'SOMATOM Definition AS+', 'SIGNA Premier'. "
        "Important for cross-scanner protocol consistency and service contracts."
    ),
    "StationName": (
        "The DICOM Application Entity (AE) Title of the imaging device. "
        "Used as the source identifier in PACS routing rules."
    ),
    "DeviceSerialNumber": "Scanner serial number. Used for service records and calibration tracking.",
    "SoftwareVersions": "Software/firmware version of the imaging system.",
    "InstitutionName": "Name of the institution or hospital that owns the scanner.",
    "InstitutionalDepartmentName": "Department within the institution, e.g., 'RADIOLOGY'.",

    # Image Parameters
    "Rows": "Number of pixel rows in the image (image height in pixels).",
    "Columns": "Number of pixel columns in the image (image width in pixels).",
    "PixelSpacing": (
        "Physical distance between pixel centers in mm: [row spacing, column spacing]. "
        "Essential for accurate distance and area measurements in PACS."
    ),
    "SliceThickness": (
        "Thickness of the imaging slice in mm. Thinner slices provide better z-axis "
        "resolution for 3D reconstructions (MPR, MIP, VR)."
    ),
    "WindowCenter": (
        "Center value of the display window (level). Determines image brightness. "
        "Clinical defaults: CT soft tissue=40, lung=-600, bone=400; MR varies by sequence."
    ),
    "WindowWidth": (
        "Width of the display window. Determines image contrast. "
        "Narrower windows increase contrast; wider windows show a broader value range. "
        "CT soft tissue=400, lung=1500, bone=1500."
    ),
    "BitsAllocated": "Number of bits allocated per pixel in storage (typically 8, 12, or 16).",
    "BitsStored": "Number of bits used to store each pixel value (may be less than BitsAllocated).",
    "PhotometricInterpretation": (
        "Defines the color space: MONOCHROME1 (inverted), MONOCHROME2 (normal grayscale), "
        "RGB, YBR_FULL_422, PALETTE COLOR."
    ),
    "SamplesPerPixel": "Number of color components per pixel: 1 for grayscale, 3 for RGB/YBR.",
    "RepetitionTime": (
        "MRI: Time in milliseconds between successive RF excitation pulses (TR). "
        "Short TR → T1-weighted; long TR → T2/PD-weighted."
    ),
    "EchoTime": (
        "MRI: Time in milliseconds between RF pulse center and echo peak (TE). "
        "Short TE → T1/PD-weighted; long TE → T2-weighted."
    ),
    "MagneticFieldStrength": (
        "MRI: Main magnetic field strength in Tesla (e.g., 1.5, 3.0, 7.0). "
        "Affects SNR, contrast, and specific artifact patterns."
    ),
    "KVP": "CT/X-ray: Peak kilovoltage of the X-ray tube. Affects contrast and patient dose.",
    "ExposureTime": "CT/X-ray: Exposure time in milliseconds.",
    "XRayTubeCurrent": "CT/X-ray: Tube current in milliamperes (mA). Affects image noise and dose.",
    "ImagePositionPatient": (
        "3D coordinates (x,y,z in mm) of the upper-left corner of the image in the "
        "Patient Coordinate System. Used for spatial registration and MPR reconstruction."
    ),
    "ImageOrientationPatient": (
        "Direction cosines of the first row and first column of the image relative to "
        "the patient. Together with ImagePositionPatient, defines the image plane in 3D space."
    ),
    "SliceLocation": "Relative position of the image plane in mm along the normal of the image plane.",

    # DICOM Encoding
    "TransferSyntaxUID": (
        "Defines how pixel data is encoded: byte order (little/big endian), "
        "VR type (explicit/implicit), and compression algorithm. "
        "The PACS and viewer must support this syntax to display the image."
    ),
    "SOPClassUID": (
        "Identifies the type of DICOM object stored, e.g., CT Image Storage, MR Image Storage. "
        "Drives display protocols, routing rules, and workflow steps in PACS."
    ),
    "SOPInstanceUID": (
        "Globally unique identifier for this specific image instance. "
        "The primary key for all DICOM operations: retrieval, routing, and de-duplication."
    ),
    "SpecificCharacterSet": (
        "Character encoding for text fields, e.g., ISO_IR 6 (ASCII), ISO_IR 192 (UTF-8), "
        "ISO_IR 100 (Latin-1). Affects how PatientName and other text fields are decoded."
    ),
    "MediaStorageSOPClassUID": "SOP Class UID recorded in the DICOM file meta header.",
    "MediaStorageSOPInstanceUID": "SOP Instance UID recorded in the DICOM file meta header.",
    "FileMetaInformationVersion": "Version of the DICOM File Meta Information header (always \\x00\\x01).",
    "ImplementationClassUID": "UID identifying the software implementation that created this file.",
    "ImplementationVersionName": "Version name of the software implementation that created this file.",
}


def get_tag_description(keyword: str) -> str:
    """Return tooltip description for a DICOM keyword, or empty string if unknown."""
    return TAG_DESCRIPTIONS.get(keyword, "")
