import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Set before settings.py loads; load_dotenv never overrides these, so tests cannot touch real data or a real key.
_tmp = Path(tempfile.mkdtemp(prefix="docdabba-test-"))
os.environ.update(
    DATABASE_URL=f"sqlite:///{(_tmp / 'test.db').as_posix()}",
    OPENAI_API_KEY="test-key-not-real",
    OPENAI_MODEL="gpt-4o",
    OPENAI_FALLBACK_MODEL="",
    ADMIN_PIN="482913",
    ADMIN_SESSION_SECRET="test-secret",
    WHATSAPP_NUMBER="919000000000",
    UPI_ID="docdabba@testbank",
    UPI_NAME="DocDabba",
    SITE_URL="http://localhost:3000",
    CORS_ORIGINS="http://localhost:3000",
)

import pytest  # noqa: E402

from schemas import Medication, PrescriptionExtraction  # noqa: E402


def make_extraction(**changes) -> PrescriptionExtraction:
    base = dict(
        document_type="prescription",
        primary_condition="typhoid",
        diagnosis_as_written=None,
        age_band="adult",
        fever_status="recovering",
        medications=[],
        comorbidities=[],
        lab_flags=[],
        doctor_diet_notes=None,
        legibility_score=0.95,
        uncertainty_notes=[],
    )
    base.update(changes)
    return PrescriptionExtraction(**base)


def med(name: str, cls: str = "other") -> Medication:
    return Medication(brand_or_generic=name, drug_class_guess=cls)


@pytest.fixture
def extraction():
    return make_extraction
