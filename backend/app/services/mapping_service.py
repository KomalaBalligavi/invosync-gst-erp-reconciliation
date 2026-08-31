"""Gemini-First AI Column Mapping Service for InvoSync.

Google Gemini API is the REQUIRED intelligence layer for column identification and schema mapping.
No deterministic or heuristic fallback is permitted.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from app.config import settings
from app.models.canonical import SourceType
from app.models.mapping import (
    CanonicalField,
    FieldMappingDetail,
    FileSchemaMapping,
)
from app.services.exceptions import GeminiServiceError

logger = logging.getLogger(__name__)


class MappingService:
    """Service providing Gemini-driven AI column mapping."""

    @classmethod
    def generate_ai_mappings(
        cls,
        columns: List[str],
        sample_rows: List[Dict[str, Any]],
        source_type: SourceType,
        file_name: str,
        total_rows: int
    ) -> FileSchemaMapping:
        """Invokes Google Gemini to propose column mappings.
        
        Requires GEMINI_API_KEY. Stops and raises GeminiServiceError if unavailable or on failure.
        """
        if not settings.GEMINI_API_KEY:
            logger.error("Gemini API key is not configured for AI column mapping.")
            raise GeminiServiceError(
                "Google Gemini API is required for AI column mapping. Please configure a valid GEMINI_API_KEY in your environment."
            )

        logger.info(f"Initiating Gemini AI column mapping for {source_type.value} ({len(columns)} columns).")

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            canonical_fields_list = [f.value for f in CanonicalField]

            # Prepare non-sensitive sanitized preview samples
            sanitized_samples = []
            for row in sample_rows[:3]:
                sanitized_row = {}
                for col in columns:
                    val = row.get(col)
                    # Include string representation for schema inference
                    sanitized_row[col] = str(val) if val is not None else None
                sanitized_samples.append(sanitized_row)

            prompt = f"""
You are an expert financial and tax data schema mapping agent for Indian GST Portal and ERP invoice records.
Analyze the source column headers and sample data from the {source_type.value} export file and map each source column
to the most appropriate canonical target field from this allowed list:
{json.dumps(canonical_fields_list)}

If a column does not correspond to any canonical field, set target_field to null.

Source File: {file_name}
Source Columns: {json.dumps(columns)}
Sample Rows:
{json.dumps(sanitized_samples, indent=2)}

Return ONLY a valid JSON object matching this schema:
{{
  "mappings": [
    {{
      "source_column": "Column Name",
      "target_field": "canonical_field" or null,
      "confidence": 0.95,
      "rationale": "Reason for mapping decision"
    }}
  ]
}}
"""

            system_instruction = (
                "You are an expert financial and tax data schema mapping agent for Indian GST Portal and ERP invoice records. "
                "Analyze the source column headers and sample data from the export file and map each source column to the most "
                "appropriate canonical target field. Return ONLY a valid JSON object matching the requested schema."
            )

            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )

            if not response or not response.text:
                raise GeminiServiceError("Empty response received from Gemini API during column mapping.")

            result_json = json.loads(response.text)
            ai_mappings_list = result_json.get("mappings", [])

            ai_map_dict: Dict[str, tuple] = {}
            for item in ai_mappings_list:
                src = item.get("source_column")
                tgt = item.get("target_field")
                conf = float(item.get("confidence", 0.9))
                if src and (tgt is None or tgt in canonical_fields_list):
                    canonical_val = CanonicalField(tgt) if tgt else None
                    ai_map_dict[src] = (canonical_val, conf)

            mappings: List[FieldMappingDetail] = []
            assigned_targets = set()

            for col in columns:
                samples = [str(row.get(col, "")) for row in sample_rows[:3] if row.get(col) is not None]
                if col in ai_map_dict:
                    target, conf = ai_map_dict[col]
                    # Prevent duplicate target assignment
                    if target and target in assigned_targets:
                        target = None
                    elif target:
                        assigned_targets.add(target)

                    mappings.append(
                        FieldMappingDetail(
                            source_column=col,
                            target_field=target,
                            confidence_score=conf,
                            sample_values=samples,
                            mapping_source="AI"
                        )
                    )
                else:
                    mappings.append(
                        FieldMappingDetail(
                            source_column=col,
                            target_field=None,
                            confidence_score=0.0,
                            sample_values=samples,
                            mapping_source="AI"
                        )
                    )

            logger.info(f"Gemini AI successfully mapped {len(mappings)} columns for {source_type.value}.")

            return FileSchemaMapping(
                source_type=source_type.value,
                file_name=file_name,
                total_rows=total_rows,
                columns=columns,
                mappings=mappings,
                is_confirmed=False
            )

        except GeminiServiceError:
            raise
        except Exception as e:
            logger.error(f"Gemini AI column mapping execution failed: {type(e).__name__}")
            raise GeminiServiceError(f"Gemini AI column mapping failed: {str(e)}")
