"""Schema-constrained invoice extraction plus source-evidence checks for Case 05."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from .gemini import GeminiGateway


class Invoice(BaseModel):
    """Validated invoice fields expected from model-generated JSON."""

    name: str = Field(min_length=1, description="The billed customer or company name")
    date: date
    amount: Decimal = Field(gt=0)
    currency: str = Field(default="USD", pattern=r"^[A-Z]{3}$")

    @field_validator("name")
    @classmethod
    def reject_placeholders(cls, value: str) -> str:
        """Normalize the customer name and reject unsupported placeholders."""
        if value.strip().lower() in {"unknown", "n/a", "none"}:
            raise ValueError("name must be supported by the source text")
        return value.strip()


def extract_invoice(text: str, gateway: GeminiGateway) -> tuple[Invoice, object]:
    """Request schema-constrained JSON and validate it again as an ``Invoice``.

    The provider result is retained so callers can inspect trace metadata. Pydantic
    validation errors intentionally propagate to the caller.
    """
    prompt = (
        "Extract the invoice facts. Do not infer missing values. "
        "Use a three-letter ISO currency code. Source text:\n\n" + text
    )
    result = gateway.generate(prompt, response_schema=Invoice)
    return Invoice.model_validate_json(result.text), result


def evidence_warnings(invoice: Invoice, source: str) -> list[str]:
    """Flag extracted name or amount values absent from the source text."""
    normalized = source.casefold().replace(",", "")
    warnings: list[str] = []
    if invoice.name.casefold() not in normalized:
        warnings.append("Extracted name does not appear verbatim in the source.")
    amount_variants = {str(invoice.amount), f"{invoice.amount:.2f}"}
    if not any(value in normalized for value in amount_variants):
        warnings.append("Extracted amount does not appear verbatim in the source.")
    return warnings
