# Report-card OCR

The table engine reads final grade, subject identity and integer credits from each row.
It detects table boundaries and row positions from the image. It supports the current
right-to-left layout with final grade, credits, subject, course code and row index.
Other layouts return an explicit 422 from the OCR service. PDFs are not supported.

Subject identity is normalized using a subject vocabulary; level suffixes such as 2
are excluded from the canonical name and accuracy metric. Original OCR names and
alternative readings are retained. Grade candidates outside 0–20 are rejected.
Disagreements are marked with needs_review; selected values can still be wrong.
The grade selection prefers the 3x reading with fallback to other scales; credits
use majority voting. No reference grades or credits are imported into the engine.

Install the OCR Python dependencies with:
    pip install -r requirements-ocr.txt

Install Tesseract separately with the fas and eng language data. Its executable
can be supplied through TESSERACT_CMD, otherwise PATH and the Windows installation
location are checked.

Run structured extraction:
    venv/Scripts/python.exe -B test_ocr.py

The default output is uploads/ocr_results/multi_pass_results.json.
Use --legacy to run the previous full-page comparison.
The HTTP route POST /ocr/extract/{document_id} reads the stored document path and
returns structured rows without saving grades to the database.

Run the repeatable benchmark:
    venv/Scripts/python.exe -B benchmark_ocr.py --repeats 3

The private local fixture lives in tests/fixtures/report_reference.json and is used only
by the benchmark. This file and transcript images are intentionally excluded from Git.
Supply your own manually checked reference with `--reference path/to/reference.json`.
Its structure is illustrated below with synthetic example values:

```json
{
  "image": "path/to/your-report.png",
  "rows": [
    {"subject_name": "Example subject", "score": 12, "credits": 2}
  ]
}
```

Missing and extra rows count as errors. A complete row requires
the subject, final grade and credits all to match. The benchmark exits nonzero
below 80% complete-row accuracy.

On the single development image, three runs each produced:
- subject identity: 16/16 = 100%
- final grade: 13/16 = 81.25%
- credits: 16/16 = 100%
- complete rows: 13/16 = 81.25%

This image was used to develop the engine; these results are not a held-out or
multi-document accuracy estimate. Additional independently transcribed documents
are needed to measure generalization.

Tests:
    venv/Scripts/python.exe -B -m unittest tests.test_table_ocr tests.test_ocr_service -v


Public API and default CLI output are a JSON array. Each item contains exactly
subject_name, credits and score. Internal candidate readings remain inside the
engine for evaluation; they are not included in the public output.

Compact tables with combined subject/code and annual score are also supported.
When credits are absent, the public output uses 1. Existing nonzero credits are preserved.

Full-page reports with student-info boxes and an outer page frame use a fallback
that locates and validates the subject, credits, score and course-code cells
individually. It restricts row detection to the detected table, excluding footers.
This fixes header rejection, not the intrinsic accuracy of low-resolution images.

OCR is read-only with respect to reports and grades. Only the explicit
POST /documents/{id}/confirm endpoint persists reviewed rows, requiring
confirmed=true and valid subject, credit and score values. Extraction candidates
are not a training dataset and are not automatically recorded in grade tables.
