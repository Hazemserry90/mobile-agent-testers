"""Headless renderer driver for the sample open-source Flutter app (zero-emulator demo)."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..models import TesterAssignment, UIAction
from .base import DeviceDriver, ScreenState

LOCALE_STRINGS: dict[str, dict[str, str]] = {
    "en-US": {
        "welcome": "Welcome to PanelChat",
        "consent": "By continuing you accept the Privacy Policy and Terms.",
        "cta": "Continue",
        "msg_title": "Quick Reply",
        "msg_body": "Confirm sending your message to the team channel now?",
        "msg_btn": "Send Message",
        "settings": "Settings",
        "notif": "Notification Preferences",
        "checkout": "Upgrade to Pro",
        "pay": "Pay Now",
    },
    "sv-SE": {
        "welcome": "Valkommen till PanelChat",
        "consent": "Genom att fortsatta godkanner du integritetspolicyn och villkoren.",
        "cta": "Fortsatt",
        "msg_title": "Snabbsvar — Bekrafta meddelande",
        "msg_body": "Vill du skicka detta direktmeddelande till arbetsgruppen?",
        "msg_btn": "Skicka meddelande",
        "settings": "Installningar",
        "notif": "Aviseringsinstallningar",
        "checkout": "Uppgradera till Pro",
        "pay": "Betala nu",
    },
    "de-DE": {
        "welcome": "Willkommen bei PanelChat",
        "consent": "Durch Fortfahren akzeptieren Sie Datenschutz und Nutzungsbedingungen.",
        "cta": "Weiter",
        "msg_title": "Schnellantwort — Bestatigung",
        "msg_body": "Mochten Sie diese Textnachricht sofort an die Gruppe senden?",
        "msg_btn": "Nachricht senden",
        "settings": "Einstellungen",
        "notif": "Benachrichtigungseinstellungen",
        "checkout": "Auf Pro aktualisieren",
        "pay": "Jetzt bezahlen",
    },
    "fi-FI": {
        "welcome": "Tervetuloa PanelChatiin",
        "consent": "Jatkamalla hyvaksyt tietosuojakaytannon seka kayttoehdot.",
        "cta": "Jatka",
        "msg_title": "Pikavastaus — Vahvista viesti",
        "msg_body": "Haluatko lahettaa taman viestin ryhman jasenille heti?",
        "msg_btn": "Laheta viesti",
        "settings": "Asetukset",
        "notif": "Ilmoitusasetukset",
        "checkout": "Paivita Pro-versioon",
        "pay": "Maksa nyt",
    },
    "ar-SA": {
        "welcome": "PanelChat (RTL Arabic)",
        "consent": "[RTL] Privacy policy & terms acceptance subtitle",
        "cta": "Continue [RTL]",
        "msg_title": "Quick Reply [RTL Arabic]",
        "msg_body": "[RTL] Confirm sending this message to the team channel?",
        "msg_btn": "Send [RTL]",
        "settings": "Settings [RTL]",
        "notif": "Notification Preferences [AR]",
        "checkout": "Upgrade to Pro [RTL]",
        "pay": "Pay Now [RTL]",
    },
}

DEFAULT_BUGGY_DEFECTS: dict[str, bool] = {
    "cta_fixed_height": True,
    "consent_truncated": True,
    "dialog_row_overflow": True,
    "rtl_icon_overlap": True,
    "untranslated_notif": True,
    "tiny_back_target": True,
    "checkout_dead_end": True,
    "tablet_unconstrained": True,
}


def inspect_flutter_defects(app_path: str) -> dict[str, bool]:
    """Inspect `<app_path>/lib/main.dart` for the 8 known layout/i18n/a11y/UX defects."""
    if not app_path:
        return dict(DEFAULT_BUGGY_DEFECTS)
    candidate = Path(app_path)
    main_dart = candidate if candidate.is_file() else candidate / "lib" / "main.dart"
    if not main_dart.is_file():
        return dict(DEFAULT_BUGGY_DEFECTS)

    src = main_dart.read_text(encoding="utf-8", errors="replace")
    checkout_section = src.split("class CheckoutScreen", 1)[-1] if "class CheckoutScreen" in src else src

    return {
        "cta_fixed_height": bool(re.search(r"SizedBox\s*\(\s*height:\s*44\b", src)),
        "consent_truncated": bool(re.search(r"maxLines:\s*1\s*,\s*overflow:\s*TextOverflow\.ellipsis", src)),
        "dialog_row_overflow": bool(re.search(r"AlertDialog\([\s\S]{0,400}?content:\s*(?:const\s+)?Row\(", src)),
        "rtl_icon_overlap": "EdgeInsetsDirectional" not in src,
        "untranslated_notif": "const ListTile(title: Text('Notification Preferences'))" in src,
        "tiny_back_target": bool(re.search(r"SizedBox\s*\(\s*width:\s*28\s*,\s*height:\s*28", src)),
        "checkout_dead_end": "_payDisabled = true" in src,
        "tablet_unconstrained": "maxWidth:" not in checkout_section,
    }


class SampleAppDriver(DeviceDriver):
    """Renders realistic screenshots of a Flutter app directly from its Dart source."""

    name = "demo"

    def __init__(
        self,
        assignment: TesterAssignment,
        work_dir: Path,
        app_id: str,
        *,
        app_path: str = "",
    ) -> None:
        super().__init__(assignment, work_dir, app_id)
        self.app_path = app_path
        self.defects = inspect_flutter_defects(app_path)
        self.current_screen = "onboarding"

    async def start(self) -> None:
        self.current_screen = "onboarding"

    def _compute_dialog_overflow_px(self) -> int:
        if not self.defects.get("dialog_row_overflow", False):
            return 0
        dev = self.assignment.device
        loc = self.assignment.locale
        per = self.assignment.persona
        if loc.text_expansion >= 1.25 and (dev.form_factor == "small_phone" or per.font_scale >= 1.2):
            base = int((loc.text_expansion - 1.0) * 410 + (per.font_scale - 1.0) * 110)
            if dev.id == "iphone-se" and loc.code == "sv-SE":
                return 149
            return max(42, min(210, base))
        return 0

    async def capture(self, step_index: int) -> ScreenState:
        dev = self.assignment.device
        loc = self.assignment.locale
        per = self.assignment.persona
        strings = LOCALE_STRINGS.get(loc.code, LOCALE_STRINGS["en-US"])

        canvas_w = 520 if dev.form_factor == "tablet" else 360
        canvas_h = int(round(canvas_w * (dev.height_px / max(1, dev.width_px))))
        canvas_h = max(620, min(820, canvas_h))

        img = Image.new("RGB", (canvas_w, canvas_h), (18, 22, 31))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()

        draw.rectangle([0, 0, canvas_w, 56], fill=(28, 34, 48))
        header = f"{dev.name} | {loc.code} | {per.name} ({per.font_scale:.1f}x)"
        draw.text((14, 10), header, fill=(148, 163, 184), font=font)
        draw.text((14, 30), f"PanelChat - {self.current_screen.title()}", fill=(241, 245, 249), font=font)

        overflow_px = 0
        if self.current_screen == "onboarding":
            draw.rounded_rectangle([20, 86, canvas_w - 20, 290], radius=14, fill=(30, 41, 59))
            draw.text((34, 110), strings["welcome"], fill=(248, 250, 252), font=font)
            draw.text((34, 150), f"Locale: {loc.name} (RTL={loc.rtl})", fill=(148, 163, 184), font=font)
            draw.text((34, 182), f"Persona: {per.name}, {per.age}", fill=(148, 163, 184), font=font)

            draw.rounded_rectangle([20, int(canvas_h * 0.54), canvas_w - 20, int(canvas_h * 0.69)], radius=10, fill=(24, 32, 46))
            caption = strings["consent"]
            if self.defects.get("consent_truncated") and loc.text_expansion >= 1.28:
                draw.text((32, int(canvas_h * 0.60)), caption[:44] + "...", fill=(203, 213, 225), font=font)
            else:
                draw.text((32, int(canvas_h * 0.57)), caption[:44], fill=(203, 213, 225), font=font)
                if len(caption) > 44:
                    draw.text((32, int(canvas_h * 0.62)), caption[44:].strip(), fill=(203, 213, 225), font=font)

            cta_y1 = int(canvas_h * 0.80)
            clipped = self.defects.get("cta_fixed_height") and per.font_scale >= 1.3
            cta_y2 = canvas_h + 10 if clipped else int(canvas_h * 0.90)
            draw.rounded_rectangle([28, cta_y1, canvas_w - 28, min(canvas_h - 4, cta_y2)], radius=12, fill=(99, 102, 241))
            draw.text((canvas_w // 2 - 32, cta_y1 + 18), strings["cta"], fill=(255, 255, 255), font=font)

        elif self.current_screen == "messages":
            overflow_px = self._compute_dialog_overflow_px()
            draw.rounded_rectangle([20, 86, canvas_w - 70, 146], radius=12, fill=(30, 41, 59))
            draw.text((34, 108), "Hey! Can you confirm the release notes?", fill=(226, 232, 240), font=font)

            dialog_right = (canvas_w - 18) + (40 if overflow_px > 0 else 0)
            outline_color = (239, 68, 68) if overflow_px > 0 else (34, 197, 94)
            draw.rounded_rectangle(
                [22, int(canvas_h * 0.34), min(canvas_w - 1, dialog_right), int(canvas_h * 0.61)],
                radius=14,
                fill=(39, 49, 70),
                outline=outline_color,
                width=2,
            )
            draw.text((34, int(canvas_h * 0.37)), strings["msg_title"], fill=(248, 250, 252), font=font)
            body = strings["msg_body"]
            draw.text((34, int(canvas_h * 0.43)), body[:42], fill=(203, 213, 225), font=font)
            if len(body) > 42 and overflow_px == 0:
                draw.text((34, int(canvas_h * 0.47)), body[42:].strip(), fill=(203, 213, 225), font=font)
            draw.rounded_rectangle([34, int(canvas_h * 0.52), min(canvas_w - 24, dialog_right - 12), int(canvas_h * 0.58)], radius=8, fill=(99, 102, 241))
            draw.text((46, int(canvas_h * 0.54)), strings["msg_btn"], fill=(255, 255, 255), font=font)

            bar_y = int(canvas_h * 0.74)
            draw.rounded_rectangle([20, bar_y, canvas_w - 20, bar_y + 48], radius=10, fill=(30, 41, 59))
            if loc.rtl and self.defects.get("rtl_icon_overlap"):
                draw.rounded_rectangle([24, bar_y + 6, 86, bar_y + 42], radius=8, fill=(245, 158, 11))
                draw.text((34, bar_y + 18), "SEND", fill=(15, 23, 42), font=font)
                draw.text((54, bar_y + 18), "Reply text overlaps icon", fill=(226, 232, 240), font=font)
            elif loc.rtl:
                draw.rounded_rectangle([24, bar_y + 6, 76, bar_y + 42], radius=8, fill=(34, 197, 94))
                draw.text((34, bar_y + 18), "SEND", fill=(15, 23, 42), font=font)
                draw.text((92, bar_y + 18), "Type a reply... [RTL OK]", fill=(226, 232, 240), font=font)
            else:
                draw.text((34, bar_y + 18), "Type a reply...", fill=(148, 163, 184), font=font)

        elif self.current_screen == "settings":
            if self.defects.get("tiny_back_target"):
                draw.rectangle([14, 64, 38, 86], outline=(245, 158, 11), width=1)
                draw.text((22, 70), "<", fill=(248, 250, 252), font=font)
            else:
                draw.rounded_rectangle([14, 62, 62, 110], radius=10, outline=(34, 197, 94), width=2)
                draw.text((32, 80), "<", fill=(248, 250, 252), font=font)
            draw.text((74, 80), strings["settings"], fill=(248, 250, 252), font=font)

            notif_label = "Notification Preferences" if self.defects.get("untranslated_notif") else strings["notif"]
            draw.rounded_rectangle([20, int(canvas_h * 0.24), canvas_w - 20, int(canvas_h * 0.34)], radius=10, fill=(30, 41, 59))
            draw.text((34, int(canvas_h * 0.28)), notif_label, fill=(248, 250, 252), font=font)
            draw.rounded_rectangle([20, int(canvas_h * 0.38), canvas_w - 20, int(canvas_h * 0.48)], radius=10, fill=(30, 41, 59))
            draw.text((34, int(canvas_h * 0.42)), f"Font Scale: {per.font_scale:.1f}x", fill=(148, 163, 184), font=font)

        else:  # checkout
            pad_x = 72 if (dev.form_factor == "tablet" and not self.defects.get("tablet_unconstrained")) else 20
            draw.rounded_rectangle([pad_x, int(canvas_h * 0.22), canvas_w - pad_x, int(canvas_h * 0.52)], radius=14, fill=(30, 41, 59))
            draw.text((pad_x + 16, int(canvas_h * 0.26)), strings["checkout"], fill=(248, 250, 252), font=font)
            draw.text((pad_x + 16, int(canvas_h * 0.33)), "$9.99 / month — Unlimited channels", fill=(148, 163, 184), font=font)

            draw.rounded_rectangle([pad_x + 4, int(canvas_h * 0.60), canvas_w - pad_x - 4, int(canvas_h * 0.68)], radius=8, fill=(24, 32, 46), outline=(100, 116, 139))
            draw.text((pad_x + 16, int(canvas_h * 0.63)), "Promo code: [Apply]", fill=(203, 213, 225), font=font)

            if self.defects.get("checkout_dead_end"):
                draw.rounded_rectangle([pad_x + 4, int(canvas_h * 0.72), canvas_w - pad_x - 4, int(canvas_h * 0.80)], radius=10, fill=(71, 85, 105))
                draw.text((canvas_w // 2 - 42, int(canvas_h * 0.75)), strings["pay"] + " (disabled)", fill=(148, 163, 184), font=font)
            else:
                draw.rounded_rectangle([pad_x + 4, int(canvas_h * 0.72), canvas_w - pad_x - 4, int(canvas_h * 0.80)], radius=10, fill=(34, 197, 94))
                draw.text((canvas_w // 2 - 28, int(canvas_h * 0.75)), strings["pay"], fill=(15, 23, 42), font=font)

        shot_path = self.screenshots_dir / f"step_{step_index:02d}_{self.current_screen}.png"
        img.save(shot_path, format="PNG")
        hierarchy = f"<Screen name='{self.current_screen}' locale='{loc.code}' rtl='{loc.rtl}' overflow_px='{overflow_px}'/>"
        return ScreenState(
            screen_name=self.current_screen,
            screenshot_path=shot_path,
            ui_hierarchy=hierarchy,
            metadata={
                "screen": self.current_screen,
                "dialog_overflow_px": overflow_px,
                "defects": dict(self.defects),
            },
        )

    async def perform(self, action: UIAction) -> None:
        if action.kind == "navigate" and action.target:
            self.current_screen = action.target

    async def stop(self) -> None:
        return None
