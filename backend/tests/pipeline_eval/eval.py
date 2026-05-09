#!/usr/bin/env python3
"""
Pipeline accuracy evaluation: OCR + structuring stages vs. known-good outputs.

Runs each ModelConfig N times against every TestCase, scores each FieldCheck,
and writes a detailed JSON report per run to results/<model_id>_run<n>_<ts>.json.

Usage
-----
  cd backend
  python tests/pipeline_eval/eval.py                          # all configs, 1 run each
  python tests/pipeline_eval/eval.py --runs 3                 # 3 runs per config
  python tests/pipeline_eval/eval.py --model openai_gpt4o     # one config
  python tests/pipeline_eval/eval.py --test german_invoice_structuring
  python tests/pipeline_eval/eval.py --output ./results

Adding real document fixtures
------------------------------
Place files in tests/pipeline_eval/fixtures/ and add TestCase entries with
`document_path` pointing to the filename (mime_type must match the file).
Leave `ocr_override` as None to run the full OCR → structuring pipeline.

Field check paths
-----------------
  "category"                                    → top-level field
  "document_date"                               → top-level field
  "document_specific_metadata.total_amount"     → key inside metadata dict
  "document_specific_metadata.vendor_address"   → key inside metadata dict

For metadata keys the evaluator first tries an exact match, then a normalised
match (case-insensitive, ignoring _ - and spaces).  For numeric checks it also
does a secondary scan of all metadata values and awards 0.5 if the right number
appears under a different key.

Match types
-----------
  exact       str(actual) == str(expected)
  icontains   str(expected).lower() in str(actual).lower()
  regex       re.search(expected, str(actual))
  numeric     abs(actual - expected) / expected <= tolerance  (default 2 %)
  any_of      actual in expected  (expected must be a list)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# Make backend importable regardless of CWD
_BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_BACKEND_DIR))

from app.config import settings
from app.models.document import DocumentStructured
import app.pipeline.ocr as ocr_stage
import app.pipeline.structuring as struct_stage

FIXTURES_DIR = Path(__file__).parent / "fixtures"
RESULTS_DIR = Path(__file__).parent / "results"


# ═══════════════════════════════════════════════════════════════════════════════
# Test-case schema
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class FieldCheck:
    """One assertion against the structured output."""
    field: str       # dot-path: "category" or "document_specific_metadata.total_amount"
    expected: Any    # for any_of: a list of acceptable values
    match: str       # "exact" | "icontains" | "regex" | "numeric" | "any_of"
    tolerance: float = 0.02  # relative tolerance for "numeric" (2 % default)
    weight: float = 1.0


@dataclass
class TestCase:
    id: str
    description: str
    mime_type: str = "application/pdf"
    document_path: Optional[str] = None   # relative to fixtures/; None → use ocr_override
    ocr_override: Optional[str] = None    # skip OCR stage, feed this text to structuring
    checks: list[FieldCheck] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# Model configuration
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ModelConfig:
    id: str
    ocr_backend: str = "cloud"   # "local" | "cloud"
    ocr_model: str = ""
    llm_backend: str = "cloud"
    llm_model: str = ""
    api_key: Optional[str] = None   # overrides LITELLM_API_KEY env var
    api_base: Optional[str] = None  # overrides LITELLM_API_BASE env var


# ═══════════════════════════════════════════════════════════════════════════════
# ── EDIT HERE ──  Test cases
# ═══════════════════════════════════════════════════════════════════════════════

TEST_CASES: list[TestCase] = [

    # ── Structuring-only (known OCR text → evaluate structuring accuracy) ─────

    TestCase(
        id="german_invoice_structuring",
        description="German invoice – net/VAT/gross amounts, date, vendor address, IBAN",
        ocr_override="""
Rechnung
Rechnungsnummer: 2024-0123
Datum: 15.03.2024

Verkäufer:
Musterfirma GmbH
Hauptstraße 42
80331 München
USt-IdNr.: DE123456789

Käufer:
Max Mustermann
Testgasse 7
1010 Wien

Leistungsbeschreibung:
- Softwareentwicklung (10h à 120,00 €)    1.200,00 €
- Projektmanagement (5h à 80,00 €)          400,00 €

