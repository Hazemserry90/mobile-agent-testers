"""Pillow-based screenshot annotator for marking visual and UX defects."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .models import BoundingBox, Severity

SEVERITY_COLORS: dict[Severity, tuple[int, int, int]] = {
    Severity.BLOCKER: (239, 68, 68),
    Severity.MAJOR: (245, 158, 11),
    Severity.MINOR: (59, 130, 246),
}


def annotate_finding_screenshot(
    *,
    source_path: Path,
    output_path: Path,
    severity: Severity,
    label: str,
    bbox: BoundingBox | None = None,
) -> Path:
    """Draw a severity-colored bounding box and callout banner onto a copy of the screenshot."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source_path).convert("RGBA") as base:
        overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        w, h = base.size
        color = SEVERITY_COLORS.get(severity, (239, 68, 68))

        box = bbox or BoundingBox(0.06, 0.28, 0.88, 0.22, normalized=True)
        x1, y1, x2, y2 = box.to_pixels(w, h)

        # Semi-transparent fill + crisp border
        draw.rectangle([x1, y1, x2, y2], fill=(*color, 44), outline=(*color, 255), width=4)

        # Label pill above (or inside top of) the box
        font = ImageFont.load_default()
        short_label = label[:58] + ("..." if len(label) > 58 else "")
        text_bbox = draw.textbbox((0, 0), short_label, font=font)
        tw = text_bbox[2] - text_bbox[0]
        th = text_bbox[3] - text_bbox[1]
        pill_x1 = max(4, min(x1, w - tw - 16))
        pill_y1 = max(4, y1 - th - 12)
        pill_x2 = min(w - 4, pill_x1 + tw + 12)
        pill_y2 = pill_y1 + th + 8
        draw.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=5, fill=(*color, 240))
        draw.text((pill_x1 + 6, pill_y1 + 4), short_label, fill=(255, 255, 255, 255), font=font)

        combined = Image.alpha_composite(base, overlay).convert("RGB")
        combined.save(output_path, format="PNG")
    return output_path
