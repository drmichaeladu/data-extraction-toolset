"""
PDF Data Extractor - Streamlit Web UI

Production-ready Streamlit application for PDF table extraction.
"""

import logging
import tempfile
from pathlib import Path
from typing import List

import pandas as pd
import streamlit as st

from pdf_data_extractor.config.settings import Settings, load_settings
from pdf_data_extractor.core.exporter import DataExporter
from pdf_data_extractor.core.extractor import PDFExtractor
from pdf_data_extractor.core.quality import DataQualityProcessor
from pdf_data_extractor.utils.logger import setup_logging

# Suppress verbose logging in Streamlit
logging.getLogger("pdfplumber").setLevel(logging.WARNING)
logging.getLogger("PIL").setLevel(logging.WARNING)
logging.getLogger("openpyxl").setLevel(logging.WARNING)

# Setup logging
setup_logging(level="INFO", use_colors=False)

st.set_page_config(
    page_title="PDF Data Extractor",
    page_icon="📄",
    layout="wide",
)

st.title("PDF Data Extractor")
st.caption("Extract tables from PDF files and export to Excel, CSV, or JSON")

settings = load_settings()

with st.sidebar:
    st.header("Settings")
    pdf_files = st.file_uploader(
        "Upload PDF(s)",
        type=["pdf"],
        accept_multiple_files=True,
    )
    page_range = st.text_input(
        "Page range (optional)",
        placeholder="e.g. 1-50 or 15,20-30",
        help="Leave empty for all pages",
    )
    merge_from = st.text_input(
        "Merge from (optional)",
        value=settings.get("merge_from", "Page_15_Table_1"),
        help="Origin to start merging tables. Use 'auto' for auto-detect.",
    )
    no_merge = st.checkbox("No merge (export each table separately)", False)
    output_format = st.selectbox(
        "Output format",
        ["excel", "csv", "json"],
        index=0,
    )
    infer_types = st.checkbox("Infer column types", True)
    deduplicate = st.checkbox("Remove duplicates", False)
    drop_empty_columns = st.checkbox("Drop empty columns", False)

if not pdf_files:
    st.info("Upload one or more PDF files to get started.")
    st.stop()

# Initialize processors
extractor = PDFExtractor(resume_on_error=True)
quality_processor = DataQualityProcessor()
exporter = DataExporter()

tables_all: List[pd.DataFrame] = []
sources: List[str] = []

for pdf_file in pdf_files:
    with st.spinner(f"Parsing {pdf_file.name}..."):
        path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                tmp.write(pdf_file.getbuffer())
                path = Path(tmp.name)

            tables = extractor.extract(
                path,
                page_range=page_range or None,
            )

            tables = quality_processor.process(
                tables,
                infer_types=infer_types,
                deduplicate=deduplicate,
                drop_empty_columns=drop_empty_columns,
            )

            for df in tables:
                tables_all.append(df)
                sources.append(df.attrs.get("origin", "?"))

        except Exception as e:
            st.error(f"Error processing {pdf_file.name}: {e}")
            logging.exception(f"Error processing {pdf_file.name}")
            continue
        finally:
            if path and path.exists():
                path.unlink(missing_ok=True)

if not tables_all:
    st.warning("No tables extracted.")
    st.stop()

st.success(f"Extracted {len(tables_all)} tables from {len(pdf_files)} PDF(s)")

merge_point = None if merge_from == "auto" else (merge_from or settings.get("merge_from"))

tab1, tab2, tab3 = st.tabs(["Preview", "Export", "Table list"])

with tab1:
    idx = st.selectbox(
        "Select table to preview",
        range(len(tables_all)),
        format_func=lambda i: f"{i+1}. {sources[i]} ({len(tables_all[i])} rows)",
    )
    if idx is not None:
        st.dataframe(tables_all[idx], use_container_width=True)

with tab2:
    out_name = st.text_input(
        "Output filename (without extension)",
        value="PDF_extracted_tables",
    )
    if st.button("Export"):
        ext = (
            ".xlsx"
            if output_format == "excel"
            else (".csv" if output_format == "csv" else ".json")
        )
        output_path = Path(out_name).with_suffix(ext)
        if output_path.suffix != ext:
            output_path = Path(str(output_path) + ext)

        with st.spinner("Exporting..."):
            try:
                if output_format == "excel":
                    exporter.export_to_excel(
                        tables_all,
                        output_path,
                        merge_from=merge_point,
                        no_merge=no_merge,
                    )
                elif output_format == "csv":
                    exporter.export_to_csv(
                        tables_all,
                        output_path,
                        merge_from=merge_point,
                        no_merge=no_merge,
                    )
                else:
                    exporter.export_to_json(
                        tables_all,
                        output_path,
                        merge_from=merge_point,
                        no_merge=no_merge,
                    )

                st.success(f"Exported to {output_path}")
                data = output_path.read_bytes()
                mime = (
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    if output_format == "excel"
                    else ("text/csv" if output_format == "csv" else "application/json")
                )
                st.download_button(
                    "Download",
                    data=data,
                    file_name=output_path.name,
                    mime=mime,
                )
            except Exception as e:
                st.error(str(e))
                logging.exception("Export error")

with tab3:
    for i, (df, src) in enumerate(zip(tables_all, sources)):
        with st.expander(f"{i+1}. {src} ({len(df)} rows × {len(df.columns)} cols)"):
            st.dataframe(df.head(20), use_container_width=True)
