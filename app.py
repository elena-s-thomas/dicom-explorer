"""DICOM Metadata Explorer — Streamlit app."""
from __future__ import annotations

import io
from pathlib import Path

import pydicom
import streamlit as st

from conformance import check_conformance
from dicom_parser import ParsedDicom, parse_dicom_file
from sample_files import get_sample_files
from tag_categories import UNCATEGORIZED_LABEL, categorize_tags, filter_tags, highlight_text
from tag_descriptions import get_tag_description

st.set_page_config(
    page_title="DICOM Metadata Explorer",
    page_icon="🏥",
    layout="wide",
)

# ── Header ────────────────────────────────────────────────────────────────────

st.title("🏥 DICOM Metadata Explorer")
st.markdown(
    "Upload a DICOM file to explore its metadata tags, organized by clinical category. "
    "All processing happens on this server — no data is stored or transmitted."
)
st.divider()

# ── File Selection ─────────────────────────────────────────────────────────────

col_upload, col_sample = st.columns([2, 1])

parsed: ParsedDicom | None = None
source_label = ""

with col_upload:
    uploaded = st.file_uploader(
        "Upload a DICOM file (.dcm)",
        type=["dcm", ""],
        help="Drag and drop a .dcm file, or click to browse.",
    )
    if uploaded:
        try:
            ds = pydicom.dcmread(io.BytesIO(uploaded.read()))
            parsed = parse_dicom_file(ds)
            source_label = uploaded.name
        except Exception as exc:
            st.error(f"Could not parse DICOM file: {exc}")

with col_sample:
    sample_files = get_sample_files()
    if sample_files:
        st.markdown("**Or choose a sample file:**")
        selected_label = st.selectbox(
            "Sample files",
            options=["— select —"] + list(sample_files.keys()),
            label_visibility="collapsed",
        )
        if selected_label != "— select —" and parsed is None:
            try:
                parsed = parse_dicom_file(sample_files[selected_label])
                source_label = selected_label
            except Exception as exc:
                st.error(f"Could not load sample file: {exc}")

if parsed is None:
    st.info("Upload a DICOM file or select a sample to get started.")
    st.stop()

# ── Conformance Summary Card ──────────────────────────────────────────────────

st.subheader(f"📋 Summary — {source_label}")

conformance = check_conformance(parsed)

summary_cols = st.columns(4)
summary_cols[0].metric("Modality", conformance.modality or "—")
summary_cols[1].metric("SOP Class", conformance.sop_class_name or "—")
summary_cols[2].metric("Transfer Syntax", conformance.transfer_syntax_name or "—")
summary_cols[3].metric("Total Tags", str(conformance.total_tags))

if conformance.is_compliant:
    st.success("✅ File contains all required DICOM tags.")
else:
    for warning in conformance.warnings:
        st.warning(f"⚠️ {warning}")

st.divider()

# ── Search and Filter ─────────────────────────────────────────────────────────

search_col, filter_col = st.columns([3, 1])

with search_col:
    query = st.text_input(
        "Search tags",
        placeholder="Search by tag name, tag number, or value…",
        label_visibility="collapsed",
    )

with filter_col:
    from tag_categories import CATEGORY_TAGS
    category_options = ["All Categories"] + list(CATEGORY_TAGS.keys()) + [UNCATEGORIZED_LABEL]
    category_filter = st.selectbox("Filter by category", category_options, label_visibility="collapsed")

# Apply search filter
display_tags = filter_tags(parsed.tags, query)

# ── Categorized Tag Sections ──────────────────────────────────────────────────

categorized = categorize_tags(display_tags)

for category_name, tags in categorized.items():
    if not tags:
        continue
    if category_filter != "All Categories" and category_filter != category_name:
        continue

    with st.expander(f"**{category_name}** ({len(tags)} tag{'s' if len(tags) != 1 else ''})", expanded=category_name in ("Patient Information", "Study Information")):
        for tag in tags:
            description = get_tag_description(tag.keyword)
            name_display = highlight_text(tag.name, query)
            tag_num_display = highlight_text(tag.tag_number, query)
            value_display = highlight_text(tag.value, query)

            if description:
                label_html = (
                    f'<span title="{description}" style="cursor:help; border-bottom:1px dotted #999;">'
                    f"<strong>{name_display}</strong>"
                    f'</span> <span style="color:#868e96; font-size:0.85em;">{tag_num_display}</span>'
                    f' <span style="color:#495057;">{tag.vr}</span>'
                )
            else:
                label_html = (
                    f"<strong>{name_display}</strong> "
                    f'<span style="color:#868e96; font-size:0.85em;">{tag_num_display}</span>'
                    f' <span style="color:#495057;">{tag.vr}</span>'
                )

            st.markdown(
                f'{label_html}: <code>{value_display}</code>',
                unsafe_allow_html=True,
            )

# ── Footer ────────────────────────────────────────────────────────────────────

st.divider()
st.markdown(
    "<div style='text-align:center; color:#868e96; font-size:0.8em;'>"
    "Built by <a href='https://www.elena-thomas.com' target='_blank'>Elena Thomas</a> · "
    "<a href='https://github.com/elena-s-thomas/dicom-explorer' target='_blank'>GitHub</a>"
    "</div>",
    unsafe_allow_html=True,
)
