"""Reconciliation configuration and matching rule schemas."""

from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class MatchingTolerances(BaseModel):
    """User-configurable numerical and string tolerances for matching."""
    amount_tolerance: Decimal = Field(
        default=Decimal("1.00"),
        ge=Decimal("0.00"),
        description="Allowable difference in total invoice value to absorb rounding (in INR ₹)"
    )
    date_tolerance_days: int = Field(
        default=3,
        ge=0,
        description="Allowable variance in invoice date in calendar days (±N days)"
    )
    fuzzy_similarity_threshold: float = Field(
        default=90.0,
        ge=50.0,
        le=100.0,
        description="Minimum RapidFuzz string similarity percentage for invoice numbers"
    )
    enable_tax_head_swap_partial: bool = Field(
        default=True,
        description="Allow IGST vs CGST+SGST differences with matching total to classify as Partial Match"
    )


class AIInstructions(BaseModel):
    """User-provided AI instructions to drive matching logic."""
    instructions_text: Optional[str] = Field(
        default=None,
        description="Natural-language or structured instructions to guide AI matching decisions"
    )
    enable_ai_candidate_matching: bool = Field(
        default=True,
        description="Enable AI candidate matching pass for records that fail exact/fuzzy passes"
    )
    ai_confidence_cutoff: float = Field(
        default=0.75,
        ge=0.0,
        le=1.0,
        description="Minimum AI confidence score required to accept an AI-driven match"
    )


class ReconciliationConfig(BaseModel):
    """Complete configuration payload for a reconciliation run."""
    tolerances: MatchingTolerances = Field(default_factory=MatchingTolerances)
    ai_instructions: AIInstructions = Field(default_factory=AIInstructions)