Nettobetrag:    1.600,00 €
MwSt. 19%:        304,00 €
Gesamtbetrag:   1.904,00 €

Zahlungsziel: 30 Tage netto
IBAN: DE89 3704 0044 0532 0130 00
""",
        checks=[
            FieldCheck("category", "invoice", "exact"),
            FieldCheck("document_date", "2024-03-15", "exact", weight=2.0),
            FieldCheck("language", "de", "exact"),
            FieldCheck("document_specific_metadata.total_amount", 1904.00, "numeric", weight=3.0),
            FieldCheck("document_specific_metadata.net_amount", 1600.00, "numeric", weight=2.0),
            FieldCheck("document_specific_metadata.vat_amount", 304.00, "numeric", weight=2.0),
            FieldCheck("document_specific_metadata.invoice_number", "2024-0123", "icontains", weight=2.0),
            FieldCheck("document_specific_metadata.vendor_name", "Musterfirma", "icontains", weight=1.5),
            FieldCheck("document_specific_metadata.vendor_address", "München", "icontains", weight=1.5),
            FieldCheck("document_specific_metadata.iban",
                       r"DE89[\s\-]*3704[\s\-]*0044[\s\-]*0532[\s\-]*0130[\s\-]*00",
                       "regex", weight=2.0),
        ],
    ),

    TestCase(
        id="english_receipt_structuring",
        description="English supermarket receipt – subtotal, tax, total, store name + address",
        ocr_override="""
WHOLE FOODS MARKET
123 Main Street
San Francisco, CA 94102
Tel: (415) 555-0123

Date: 07/22/2024  Time: 14:35

ORGANIC MILK 1GAL         4.99
SOURDOUGH BREAD           5.49
AVOCADO x3                6.97
FAIR TRADE COFFEE         12.99
SPARKLING WATER 6PK       7.49

Subtotal:                37.93
Tax (8.5%):               3.22
TOTAL:                   41.15

Payment: VISA ****4242
Thank you for shopping!
""",
        checks=[
            FieldCheck("category", "receipt", "exact"),
            FieldCheck("document_date", "2024-07-22", "exact", weight=2.0),
            FieldCheck("language", "en", "exact"),
            FieldCheck("document_specific_metadata.total_amount", 41.15, "numeric", weight=3.0),
            FieldCheck("document_specific_metadata.subtotal", 37.93, "numeric", weight=2.0),
            FieldCheck("document_specific_metadata.store_name", "Whole Foods", "icontains", weight=1.5),
            FieldCheck("document_specific_metadata.store_address", "San Francisco", "icontains", weight=1.0),
        ],
    ),

    TestCase(
        id="german_rental_contract_structuring",
        description="German rental contract – parties, property address, rent, deposit, date",
        ocr_override="""
MIETVERTRAG

Vermieter: Peter Müller, Rosenweg 3, 10115 Berlin
Mieter: Anna Schmidt, derzeit wohnhaft: Lindenstr. 5, 20099 Hamburg

Mietobjekt: Wohnung im 2. OG, Berliner Allee 17, 10707 Berlin

Mietbeginn: 01.06.2024
Mietdauer: unbefristet

Monatliche Miete:
  Grundmiete:          950,00 €
  Betriebskosten:      150,00 €
  Gesamtmiete:       1.100,00 €

Kaution: 2.850,00 € (3 Monatskaltmieten)

Unterzeichnet am 15.05.2024 in Berlin.

_________________________     _________________________
Peter Müller (Vermieter)       Anna Schmidt (Mieterin)
""",
        checks=[
            FieldCheck("category", "contract", "exact"),
            FieldCheck("document_date", "2024-05-15", "exact", weight=2.0),
            FieldCheck("language", "de", "exact"),
            FieldCheck("document_specific_metadata.monthly_rent", 1100.00, "numeric", weight=3.0),
            FieldCheck("document_specific_metadata.deposit", 2850.00, "numeric", weight=2.0),
            FieldCheck("document_specific_metadata.property_address", "Berlin", "icontains", weight=2.0),
            FieldCheck("document_specific_metadata.landlord", "Peter Müller", "icontains", weight=1.5),
            FieldCheck("document_specific_metadata.tenant", "Anna Schmidt", "icontains", weight=1.5),
        ],
    ),

    TestCase(
        id="english_medical_bill_structuring",
        description="English hospital bill – charges, patient balance, patient name, provider",
        ocr_override="""
