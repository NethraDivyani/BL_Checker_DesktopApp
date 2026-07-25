import json
import re

import httpx

from .config import settings
from .schemas import DocInput

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"

SCHEMA_PROMPT = """You are extracting structured shipping-document data. \
Read the provided document and return ONLY a single JSON object (no markdown \
fences, no commentary) matching exactly this shape, using null for anything \
not present or not applicable:

{
  "document_type": string,
  "bl_number": string|null,
  "shipper": string|null,
  "consignee": string|null,
  "notify_party": string|null,
  "vessel_name": string|null,
  "voyage_number": string|null,
  "port_of_loading": string|null,
  "port_of_discharge": string|null,
  "place_of_receipt": string|null,
  "place_of_delivery": string|null,
  "freight_terms": string|null,
  "incoterm": string|null,
  "description_of_goods": string|null,
  "total_packages": number|null,
  "package_type": string|null,
  "total_gross_weight_kg": number|null,
  "total_net_weight_kg": number|null,
  "total_cbm": number|null,
  "invoice_number": string|null,
  "invoice_value": number|null,
  "invoice_currency": string|null,
  "issue_date": string|null,
  "containers": [ {"container_no": string, "seal_no": string|null, "size_type": string|null, "gross_weight_kg": number|null, "package_count": number|null} ]
}

Normalize container numbers to uppercase with no spaces. Convert weights to kg. \
Keep the JSON compact. Return an empty containers array if none listed."""


class ExtractionError(Exception):
    pass


async def extract_document(doc: DocInput) -> dict:
    content = []

    if doc.file_base64:
        media_type = doc.file_media_type or "image/png"
        if media_type == "application/pdf":
            content.append({
                "type": "document",
                "source": {"type": "base64", "media_type": media_type, "data": doc.file_base64},
            })
        else:
            content.append({
                "type": "image",
                "source": {"type": "base64", "media_type": media_type, "data": doc.file_base64},
            })

    content.append({
        "type": "text",
        "text": doc.text.strip() if (doc.text and doc.text.strip()) else "Extract fields from the attached document.",
    })

    if not settings.ANTHROPIC_API_KEY:
        raise ExtractionError("ANTHROPIC_API_KEY is not configured on the server.")

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            ANTHROPIC_URL,
            headers={
                "x-api-key": settings.ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": settings.ANTHROPIC_MODEL,
                "max_tokens": 1500,
                "system": SCHEMA_PROMPT,
                "messages": [{"role": "user", "content": content}],
            },
        )

    if resp.status_code != 200:
        raise ExtractionError(f"Anthropic API error {resp.status_code}: {resp.text[:300]}")

    data = resp.json()
    text_block = next((b for b in data.get("content", []) if b.get("type") == "text"), None)
    if not text_block:
        raise ExtractionError("No extraction text returned from the model.")

    raw = text_block["text"].strip()
    raw = re.sub(r"^```json", "", raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r"^```", "", raw).strip()
    raw = re.sub(r"```$", "", raw).strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ExtractionError(f"Could not parse extraction JSON: {e}")
