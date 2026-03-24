import base64
import os
from pathlib import Path

from openai import OpenAI
from strands import tool

_DATA_DIR = Path(__file__).parent.parent.parent.parent / "data" / "satellite"

_ANALYSIS_PROMPT = """\
You are a remote sensing expert. Analyze this satellite image and estimate the \
Normalized Difference Vegetation Index (NDVI) for the visible area.

NDVI ranges from -1.0 to 1.0:
- -1.0 to 0.0: Water, snow, clouds, bare rock
- 0.0 to 0.2: Bare soil, sand, urban areas
- 0.2 to 0.4: Sparse vegetation, grassland, crops in early/late stage
- 0.4 to 0.6: Moderate vegetation, shrubs, maturing crops
- 0.6 to 0.8: Dense vegetation, healthy crops, forests
- 0.8 to 1.0: Very dense, lush vegetation

Respond ONLY with valid JSON (no markdown, no code fences):
{
  "ndvi_estimate": <float between -1.0 and 1.0>,
  "confidence": "<low|medium|high>",
  "vegetation_cover_pct": <int 0-100>,
  "dominant_land_types": ["<type1>", "<type2>"],
  "summary": "<1-2 sentence description of what you see>"
}"""


def _encode_image(path: Path) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _analyze(image_path: Path) -> dict:
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    b64 = _encode_image(image_path)

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": _ANALYSIS_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                    },
                ],
            }
        ],
        response_format={"type": "json_object"},
    )

    import json

    raw = response.choices[0].message.content or ""
    if raw:
        return json.loads(raw)
    return {"error": "Empty response from model"}


@tool
def analyze_satellite_image(image_id: str) -> dict:
    """Analyze a satellite image to estimate NDVI (Normalized Difference Vegetation Index).

    Examines the image visually and returns an approximate NDVI value, vegetation coverage,
    and land type classification. Available images are numbered 01 through 11.

    Args:
        image_id: The image identifier (e.g. "01", "05", "11"). Maps to files in data/satellite/.
    """
    image_path = _DATA_DIR / f"{image_id}.png"

    if not image_path.exists():
        available = sorted(p.stem for p in _DATA_DIR.glob("*.png"))
        return {
            "error": f"Image '{image_id}' not found.",
            "available_images": available,
        }

    result = _analyze(image_path)
    result["image_id"] = image_id
    return result