CITY GENERAL HOSPITAL
Patient Services Department
500 Medical Center Drive
Chicago, IL 60601

STATEMENT OF ACCOUNT

Patient: John Doe
Account #: MED-2024-78932
Date of Service: 2024-02-14
Statement Date: 2024-02-28

Services Rendered:
  Emergency Room Visit              $850.00
  X-Ray (Chest, 2 views)           $320.00
  Lab Work (CBC, Metabolic Panel)  $280.00
  Physician Fee                    $450.00

Total Charges:                   $1,900.00
Insurance Payment (BlueCross):  -$1,425.00
Patient Balance Due:               $475.00

Payment due within 30 days.
""",
        checks=[
            FieldCheck("category", "medical", "exact"),
            FieldCheck("document_date", ["2024-02-14", "2024-02-28"], "any_of", weight=2.0),
            FieldCheck("language", "en", "exact"),
            FieldCheck("document_specific_metadata.total_charges", 1900.00, "numeric", weight=2.0),
            FieldCheck("document_specific_metadata.patient_balance", 475.00, "numeric", weight=3.0),
            FieldCheck("document_specific_metadata.patient_name", "John Doe", "icontains", weight=1.5),
            FieldCheck("document_specific_metadata.provider", "City General Hospital", "icontains", weight=1.0),
        ],
    ),

    # ── Full-pipeline tests (OCR + structuring from real documents) ────────────
    # Place files in tests/pipeline_eval/fixtures/ then uncomment:
    #
    # TestCase(
    #     id="invoice_pdf_full_pipeline",
    #     description="Scanned invoice PDF – full OCR → structuring",
    #     mime_type="application/pdf",
    #     document_path="invoice_sample.pdf",
    #     checks=[
    #         FieldCheck("category", "invoice", "exact"),
    #         FieldCheck("document_date", "2024-03-15", "exact", weight=2.0),
    #         FieldCheck("document_specific_metadata.total_amount", 1904.00, "numeric", weight=3.0),
    #     ],
    # ),
]


# ═══════════════════════════════════════════════════════════════════════════════
# ── EDIT HERE ──  Model configs to benchmark
# ═══════════════════════════════════════════════════════════════════════════════
# API keys are read from the LITELLM_API_KEY env var by default.
# Set api_key= here to override per-config.

MODEL_CONFIGS: list[ModelConfig] = [
    ModelConfig(
        id="openai_gpt4o",
        ocr_backend="cloud",
        ocr_model="gpt-4o",
        llm_backend="cloud",
        llm_model="gpt-4o",
    ),
    ModelConfig(
        id="claude_sonnet",
        ocr_backend="cloud",
        ocr_model="claude-3-5-sonnet-20241022",
        llm_backend="cloud",
        llm_model="claude-3-5-sonnet-20241022",
    ),
    # Local Ollama — uncomment if you have Ollama running
    # ModelConfig(
    #     id="local_llava_mistral",
    #     ocr_backend="local",
    #     ocr_model="llava",
    #     llm_backend="local",
    #     llm_model="mistral",
    # ),
]


# ═══════════════════════════════════════════════════════════════════════════════
# Result dataclasses (used for JSON serialisation)
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class FieldResult:
    field: str
    expected: Any
    actual: Any
    match_type: str
    passed: bool
    score: float    # 0.0, 0.5 (value found under wrong key), or 1.0
    weight: float
    notes: str = ""


@dataclass
class TestCaseResult:
    test_case_id: str
    description: str
    score: float
    ocr_text: str
    structured_output: Optional[dict]
    field_results: list[FieldResult]
    error: Optional[str]
    duration_s: float


@dataclass
class RunResult:
    run_index: int
    timestamp: str
    model_config_id: str
    model_config: ModelConfig
    test_case_results: list[TestCaseResult]
    summary: dict


# ═══════════════════════════════════════════════════════════════════════════════
# Settings patching
# ═══════════════════════════════════════════════════════════════════════════════

def _apply_model_config(mc: ModelConfig) -> None:
    """Mutate the global settings singleton to match this model config."""
    def _set(attr: str, val: Any) -> None:
        try:
            object.__setattr__(settings, attr, val)
        except Exception:
            settings.__dict__[attr] = val

    _set("ocr_backend", mc.ocr_backend)
    _set("llm_backend", mc.llm_backend)

    if mc.ocr_backend == "local":
        _set("ocr_model_local", mc.ocr_model)
    else:
        _set("ocr_model_cloud", mc.ocr_model)

    if mc.llm_backend == "local":
        _set("llm_model_local", mc.llm_model)
    else:
        _set("llm_model_cloud", mc.llm_model)

    if mc.api_key is not None:
        _set("litellm_api_key", mc.api_key)
    if mc.api_base is not None:
        _set("litellm_api_base", mc.api_base)


# ═══════════════════════════════════════════════════════════════════════════════
# Field value extraction (dot-path with fuzzy key matching)
# ═══════════════════════════════════════════════════════════════════════════════

def _norm_key(k: str) -> str:
    return k.lower().replace("_", "").replace("-", "").replace(" ", "")


def _get_field(structured: DocumentStructured, path: str) -> tuple[Any, bool, str]:
    """
    Resolve a dot-path.  Returns (value, found, resolved_path).
    For nested dicts tries exact key first then normalised key.
    """
    data = structured.model_dump()
    parts = path.split(".", 1)
    key0 = parts[0]

    if key0 not in data:
        return None, False, path

    val = data[key0]
    if len(parts) == 1:
        return val, True, key0

    rest = parts[1]
    if not isinstance(val, dict):
        return None, False, path

    if rest in val:
        return val[rest], True, f"{key0}.{rest}"

    rest_norm = _norm_key(rest)
    for k, v in val.items():
        if _norm_key(k) == rest_norm:
            return v, True, f"{key0}.{k} [≈'{rest}']"

    return None, False, path


# ═══════════════════════════════════════════════════════════════════════════════
# Numeric parsing (handles €/$, German thousand separators)
# ═══════════════════════════════════════════════════════════════════════════════

def _to_float(val: Any) -> Optional[float]:
    if isinstance(val, (int, float)):
        return float(val)
    if not isinstance(val, str):
        return None
    s = re.sub(r"[€$£\s]", "", val.strip())
    # German format: 1.904,00  →  1904.00
    if re.match(r"^\-?\d{1,3}(\.\d{3})+(,\d+)?$", s):
        s = s.replace(".", "").replace(",", ".")
    else:
        # English thousand separators: 1,900.00  →  1900.00
        s = re.sub(r",(?=\d{3})", "", s)
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# Scoring
# ═══════════════════════════════════════════════════════════════════════════════

def _score_check(check: FieldCheck, structured: DocumentStructured) -> FieldResult:
    actual, found, resolved = _get_field(structured, check.field)
    notes = f"resolved as '{resolved}'" if resolved != check.field else ""

    if not found:
        # For numeric checks: secondary scan of parent dict for matching value
        if check.match == "numeric" and "." in check.field:
            parent_key = check.field.split(".")[0]
            meta = structured.model_dump().get(parent_key, {})
            if isinstance(meta, dict):
                e_f = _to_float(check.expected)
                for k, v in meta.items():
                    v_f = _to_float(v)
                    if v_f is not None and e_f is not None:
                        if abs(v_f - e_f) / (abs(e_f) or 1) <= check.tolerance:
                            return FieldResult(
                                field=check.field, expected=check.expected,
                                actual=v, match_type=check.match,
                                passed=True, score=0.5, weight=check.weight,
                                notes=f"value found under key '{k}' (key mismatch → half score)",
                            )
        return FieldResult(
            field=check.field, expected=check.expected, actual=None,
            match_type=check.match, passed=False, score=0.0, weight=check.weight,
            notes=f"field not found{'; ' + notes if notes else ''}",
        )

    # Evaluate the match
    passed = False
    extra = ""
    if check.match == "exact":
        passed = str(actual).strip() == str(check.expected).strip()
    elif check.match == "icontains":
        passed = str(check.expected).lower() in str(actual).lower()
    elif check.match == "regex":
        passed = bool(re.search(str(check.expected), str(actual)))
    elif check.match == "numeric":
        a_f, e_f = _to_float(actual), _to_float(check.expected)
        if a_f is not None and e_f is not None:
            rel_err = abs(a_f - e_f) / (abs(e_f) or 1)
            passed = rel_err <= check.tolerance
            if not passed:
                extra = f"rel_err={rel_err:.3f}"
        else:
            extra = f"could not parse as number: actual={actual!r}"
    elif check.match == "any_of":
        expected_strs = [str(e).strip() for e in check.expected]
        passed = actual in check.expected or str(actual).strip() in expected_strs

    full_notes = "; ".join(filter(None, [notes, extra]))
    return FieldResult(
        field=check.field, expected=check.expected, actual=actual,
        match_type=check.match, passed=passed,
        score=1.0 if passed else 0.0, weight=check.weight, notes=full_notes,
    )


def _weighted_score(results: list[FieldResult]) -> float:
    total_w = sum(r.weight for r in results)
    return sum(r.score * r.weight for r in results) / total_w if total_w else 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# Pipeline runner
# ═══════════════════════════════════════════════════════════════════════════════

async def _run_test_case(tc: TestCase) -> TestCaseResult:
    t0 = time.monotonic()
    ocr_text = ""
    structured: Optional[DocumentStructured] = None
    error: Optional[str] = None

    try:
        if tc.ocr_override is not None:
            ocr_text = tc.ocr_override
        elif tc.document_path is not None:
            doc_path = FIXTURES_DIR / tc.document_path
            file_bytes = doc_path.read_bytes()
            ocr_text = await ocr_stage.run(file_bytes, tc.mime_type)
        else:
            raise ValueError(f"TestCase '{tc.id}' needs document_path or ocr_override")

        structured = await struct_stage.run(ocr_text)

    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"

    field_results: list[FieldResult] = []
    if structured is not None:
        field_results = [_score_check(c, structured) for c in tc.checks]

    return TestCaseResult(
        test_case_id=tc.id,
        description=tc.description,
        score=_weighted_score(field_results) if not error else 0.0,
        ocr_text=ocr_text,
        structured_output=structured.model_dump() if structured else None,
        field_results=field_results,
        error=error,
        duration_s=round(time.monotonic() - t0, 2),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# Evaluation loop
# ═══════════════════════════════════════════════════════════════════════════════

async def run_evaluation(
    model_configs: list[ModelConfig],
    test_cases: list[TestCase],
    n_runs: int,
    output_dir: Path,
) -> list[RunResult]:
    output_dir.mkdir(parents=True, exist_ok=True)
    all_results: list[RunResult] = []

    for mc in model_configs:
        _apply_model_config(mc)
        print(f"\n{'═' * 62}")
        print(f"  Config : {mc.id}")
        print(f"  OCR    : {mc.ocr_backend}/{mc.ocr_model or '(default)'}")
        print(f"  LLM    : {mc.llm_backend}/{mc.llm_model or '(default)'}")
        print(f"{'═' * 62}")

        for run_idx in range(1, n_runs + 1):
            ts = datetime.now().strftime("%Y%m%dT%H%M%S")
            print(f"\n  Run {run_idx}/{n_runs}  [{ts}]")
            tc_results: list[TestCaseResult] = []

            for tc in test_cases:
                print(f"    {tc.id:<45} ", end="", flush=True)
                result = await _run_test_case(tc)
                tc_results.append(result)

                if result.error:
                    print(f"ERROR  {result.error[:60]}")
                else:
                    passed = sum(1 for r in result.field_results if r.passed)
                    total = len(result.field_results)
                    print(f"{result.score * 100:5.1f}%  ({passed}/{total})  {result.duration_s}s")

            summary = _build_summary(tc_results)
            run = RunResult(
                run_index=run_idx,
                timestamp=ts,
                model_config_id=mc.id,
                model_config=mc,
                test_case_results=tc_results,
                summary=summary,
            )
            all_results.append(run)
            _save_run(run, output_dir)
            _print_run_summary(summary, mc.id, run_idx)

    return all_results


def _build_summary(results: list[TestCaseResult]) -> dict:
    total_checks = sum(len(r.field_results) for r in results)
    passed_checks = sum(sum(1 for f in r.field_results if f.passed) for r in results)
    partial_checks = sum(
        sum(1 for f in r.field_results if 0 < f.score < 1.0) for r in results
    )
    overall = sum(r.score for r in results) / len(results) if results else 0.0
    return {
        "overall_score": round(overall, 4),
        "total_test_cases": len(results),
        "errored_cases": [r.test_case_id for r in results if r.error],
        "total_field_checks": total_checks,
        "passed_field_checks": passed_checks,
        "partial_field_checks": partial_checks,
        "failed_field_checks": total_checks - passed_checks - partial_checks,
        "score_by_test_case": {r.test_case_id: round(r.score, 4) for r in results},
    }


def _save_run(run: RunResult, output_dir: Path) -> None:
    filename = f"{run.model_config_id}_run{run.run_index:02d}_{run.timestamp}.json"
    path = output_dir / filename
    payload = {
        "run_index": run.run_index,
        "timestamp": run.timestamp,
        "model_config": asdict(run.model_config),
        "summary": run.summary,
        "test_case_results": [
            {
                "test_case_id": r.test_case_id,
                "description": r.description,
                "score": round(r.score, 4),
                "error": r.error,
                "duration_s": r.duration_s,
                "ocr_text": r.ocr_text,
                "structured_output": r.structured_output,
                "field_results": [
                    {
                        "field": f.field,
                        "expected": f.expected,
                        "actual": f.actual,
                        "match_type": f.match_type,
                        "passed": f.passed,
                        "score": f.score,
                        "weight": f.weight,
                        "notes": f.notes,
                    }
                    for f in r.field_results
                ],
            }
            for r in run.test_case_results
        ],
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    try:
        display = path.relative_to(Path.cwd())
    except ValueError:
        display = path
    print(f"\n  → {display}")


def _print_run_summary(summary: dict, config_id: str, run_idx: int) -> None:
    overall_pct = summary["overall_score"] * 100
    passed = summary["passed_field_checks"]
    partial = summary["partial_field_checks"]
    total = summary["total_field_checks"]
    print(f"\n  ┌─ Run {run_idx} — {config_id}")
    print(f"  │  Overall score  : {overall_pct:.1f}%")
    print(f"  │  Field checks   : {passed} passed, {partial} partial, "
          f"{total - passed - partial} failed  (of {total})")
    for tc_id, sc in summary["score_by_test_case"].items():
        bar = "█" * int(sc * 20)
        print(f"  │    {tc_id:<40} {sc * 100:5.1f}%  {bar}")
    if summary["errored_cases"]:
        print(f"  │  ERRORS: {summary['errored_cases']}")
    print("  └" + "─" * 54)


# ═══════════════════════════════════════════════════════════════════════════════
# Entry point
# ═══════════════════════════════════════════════════════════════════════════════

def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Pipeline accuracy evaluation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--runs", type=int, default=1,
                   help="Number of runs per model config (default 1)")
    p.add_argument("--model", metavar="ID",
                   help="Run only the model config with this ID")
    p.add_argument("--test", metavar="ID",
                   help="Run only the test case with this ID")
    p.add_argument("--output", default=str(RESULTS_DIR), metavar="DIR",
                   help=f"Output directory for JSON results (default: {RESULTS_DIR})")
    return p.parse_args()


async def _main() -> None:
    args = _parse_args()

    configs = [mc for mc in MODEL_CONFIGS if not args.model or mc.id == args.model]
    cases = [tc for tc in TEST_CASES if not args.test or tc.id == args.test]

    if not configs:
        sys.exit(f"No model config matches '{args.model}'. "
                 f"Available: {[mc.id for mc in MODEL_CONFIGS]}")
    if not cases:
        sys.exit(f"No test case matches '{args.test}'. "
                 f"Available: {[tc.id for tc in TEST_CASES]}")

    output_dir = Path(args.output)
    print(f"Evaluating {len(configs)} model config(s) × "
          f"{len(cases)} test case(s) × {args.runs} run(s)")
    print(f"Results  → {output_dir}/")

    await run_evaluation(configs, cases, args.runs, output_dir)


if __name__ == "__main__":
    asyncio.run(_main())
