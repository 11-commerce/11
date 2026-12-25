#!/usr/bin/env python3
"""
GSEB / NCERT Std 11 Commerce (Gujarati Medium) Curriculum Database Generator
----------------------------------------------------------------------------
Generates verified JavaScript (.js) curriculum files for all 10 Std 11 Commerce
subjects using the official `google-genai` SDK with live model auto-discovery,
automatic multi-model fallback, strict JSON/HTML validation, and atomic writes.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from google import genai
from google.genai import types

# ============================================================================
# 1. PATHS & GLOBAL CONFIGURATION
# ============================================================================

ROOT_DIR = Path(__file__).resolve().parent
TRACKER_PATH = ROOT_DIR / "system" / "progress_tracker.json"
OUTPUT_BASE_DIR = ROOT_DIR / "Std11_Commerce"

EXCLUDED_MODEL_KEYWORDS = (
    "audio",
    "video",
    "tts",
    "vision",
    "image",
    "imagen",
    "veo",
    "lyria",
    "embedding",
    "embed",
    "aqa",
    "learnlm",
    "gemma",
    "robotics",
    "computer-use",
    "live",
    "nano",
    "bison",
    "gecko",
    "gemini-1.0",
    "gemini-1.5",
)

SAFE_BACKUP_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
]

# ============================================================================
# 2. COMPLETE GSEB / NCERT STD 11 COMMERCE SYLLABUS DATABASE
# ============================================================================

SUBJECTS: List[Dict[str, Any]] = [
    {
        "id": "Account_Part1",
        "name_gu": "નામાનાં મૂળતત્ત્વો - ભાગ 1",
        "chapters": 11,
        "category": "practical_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "હિસાબી પદ્ધતિ અને તેના પારિભાષિક શબ્દો",
            2: "વ્યવહારોની દ્વિ-અસર અને ખાતાના પ્રકાર",
            3: "વસ્તુઓ અને સેવાઓ કર (GST) : પરિચય",
            4: "આમનોંધ",
            5: "હિસાબી સમીકરણ અને ધંધાના વ્યવહારો",
            6: "પેટાનોંધો",
            7: "રોકડમેળ અને તેના પ્રકારો",
            8: "ખાસ આમનોંધ",
            9: "ખાતાવહી - ખતવણી",
            10: "કાચું સરવૈયું",
            11: "બેંક સિલકમેળ",
        },
    },
    {
        "id": "Account_Part2",
        "name_gu": "નામાનાં મૂળતત્ત્વો - ભાગ 2",
        "chapters": 11,
        "category": "practical_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "ભૂલ સુધારણા",
            2: "ઘસારાના હિસાબો",
            3: "જોગવાઈઓ અને અનામતો",
            4: "હૂંડીઓ",
            5: "ધંધાકીય એકમના નાણાકીય પત્રકો",
            6: "હિસાબી પદ્ધતિની પ્રણાલિકાઓ, ધારણાઓ અને ખ્યાલો",
            7: "હિસાબી ધોરણો : ખ્યાલ અને ઉદ્દેશો",
            8: "દેશીનામા પદ્ધતિ : પરિચય",
            9: "બિનવેપારી સંસ્થાના હિસાબો",
            10: "અધૂરી માહિતી પરથી હિસાબો",
            11: "કમ્પ્યુટરાઇઝ્ડ હિસાબી પદ્ધતિ (હિસાબી પદ્ધતિમાં કમ્પ્યુટરનો ઉપયોગ)",
        },
    },
    {
        "id": "Statistics",
        "name_gu": "આંકડાશાસ્ત્ર",
        "chapters": 9,
        "category": "practical_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "માહિતીનું એકત્રીકરણ",
            2: "માહિતીનું નિરૂપણ",
            3: "મધ્યવર્તી સ્થિતિનાં માપ",
            4: "પ્રસારમાન",
            5: "આવૃત્તિ-વિતરણની વિષમતા",
            6: "ક્રમચય, સંચય અને દ્વિપદી વિસ્તરણ",
            7: "નિદર્શન પદ્ધતિઓ",
            8: "વિધેય",
            9: "ગુણોત્તર શ્રેણી",
        },
    },
    {
        "id": "Economics",
        "name_gu": "અર્થશાસ્ત્ર",
        "chapters": 11,
        "category": "theory_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "અર્થશાસ્ત્ર : વિષય-પ્રવેશ",
            2: "મૂળભૂત ખ્યાલો અને સંકલ્પનાઓ",
            3: "માંગ",
            4: "પુરવઠો",
            5: "આવક અને ખર્ચના ખ્યાલો",
            6: "બજાર",
            7: "ભારતીય અર્થતંત્ર",
            8: "આર્થિક સુધારાઓ",
            9: "રાષ્ટ્રીય આવક",
            10: "અંદાજપત્ર",
            11: "આર્થિક વિચારો",
        },
    },
    {
        "id": "BA_OCM",
        "name_gu": "વાણિજ્ય વ્યવસ્થા અને સંચાલન (B.A.)",
        "chapters": 11,
        "category": "theory_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "ધંધાનું સ્વરૂપ, હેતુ અને કાર્યક્ષેત્ર",
            2: "ધંધાકીય સેવાઓ - 1",
            3: "ધંધાકીય સેવાઓ - 2",
            4: "માહિતીસંચાર, ઇ-કોમર્સ અને આઉટસોર્સિંગ",
            5: "ધંધાકીય વ્યવસ્થાના સ્વરૂપો - 1",
            6: "ધંધાકીય વ્યવસ્થાના સ્વરૂપો - 2",
            7: "જાહેર ક્ષેત્ર, ખાનગી ક્ષેત્ર અને વૈશ્વિક સાહસો",
            8: "ધંધાકીય મૂડીનાં પ્રાપ્તિસ્થાનો",
            9: "આંતરિક વેપાર",
            10: "આંતરરાષ્ટ્રીય વેપાર",
            11: "ધંધાની સામાજિક જવાબદારી",
        },
    },
    {
        "id": "SPCC_CC",
        "name_gu": "વાણિજ્ય પત્રવ્યવહાર (S.P.C.C. - વિભાગ 1 CC)",
        "chapters": 8,
        "category": "letter_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "માહિતીસંચારનો અર્થ અને તેની પદ્ધતિઓ",
            2: "અસરકારક પત્રવ્યવહાર અને તેની જુદી જુદી શૈલીઓ",
            3: "વાણિજ્યિક પત્રનો બાહ્ય દેખાવ",
            4: "વાણિજ્યિક પત્રનું સ્વરૂપ",
            5: "પૂછપરછના પત્રો અને તેના પ્રત્યુત્તરો",
            6: "ઓર્ડર આપતા, અમલ કરતા અને રદ કરતા પત્રો",
            7: "દાવા, ફરિયાદ અને તેની પતાવટના પત્રો",
            8: "આર્થિક દરજ્જા અંગેની પૂછપરછ અને ઉઘરાણીના પત્રો",
        },
    },
    {
        "id": "SPCC_SP",
        "name_gu": "સેક્રેટરિયલ પ્રેક્ટિસ (S.P.C.C. - વિભાગ 2 SP)",
        "chapters": 7,
        "category": "theory_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "સેક્રેટરીનો અર્થ અને પ્રકારો",
            2: "કંપની સેક્રેટરી",
            3: "કંપનીની સ્થાપના વિધિ",
            4: "આવેદનપત્ર",
            5: "નિયમનપત્ર",
            6: "વિજ્ઞાપનપત્ર",
            7: "શેરમૂડી અને શેરના પ્રકારો",
        },
    },
    {
        "id": "Gujarati",
        "name_gu": "ગુજરાતી (પ્રથમ ભાષા)",
        "chapters": 24,
        "category": "language",
        "lang_type": "gu",
        "chapter_names": {
            1: "નાવિક વળતો બોલિયો",
            2: "પોસ્ટ ઓફિસ",
            3: "એમ ઉગાર્યો ચંદ્રહાસ",
            4: "અમૃતા",
            5: "છપ્પા અને ઉખાણાં",
            6: "સુંદરીની શોધ",
            7: "વનમાં ચાંદલિયો ઊગ્યો",
            8: "બૂરાઈના દ્વાર પરથી",
            9: "ચક્રવાકમિથુન",
            10: "જીભ",
            11: "સીમ અને ઘર",
            12: "પ્રસંગદીપ",
            13: "પરાજયની જીત",
            14: "વાત એક શાપની",
            15: "મારા ફળીના ઝાડવાં બે",
            16: "તપસ્વિની સારસ્વત",
            17: "ભજન કરે તે જીતે",
            18: "હુકમ, માલિક!",
            19: "કાળો કૂતરો",
            20: "સ્વાધ્યાય / ગદ્ય-પદ્ય કૃતિ 20 (અદ્યતન GSEB પાઠ્યપુસ્તક)",
            21: "સ્વાધ્યાય / ગદ્ય-પદ્ય કૃતિ 21 (અદ્યતન GSEB પાઠ્યપુસ્તક)",
            22: "સ્વાધ્યાય / ગદ્ય-પદ્ય કૃતિ 22 (અદ્યતન GSEB પાઠ્યપુસ્તક)",
            23: "સ્વાધ્યાય / ગદ્ય-પદ્ય કૃતિ 23 (અદ્યતન GSEB પાઠ્યપુસ્તક)",
            24: "સ્વાધ્યાય / ગદ્ય-પદ્ય કૃતિ 24 (અદ્યતન GSEB પાઠ્યપુસ્તક)",
        },
    },
    {
        "id": "English",
        "name_gu": "અંગ્રેજી (દ્વિતીય ભાષા - SL)",
        "chapters": 10,
        "category": "language",
        "lang_type": "en",
        "chapter_names": {
            1: "Unit 1: The Journey of My Life: From Earth to Everest & The Wild Saviour",
            2: "Unit 2: Autofab Technology & A Palanpur Youth Reinvents the Humble Watch",
            3: "Unit 3: Females for Forestry & Woodman, Spare That Tree",
            4: "Unit 4: Mind, Body, Medicine & Yog for Health",
            5: "Unit 5: Pepper, The Phantom Pet & No Men Are Foreign",
            6: "Unit 6: The Blue Cross & Suspect Identification",
            7: "Unit 7: How Does It Smell? & First Aid",
            8: "Unit 8: Getting Ready & Water: An Elixir of Life",
            9: "Unit 9: Water Conservation & Living Harmony",
            10: "Unit 10: Magnificence of Recycle & Nature Conservation",
        },
    },
    {
        "id": "Computer",
        "name_gu": "કમ્પ્યુટર પરિચય",
        "chapters": 14,
        "category": "theory_commerce",
        "lang_type": "gu",
        "chapter_names": {
            1: "મલ્ટિમીડિયાનો પરિચય",
            2: "એનિમેશન ટૂલ : સિનફિગ (Synfig)",
            3: "સિનફિગનો ઉપયોગ કરી એનિમેશન બનાવવું",
            4: "લેયરનો પરિચય",
            5: "સિનફિગમાં ચિત્રોનો ઉપયોગ",
            6: "ઉબન્ટુ લિનક્સના મૂળભૂત કમાન્ડ",
            7: "વિમ (Vim) એડિટર અને બેઝિક સ્ક્રિપ્ટિંગ",
            8: "એડવાન્સ સ્ક્રિપ્ટિંગ",
            9: "ડેટાબેઝ મેનેજમેન્ટ સિસ્ટમનો પરિચય",
            10: "ટેબલ સાથે કાર્ય",
            11: "ક્વેરીનો ઉપયોગ કરી માહિતી મેળવવી",
            12: "ફોર્મ અને રિપોર્ટ",
            13: "પ્રવર્તમાન પ્રવાહો અને ટેક્નોલોજી",
            14: "આધુનિક ડિજિટલ ટેક્નોલોજી, ક્લાઉડ કમ્પ્યુટિંગ અને સાયબર સુરક્ષા",
        },
    },
]

# ============================================================================
# 3. QUESTION TYPES DEFINITION BY CATEGORY
# ============================================================================

COMMON_QUESTION_TYPES: List[Dict[str, Any]] = [
    {
        "id": "MCQ",
        "title": "બહુવિકલ્પ પ્રશ્નો (MCQ)",
        "marks": 1,
        "target_min": 40,
        "target_max": 45,
        "min_accept": 30,
        "format": "array_mcq",
    },
    {
        "id": "Jodaka",
        "title": "યોગ્ય જોડકાં જોડો (Jodaka)",
        "marks": 2,
        "target_min": 15,
        "target_max": 15,
        "min_accept": 10,
        "format": "array_jodaka",
    },
    {
        "id": "FillBlanks",
        "title": "ખાલી જગ્યા પૂરો (Fill in the Blanks)",
        "marks": 1,
        "target_min": 30,
        "target_max": 30,
        "min_accept": 20,
        "format": "qa_object",
    },
    {
        "id": "TrueFalse",
        "title": "ખરા ખોટા જણાવો (True / False)",
        "marks": 1,
        "target_min": 30,
        "target_max": 30,
        "min_accept": 20,
        "format": "qa_object",
    },
    {
        "id": "1_Mark",
        "title": "એક વાક્યમાં ઉત્તર (1 Mark)",
        "marks": 1,
        "target_min": 30,
        "target_max": 30,
        "min_accept": 20,
        "format": "qa_object",
    },
    {
        "id": "2_Marks",
        "title": "ટૂંક જવાબી પ્રશ્નો / નાના દાખલા (2 Marks)",
        "marks": 2,
        "target_min": 12,
        "target_max": 12,
        "min_accept": 8,
        "format": "qa_object",
    },
    {
        "id": "3_Marks",
        "title": "મુદ્દાસર પ્રશ્નો / મધ્યમ દાખલા (3 Marks)",
        "marks": 3,
        "target_min": 10,
        "target_max": 10,
        "min_accept": 7,
        "format": "qa_object",
    },
    {
        "id": "4_Marks",
        "title": "વિસ્તૃત પ્રશ્નો / મોટા દાખલા (4 Marks)",
        "marks": 4,
        "target_min": 8,
        "target_max": 8,
        "min_accept": 6,
        "format": "qa_object",
    },
]

CATEGORY_EXTRA_TYPES: Dict[str, List[Dict[str, Any]]] = {
    "practical_commerce": [
        {
            "id": "Practical_Sums",
            "title": "બોર્ડ લેવલના મોટા વ્યવહારિક દાખલા (6 થી 8/11 ગુણ)",
            "marks": 8,
            "target_min": 5,
            "target_max": 5,
            "min_accept": 4,
            "format": "qa_object",
        }
    ],
    "theory_commerce": [
        {
            "id": "5_Marks",
            "title": "નિબંધાત્મક / સવિસ્તર પ્રશ્નો (5 Marks)",
            "marks": 5,
            "target_min": 6,
            "target_max": 6,
            "min_accept": 5,
            "format": "qa_object",
        }
    ],
    "letter_commerce": [
        {
            "id": "Business_Letters",
            "title": "વાણિજ્યિક પત્રલેખન (Business Letters - 5 Marks)",
            "marks": 5,
            "target_min": 5,
            "target_max": 5,
            "min_accept": 4,
            "format": "qa_object",
        }
    ],
    "language": [
        {
            "id": "Grammar",
            "title": "સંપૂર્ણ વ્યાકરણ વિભાગ (Grammar with Rule Explanation)",
            "marks": 1,
            "target_min": 30,
            "target_max": 30,
            "min_accept": 20,
            "format": "qa_object",
        },
        {
            "id": "Writing",
            "title": "લેખન વિભાગ (Writing Section)",
            "marks": 5,
            "target_min": 5,
            "target_max": 5,
            "min_accept": 4,
            "format": "qa_object",
        },
    ],
}


def get_question_types_for_subject(subject: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Return ordered list of all question types applicable to a subject."""
    category = subject["category"]
    return COMMON_QUESTION_TYPES + CATEGORY_EXTRA_TYPES.get(category, [])
  # ============================================================================
# 4. PROGRESS TRACKER UTILITIES
# ============================================================================

def load_tracker() -> Dict[str, Any]:
    """Load progress tracker JSON or initialize a clean default state."""
    if not TRACKER_PATH.exists():
        TRACKER_PATH.parent.mkdir(parents=True, exist_ok=True)
        default_state: Dict[str, Any] = {
            "current_subject_index": 0,
            "current_type_index": 0,
            "current_chapter": 1,
            "status": "in_progress",
            "total_chapters_generated": 0,
            "last_completed_task": None,
            "last_model_used": None,
            "last_updated_utc": None,
        }
        save_tracker(default_state)
        return default_state

    with TRACKER_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_tracker(state: Dict[str, Any]) -> None:
    """Atomically save progress_tracker.json."""
    TRACKER_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = TRACKER_PATH.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp_path, TRACKER_PATH)


def advance_tracker(
    state: Dict[str, Any],
    subject: Dict[str, Any],
    qtype: Dict[str, Any],
    chapter: int,
    model_used: str,
) -> Dict[str, Any]:
    """Advance chapter -> question type -> subject cleanly after verified save."""
    subject_idx = int(state["current_subject_index"])
    type_idx = int(state["current_type_index"])
    all_types = get_question_types_for_subject(subject)

    next_chapter = chapter + 1
    next_type_idx = type_idx
    next_subject_idx = subject_idx
    new_status = "in_progress"

    if next_chapter > int(subject["chapters"]):
        next_chapter = 1
        next_type_idx += 1

    if next_type_idx >= len(all_types):
        next_type_idx = 0
        next_subject_idx += 1

    if next_subject_idx >= len(SUBJECTS):
        new_status = "completed"

    state["current_subject_index"] = next_subject_idx
    state["current_type_index"] = next_type_idx
    state["current_chapter"] = next_chapter
    state["status"] = new_status
    state["total_chapters_generated"] = int(state.get("total_chapters_generated", 0)) + 1
    state["last_completed_task"] = f"{subject['id']} | {qtype['id']} | Chapter {chapter}"
    state["last_model_used"] = model_used
    state["last_updated_utc"] = datetime.now(timezone.utc).isoformat()
    return state


# ============================================================================
# 5. LIVE AUTO-MODEL DISCOVERY & RANKING (FUTURE-PROOF)
# ============================================================================

def _parse_model_rank(model_name: str, prefer_pro: bool = False) -> Tuple[int, int, int, int, str]:
    """
    Score a Gemini model name for descending sort:
    (major_version, minor_version, stability_score, family_score, name)
    """
    lower = model_name.lower()

    version_match = re.search(r"gemini-(\d+)(?:\.(\d+))?", lower)
    if version_match:
        major = int(version_match.group(1))
        minor = int(version_match.group(2)) if version_match.group(2) else 0
    else:
        major, minor = 0, 0

    if any(tag in lower for tag in ("exp", "experimental", "alpha")):
        stability = 0
    elif any(tag in lower for tag in ("preview", "beta", "rc")):
        stability = 1
    else:
        stability = 2

    if "lite" in lower:
        family = 1
    elif "pro" in lower:
        family = 3 if prefer_pro else 2
    elif "flash" in lower:
        family = 2 if prefer_pro else 3
    else:
        family = 0

    return (major, minor, stability, family, lower)


def discover_ranked_models(client: genai.Client, prefer_pro: bool = False) -> List[str]:
    """
    Dynamically fetch live generateContent-capable Gemini models, filter out
    non-text/deprecated models, rank newest + stable + Flash/Pro first, and
    append safe backup fallbacks.
    """
    discovered: List[str] = []

    try:
        for model in client.models.list():
            raw_name = getattr(model, "name", "") or ""
            short_name = raw_name.replace("models/", "").strip()
            if not short_name:
                continue

            lower_name = short_name.lower()
            if not lower_name.startswith("gemini-"):
                continue

            if any(bad in lower_name for bad in EXCLUDED_MODEL_KEYWORDS):
                continue

            if lower_name in ("gemini-pro", "gemini-pro-vision"):
                continue

            supported = (
                getattr(model, "supported_actions", None)
                or getattr(model, "supported_generation_methods", None)
                or []
            )
            if supported and "generateContent" not in supported:
                continue

            discovered.append(short_name)

    except Exception as exc:
        print(f"[WARN] Live model listing failed ({exc}); using safe backup models.")

    unique_live = sorted(
        set(discovered),
        key=lambda m: _parse_model_rank(m, prefer_pro=prefer_pro),
        reverse=True,
    )

    ordered_models: List[str] = list(unique_live)
    for backup in SAFE_BACKUP_MODELS:
        if backup not in ordered_models:
            ordered_models.append(backup)

    print(f"[INFO] Ranked candidate models ({len(ordered_models)}): {ordered_models[:8]}")
    return ordered_models


def get_max_output_tokens(model_name: str) -> int:
    """Return safe maximum output tokens tailored to model generation."""
    lower = model_name.lower()
    if "gemini-2.0" in lower:
        return 8192
    return 32768


# ============================================================================
# 6. STRICT GSEB / NJ CLASSES PROMPT BUILDER
# ============================================================================

NJ_CARD_TEMPLATE = (
    "<div style='background-color:#f0f8ff; padding:16px; border-left:5px solid #0f766e; "
    "border-radius:8px; line-height:1.75;'>"
    " ... FULL ANSWER / TABLE / WORKING NOTES HERE ... "
    "<hr style='border:0; border-top:1px dashed #94a3b8; margin:12px 0;'>"
    "<p style='color:#d32f2f; font-weight:bold; margin:0;'>"
    "💡 નિતેશ સરની શોર્ટકટ ટ્રીક (NJ Classes): અહીં યાદ રાખવાની માસ્ટર ચાવી / સૂત્ર / ગોલ્ડન નિયમ લખવો..."
    "</p></div>"
)

HTML_TABLE_RULES = """
PERFECT RESPONSIVE HTML TABLE RULES (MANDATORY WHENEVER ANY TABLE, JOURNAL, LEDGER, CASH BOOK, TRIAL BALANCE, BRS, FINAL ACCOUNTS, DEPRECIATION, FREQUENCY/CALCULATION TABLE, OR DIFFERENCE TABLE IS NEEDED):
1. Wrap EVERY table inside:
   <div style='overflow-x:auto; margin:12px 0;'> ... </div>
2. Use ONLY SINGLE QUOTES ('...') inside all HTML attributes (NEVER double quotes inside HTML) so JSON stays 100% valid.
3. Exact Table Styling:
   - Table tag: <table style='width:100%; border-collapse:collapse; font-size:14px; background:#ffffff; border:1px solid #94a3b8;'>
   - Header row: <thead><tr style='background-color:#0f766e; color:#ffffff;'>
   - Header cell: <th style='border:1px solid #94a3b8; padding:8px; text-align:center;'>
   - Data cell: <td style='border:1px solid #cbd5e1; padding:8px;'>
   - Numeric / Amount cells MUST use: <td style='border:1px solid #cbd5e1; padding:8px; text-align:right; font-weight:500;'>
   - Total row: <tr style='background-color:#e6f4f1; font-weight:bold;'>
"""

ACCOUNTANCY_RULES = """
ACCOUNTANCY (નામાનાં મૂળતત્ત્વો) STRICT RULES:
- For Journal Entries (આમનોંધ): Exact columns -> તારીખ | વિગત | ખા.પા. | ઉધાર (₹) | જમા (₹).
  Include proper narration (બાબતજે: ...) under EVERY journal entry and a verified Total row where Total Debit EQUALS Total Credit (ઉધાર = જમા 100% સાચું).
- For T-Form Accounts / Ledger / Final Accounts (વેપાર ખાતું, નફા-નુકસાન ખાતું, પાકું સરવૈયું):
  Use proper side-by-side T-form columns (ઉધાર: વિગત | રકમ (₹) AND જમા: વિગત | રકમ (₹)) with balanced totals.
- Always include a clearly labeled section: <b>ગણતરી (Working Notes):</b> explaining every adjustment and calculation step-by-step.
- Double-check ALL addition, subtraction, GST %, interest, depreciation, and balance calculations so there are ZERO arithmetic errors.
"""

STATISTICS_RULES = """
STATISTICS (આંકડાશાસ્ત્ર) STRICT RULES:
- Always present the clean calculation HTML table FIRST (x, f, cf, fx, d, fd, fd², x-x̄, etc. as applicable).
- Immediately below the table, clearly show ALL 4 steps:
  1) <b>સૂત્ર (Formula):</b> Use clean HTML math symbols (Σ, x̄, √, ×, ÷, <sup>, <sub> — NEVER raw LaTeX like \\frac or $).
  2) <b>કિંમતો મૂકતાં (Substitution):</b> Substitute exact table values clearly.
  3) <b>ગણતરી (Step-by-Step Calculation):</b> Show EVERY arithmetic step without skipping.
  4) <b>અંતિમ જવાબ (Final Answer):</b> Highlight final value with unit in <b>bold</b>.
- Double-check EVERY single calculation so there are ZERO math errors.
"""

BUSINESS_LETTER_RULES = """
BUSINESS LETTER (વાણિજ્યિક પત્રલેખન - SPCC CC) STRICT RULES:
- Format the entire business letter inside a clean bordered letter box:
  <div style='border:2px solid #0f766e; padding:16px; background:#ffffff; border-radius:6px; margin:10px 0;'> ... </div>
- MUST follow official GSEB Std 11 SPCC layout in Gujarati:
  1. શીર્ષક (Letterhead: પેઢીનું નામ, સરનામું, ફોન, ઇ-મેઇલ, વેબસાઇટ - મધ્યમાં અથવા યોગ્ય ગોઠવણમાં)
  2. તારીખ (જમણી બાજુ)
  3. અંદરનું સરનામું (ડાબી બાજુ)
  4. વિષય (<b>વિષય: ...</b>)
  5. સંબોધન (શ્રીમાન / સાહેબશ્રી,)
  6. મુખ્ય ભાગ: 3 સ્પષ્ટ ફકરા (પ્રારંભિક ફકરો, મધ્ય મુખ્ય વિગત ફકરો, અંતિમ ફકરો)
  7. શુભેચ્છાદર્શક સમાપન (આપનો વિશ્વાસુ, સહી, હોદ્દો) અને જરૂરી હોય ત્યાં બિડાણ.
"""


def build_prompt(subject: Dict[str, Any], qtype: Dict[str, Any], chapter: int) -> Tuple[str, str]:
    """Build (system_instruction, user_prompt) tailored to exact subject, category, and question type."""
    subj_id = subject["id"]
    subj_gu = subject["name_gu"]
    lang_type = subject.get("lang_type", "gu")
    chapter_name = subject["chapter_names"].get(chapter, f"પ્રકરણ {chapter}")
    qtype_id = qtype["id"]
    target_min = qtype["target_min"]
    target_max = qtype["target_max"]
    target_str = f"{target_min}" if target_min == target_max else f"{target_min} થી {target_max}"

    if lang_type == "en":
        language_rule = (
            "SUBJECT LANGUAGE: GSEB Std 11 English (Second Language - SL) for Gujarati Medium students. "
            "Write questions, options, grammar explanations, and essays/emails/reports in clear, accurate Std 11 English, "
            "and add brief Gujarati meaning/hints in parentheses where helpful for Gujarati-medium learners. "
            "Keep the NJ Classes shortcut trick footer in Gujarati/Hinglish-free crisp Gujarati-English exam style."
        )
    else:
        language_rule = (
            "SUBJECT LANGUAGE: 100% pure, accurate, grammatical Gujarati (શુદ્ધ ગુજરાતી - GSEB/NCERT ધોરણ 11 કોમર્સ પાઠ્યપુસ્તક મુજબ). "
            "Include standard English commerce terms in parentheses where appropriate (e.g., મૂડી (Capital), માંગ (Demand))."
        )

    system_instruction = (
        "You are a Senior Gujarat Board (GSEB / NCERT) Std 11 Commerce Expert Teacher and NJ Classes Chief Curriculum Author. "
        "Your output MUST be strictly valid JSON matching the exact requested schema with ZERO syntax errors, ZERO markdown fences, "
        "and ZERO calculation mistakes. Every explanation must be deeply educational, exam-oriented, and 100% aligned with the "
        "updated GSEB/NCERT Std 11 Commerce textbook."
    )

    if qtype["format"] == "array_mcq":
        user_prompt = f"""
Generate {target_str} high-quality, exam-oriented MCQs for GSEB Std 11 Commerce:
- Subject: {subj_gu} ({subj_id})
- Chapter: {chapter} - {chapter_name}
- Question Type: MCQ (1 Mark each)
- {language_rule}

CRITICAL REQUIREMENTS:
1. Cover the ENTIRE Chapter {chapter} ({chapter_name}) thoroughly: definitions, textbook exercises, conceptual twists, board-level application questions, formulas/rules, and small numericals (for Account/Statistics).
2. Avoid repetitive questions. Every question must be unique and unambiguous.
3. Return ONLY a valid JSON Array (top-level list `[ ... ]`) with {target_min} to {target_max} objects.
4. EXACT JSON ITEM SCHEMA:
[
  {{
    "chapter": {chapter},
    "q": "અહીં સંપૂર્ણ અને સ્પષ્ટ પ્રશ્ન લખવો?",
    "options": ["વિકલ્પ 1", "વિકલ્પ 2", "વિકલ્પ 3", "વિકલ્પ 4"],
    "ans": 0
  }}
]
5. `chapter` MUST be integer {chapter}.
6. `options` MUST contain EXACTLY 4 distinct non-empty strings (do NOT prefix with A/B/C/D).
7. `ans` MUST be an integer: 0, 1, 2, or 3 corresponding to the 100% verified correct option index.
"""
        return system_instruction, user_prompt.strip()

    if qtype["format"] == "array_jodaka":
        user_prompt = f"""
Generate EXACTLY {target_min} high-quality GSEB Board style Match-the-Following (જોડકાં જોડો) questions:
- Subject: {subj_gu} ({subj_id})
- Chapter: {chapter} - {chapter_name}
- Question Type: Jodaka (2 Marks each)
- {language_rule}

CRITICAL REQUIREMENTS:
1. Each Jodaka item has 2 items in `colA` and 3 items in `colB` (including 1 logical distractor option), worth 2 Marks.
2. Cover diverse key concepts, terms, formulas, authors/thinkers, types, and rules from Chapter {chapter}.
3. Return ONLY a valid JSON Array (top-level list `[ ... ]`) with {target_min} objects.
4. EXACT JSON ITEM SCHEMA:
[
  {{
    "chapter": {chapter},
    "marks": 2,
    "q": "નીચેના જોડકાં યોગ્ય રીતે જોડો:",
    "colA": ["(1) વિગત 1", "(2) વિગત 2"],
    "colB": ["(a) જવાબ 1", "(b) જવાબ 2", "(c) વધારાનો વિકલ્પ"],
    "ans": "(1) - (b), (2) - (a)"
  }}
]
5. Verify that `ans` matches the exact labels in `colA` and `colB` with 100% accuracy.
"""
        return system_instruction, user_prompt.strip()

    type_specific_rules = ""
    if qtype_id == "FillBlanks":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Fill in the Blanks (ખાલી જગ્યા પૂરો - 1 Mark) questions.\n"
            "- Every question `q` MUST include a blank (`________`) AND 3 choices in brackets at the end, e.g., `(વિકલ્પ 1, વિકલ્પ 2, વિકલ્પ 3)`.\n"
            "- Inside `answer` (within the NJ Classes card): clearly state <b>સાચો જવાબ:</b> followed by a crisp 1-2 line conceptual explanation of WHY it is correct, then the mandatory NJ Classes shortcut trick."
        )
    elif qtype_id == "TrueFalse":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} True or False (ખરા ખોટા જણાવો - 1 Mark) questions (balanced mix of True and False statements).\n"
            "- Inside `answer` (within the NJ Classes card): clearly state <b>જવાબ: ખરું (True)</b> or <b>જવાબ: ખોટું (False)</b>, followed by <b>કારણ (Exact Reason):</b> explaining the exact textbook fact/rule, then the mandatory NJ Classes shortcut trick."
        )
    elif qtype_id == "1_Mark":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} One-Sentence / Very Short Answer (એક વાક્યમાં ઉત્તર - 1 Mark) questions.\n"
            "- Cover all important definitions, full forms, formulas, examples, and textbook VSA questions.\n"
            "- Inside `answer` (within the NJ Classes card): provide a crisp, complete textbook-accurate answer with key term bolded (`<b>...</b>`), plus the mandatory NJ Classes shortcut trick."
        )
    elif qtype_id == "2_Marks":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Short Answer / Small Practical Sum (2 Marks) questions.\n"
            "- DEPTH RULE (NO SHORTCUTS): Every theory answer MUST contain 3-4 clear bullet points (`<ul><li><b>કીવર્ડ:</b> સમજૂતી...</li></ul>`) with bold keywords and a concrete example.\n"
            "- For Accountancy / Statistics: include small calculation sums, journal entries, or formula-based problems with full step-by-step working and responsive HTML tables where needed."
        )
    elif qtype_id == "3_Marks":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Medium Answer / Medium Practical Sum (3 Marks) questions.\n"
            "- DEPTH RULE (NO SHORTCUTS): Every theory answer MUST include: (1) ટૂંકી પ્રસ્તાવના (Intro), (2) 5-6 detailed points (`<ul><li><b>હેડિંગ:</b> ઊંડાણપૂર્વક સમજૂતી...</li></ul>`), and (3) ઉપસંહાર (Conclusion).\n"
            "- For Economics/BA/SPCC: include difference tables (તફાવત) in responsive HTML tables where relevant.\n"
            "- For Accountancy/Statistics: include medium practical sums with complete HTML tables and step-by-step working."
        )
    elif qtype_id == "4_Marks":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Detailed Answer / Large Practical Sum (4 Marks) questions.\n"
            "- DEPTH RULE (250-350+ words per theory answer): MUST contain: (1) <b>પ્રસ્તાવના / અર્થ અને વ્યાખ્યા</b>, (2) 6-8 ઊંડાણપૂર્વક મુદ્દાઓ (`<ul><li><b>હેડિંગ:</b> સંપૂર્ણ સમજૂતી...</li></ul>`), (3) <b>ઉદાહરણ</b>, and (4) <b>ઉપસંહાર</b>.\n"
            "- For Accountancy/Statistics: include full 4-mark sums with complete responsive HTML tables, working notes, and zero calculation mistakes."
        )
    elif qtype_id == "5_Marks":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Essay-Type / Deep Comprehensive (નિબંધાત્મક / સવિસ્તર - 5 Marks) questions.\n"
            "- DEPTH RULE (300-400+ words per answer, NO SHORTCUTS): Every answer MUST contain:\n"
            "  (1) <b>પ્રસ્તાવના, અર્થ અને માન્ય વ્યાખ્યા</b>\n"
            "  (2) <b>6 થી 8 ઊંડાણપૂર્વક મુદ્દાઓ</b> (`<ul><li><b>મુદ્દાનું હેડિંગ:</b> વિગતવાર સમજૂતી...</li></ul>`)\n"
            "  (3) <b>અનુસૂચિ / તફાવત કોષ્ટક અથવા વ્યવહારિક ઉદાહરણ</b> (using responsive HTML table where applicable)\n"
            "  (4) <b>ઉપસંહાર</b>."
        )
    elif qtype_id == "Practical_Sums":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Board-Level Full Practical Sums (6 to 8/11 Marks) for Chapter {chapter} ({chapter_name}).\n"
            "- Every question `q` MUST state a complete, realistic GSEB textbook/board-level problem statement with clear dates, rupee amounts, adjustments, or data table.\n"
            "- Every `answer` MUST contain ultra-detailed step-by-step calculations, complete responsive HTML tables, Working Notes, and 100% verified arithmetic so a student understands 100% on the first read."
        )
    elif qtype_id == "Business_Letters":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Board-Level Business Letter questions (વાણિજ્યિક પત્રલેખન - 5 Marks) relevant to Chapter {chapter} ({chapter_name}).\n"
            f"{BUSINESS_LETTER_RULES}"
        )
        elif qtype_id == "Grammar":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Grammar (વ્યાકરણ) questions linked to Chapter {chapter} ({chapter_name}) and GSEB Std 11 syllabus.\n"
            "- Cover syllabus-aligned grammar topics (Gujarati: સંધિ, સમાસ, જોડણી, અલંકાર, છંદ, ક્રિયાવિશેષણ, કૃદંત, નિપાત, રૂઢિપ્રયોગ, કહેવત, વાક્યરૂપાંતર; English: Tenses, Active-Passive, Direct-Indirect, Functions, Transformation, Synthesis, Editing, Conjunctions, Prepositions).\n"
            "- Inside `answer`: give <b>સાચો જવાબ / Correct Answer</b> + <b>વ્યાકરણના નિયમની સ્પષ્ટ સમજૂતી (Rule Explanation)</b> + mandatory NJ Classes shortcut trick."
        )
    elif qtype_id == "Writing":
        type_specific_rules = (
            f"Generate EXACTLY {target_min} Board-Level Writing Section (લેખન વિભાગ - 5 Marks) tasks connected to Chapter {chapter} themes and GSEB Std 11 syllabus.\n"
            "- Gujarati: નિબંધ, વિચારવિસ્તાર, અહેવાલ લેખન, અરજી/પત્ર લેખન, સંક્ષેપીકરણ.\n"
            "- English: Email Writing, Report Writing, Speech Writing, Essay Writing, Information Transfer / Application.\n"
            "- Provide complete, model full-mark responses (250-350+ words with proper format boxes/headings) inside the NJ Classes card."
        )


    domain_rules = ""
    if subj_id in ("Account_Part1", "Account_Part2"):
        domain_rules = f"{HTML_TABLE_RULES}\n{ACCOUNTANCY_RULES}"
    elif subj_id == "Statistics":
        domain_rules = f"{HTML_TABLE_RULES}\n{STATISTICS_RULES}"
    elif subj_id in ("Economics", "BA_OCM", "SPCC_SP", "Computer"):
        domain_rules = HTML_TABLE_RULES
    elif subj_id == "SPCC_CC":
        domain_rules = f"{HTML_TABLE_RULES}\n{BUSINESS_LETTER_RULES}"

    user_prompt = f"""
Generate complete, exam-ready GSEB Std 11 Commerce curriculum content:
- Subject: {subj_gu} ({subj_id})
- Chapter: {chapter} - {chapter_name}
- Question Type: {qtype['title']} ({qtype_id}, {qtype['marks']} Marks)
- {language_rule}

TASK INSTRUCTIONS:
{type_specific_rules}

{domain_rules}

MANDATORY NJ CLASSES ANSWER CARD DESIGN (EVERY SINGLE `answer` IN `qa_list` MUST USE THIS EXACT OUTER CARD & SHORTCUT TRICK FOOTER):
{NJ_CARD_TEMPLATE}

CRITICAL HTML & JSON SAFETY RULES:
1. Inside ALL HTML attributes inside `answer`, use ONLY SINGLE QUOTES (`'...'`), NEVER double quotes (`"`).
2. Do NOT use raw unescaped line breaks inside JSON string values; keep each `answer` as clean valid HTML inside a JSON string.
3. Return ONLY a single valid JSON Object matching this EXACT schema:
{{
  "chapter": {chapter},
  "chapter_name": "{chapter_name}",
  "marks": {qtype['marks']},
  "qa_list": [
    {{
      "id": 1,
      "q": "અહીં સંપૂર્ણ પ્રશ્ન લખવો?",
      "answer": "<div style='background-color:#f0f8ff; padding:16px; border-left:5px solid #0f766e; border-radius:8px; line-height:1.75;'>...<hr style='border:0; border-top:1px dashed #94a3b8; margin:12px 0;'><p style='color:#d32f2f; font-weight:bold; margin:0;'>💡 નિતેશ સરની શોર્ટકટ ટ્રીક (NJ Classes): ...</p></div>"
    }}
  ]
}}
"""
    return system_instruction, user_prompt.strip()
    # ============================================================================
# 7. STRICT JSON EXTRACTION & VALIDATION
# ============================================================================

def extract_json_payload(raw_text: str) -> Any:
    """Safely extract and parse JSON from model response."""
    if not raw_text or not raw_text.strip():
        raise ValueError("Empty response text from model.")

    cleaned = raw_text.strip()

    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        first_brace = cleaned.find("{")
        first_bracket = cleaned.find("[")
        starts = [idx for idx in (first_brace, first_bracket) if idx != -1]
        if not starts:
            raise
        start_idx = min(starts)
        open_char = cleaned[start_idx]
        close_char = "}" if open_char == "{" else "]"
        end_idx = cleaned.rfind(close_char)
        if end_idx == -1 or end_idx <= start_idx:
            raise
        return json.loads(cleaned[start_idx : end_idx + 1])


def _enforce_nj_card(answer_html: str) -> str:
    """Ensure answer HTML uses the exact NJ Classes card design without altering verified content."""
    ans = answer_html.strip()
    has_card = "border-left:5px solid #0f766e" in ans and ans.startswith("<div")
    has_trick = ("NJ Classes" in ans) or ("નિતેશ સરની શોર્ટકટ ટ્રીક" in ans)

    if not has_trick:
        raise ValueError("Answer missing mandatory NJ Classes shortcut trick.")

    if not has_card:
        ans = (
            "<div style='background-color:#f0f8ff; padding:16px; border-left:5px solid #0f766e; "
            f"border-radius:8px; line-height:1.75;'>{ans}</div>"
        )
    return ans


def validate_and_normalize(
    parsed: Any,
    subject: Dict[str, Any],
    qtype: Dict[str, Any],
    chapter: int,
) -> Any:
    """
    Validate every field strictly according to question format.
    Raises ValueError on any structural, count, or quality violation so the
    caller automatically falls back to the next live Gemini model.
    """
    fmt = qtype["format"]
    min_accept = int(qtype["min_accept"])
    chapter_name = subject["chapter_names"].get(chapter, f"પ્રકરણ {chapter}")

    if fmt == "array_mcq":
        items = parsed
        if isinstance(parsed, dict):
            for key in ("mcqs", "items", "questions", "data"):
                if isinstance(parsed.get(key), list):
                    items = parsed[key]
                    break
        if not isinstance(items, list):
            raise ValueError("MCQ response is not a JSON array.")

        valid_items: List[Dict[str, Any]] = []
        seen_questions = set()

        for idx, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                raise ValueError(f"MCQ item #{idx} is not an object.")
            q_text = str(item.get("q", "")).strip()
            options = item.get("options")
            ans = item.get("ans")

            if not q_text:
                raise ValueError(f"MCQ item #{idx} has empty question.")
            if not isinstance(options, list) or len(options) != 4:
                raise ValueError(f"MCQ item #{idx} does not have exactly 4 options.")
            clean_options = [str(opt).strip() for opt in options]
            if any(not opt for opt in clean_options):
                raise ValueError(f"MCQ item #{idx} contains an empty option.")
            if isinstance(ans, bool) or not isinstance(ans, int) or ans not in (0, 1, 2, 3):
                raise ValueError(f"MCQ item #{idx} has invalid ans index: {ans!r}")

            norm_q = q_text.lower()
            if norm_q in seen_questions:
                continue
            seen_questions.add(norm_q)

            valid_items.append(
                {
                    "chapter": chapter,
                    "q": q_text,
                    "options": clean_options,
                    "ans": ans,
                }
            )

        if len(valid_items) < min_accept:
            raise ValueError(f"MCQ count too low: got {len(valid_items)}, need at least {min_accept}.")
        return valid_items

    if fmt == "array_jodaka":
        items = parsed
        if isinstance(parsed, dict):
            for key in ("jodaka", "items", "questions", "data"):
                if isinstance(parsed.get(key), list):
                    items = parsed[key]
                    break
        if not isinstance(items, list):
            raise ValueError("Jodaka response is not a JSON array.")

        valid_items = []
        for idx, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                raise ValueError(f"Jodaka item #{idx} is not an object.")
            q_text = str(item.get("q", "")).strip() or "નીચેના જોડકાં યોગ્ય રીતે જોડો:"
            col_a = item.get("colA")
            col_b = item.get("colB")
            ans_text = str(item.get("ans", "")).strip()

            if not isinstance(col_a, list) or len(col_a) < 2:
                raise ValueError(f"Jodaka item #{idx} has invalid colA.")
            if not isinstance(col_b, list) or len(col_b) < 2:
                raise ValueError(f"Jodaka item #{idx} has invalid colB.")

            clean_a = [str(x).strip() for x in col_a]
            clean_b = [str(x).strip() for x in col_b]
            if any(not x for x in clean_a) or any(not x for x in clean_b):
                raise ValueError(f"Jodaka item #{idx} has blank colA/colB entries.")
            if not ans_text:
                raise ValueError(f"Jodaka item #{idx} has empty ans.")

            valid_items.append(
                {
                    "chapter": chapter,
                    "marks": 2,
                    "q": q_text,
                    "colA": clean_a,
                    "colB": clean_b,
                    "ans": ans_text,
                }
            )

        if len(valid_items) < min_accept:
            raise ValueError(f"Jodaka count too low: got {len(valid_items)}, need at least {min_accept}.")
        return valid_items

    if not isinstance(parsed, dict):
        raise ValueError("QA response is not a JSON object.")

    qa_list = parsed.get("qa_list")
    if not isinstance(qa_list, list) or not qa_list:
        raise ValueError("QA object missing non-empty 'qa_list'.")

    valid_qa: List[Dict[str, Any]] = []
    for idx, entry in enumerate(qa_list, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"qa_list entry #{idx} is not an object.")
        q_text = str(entry.get("q", "")).strip()
        ans_html = str(entry.get("answer", "")).strip()

        if not q_text:
            raise ValueError(f"qa_list entry #{idx} has empty 'q'.")
        if len(ans_html) < 40:
            raise ValueError(f"qa_list entry #{idx} has overly short 'answer'.")

        checked_html = _enforce_nj_card(ans_html)
        valid_qa.append(
            {
                "id": len(valid_qa) + 1,
                "q": q_text,
                "answer": checked_html,
            }
        )

    if len(valid_qa) < min_accept:
        raise ValueError(f"qa_list count too low: got {len(valid_qa)}, need at least {min_accept}.")

    return {
        "chapter": chapter,
        "chapter_name": chapter_name,
        "marks": int(qtype["marks"]),
        "qa_list": valid_qa,
    }


# ============================================================================
# 8. ZERO-ERROR JAVASCRIPT FILE READER, MERGER & ATOMIC WRITER
# ============================================================================

def read_existing_js_data(js_path: Path, is_array: bool) -> Any:
    """Parse existing .js file's JSON array/object safely."""
    if not js_path.exists():
        return [] if is_array else {}

    content = js_path.read_text(encoding="utf-8").strip()
    if not content:
        return [] if is_array else {}

    eq_idx = content.find("=")
    if eq_idx == -1:
        raise ValueError(f"Existing JS file has no assignment '=': {js_path}")

    payload = content[eq_idx + 1 :].strip()
    if payload.endswith(";"):
        payload = payload[:-1].strip()

    parsed = json.loads(payload)
    if is_array and not isinstance(parsed, list):
        raise ValueError(f"Expected JS array in {js_path}, found {type(parsed).__name__}")
    if not is_array and not isinstance(parsed, dict):
        raise ValueError(f"Expected JS object in {js_path}, found {type(parsed).__name__}")
    return parsed


def save_verified_js_file(
    subject: Dict[str, Any],
    qtype: Dict[str, Any],
    chapter: int,
    new_data: Any,
) -> Path:
    """
    Merge new verified chapter data into existing .js file (deduplicating the
    current chapter), serialize as 100% valid JS ending with `];` or `};`,
    verify by re-parsing, and atomically replace the target file.
    """
    subj_id = subject["id"]
    qtype_id = qtype["id"]
    is_array = qtype["format"] in ("array_mcq", "array_jodaka")

    subj_dir = OUTPUT_BASE_DIR / subj_id
    subj_dir.mkdir(parents=True, exist_ok=True)
    js_path = subj_dir / f"{subj_id}_{qtype_id}.js"
    var_name = f"Std11_Com_{subj_id}_{qtype_id}"

    existing = read_existing_js_data(js_path, is_array=is_array)

    if is_array:
        merged_list = [item for item in existing if int(item.get("chapter", -1)) != chapter]
        merged_list.extend(new_data)
        merged_list.sort(key=lambda item: int(item.get("chapter", 0)))
        merged_payload: Any = merged_list
    else:
        existing[str(chapter)] = new_data
        sorted_keys = sorted(existing.keys(), key=lambda k: int(k) if str(k).isdigit() else 9999)
        merged_payload = {k: existing[k] for k in sorted_keys}

    json_body = json.dumps(merged_payload, ensure_ascii=False, indent=2)
    json_body = json_body.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")

    expected_end = "];" if is_array else "};"
    js_content = f"var {var_name} = {json_body};\n"

    if not js_content.rstrip().endswith(expected_end):
        raise RuntimeError(f"Generated JS does not end cleanly with {expected_end}")

    tmp_path = js_path.with_suffix(".js.tmp")
    tmp_path.write_text(js_content, encoding="utf-8")

    verify_data = read_existing_js_data(tmp_path, is_array=is_array)
    if is_array:
        chapter_count = sum(1 for item in verify_data if int(item.get("chapter", -1)) == chapter)
        if chapter_count == 0:
            raise RuntimeError("Post-write verification failed: chapter entries missing.")
    else:
        if str(chapter) not in verify_data or not verify_data[str(chapter)].get("qa_list"):
            raise RuntimeError("Post-write verification failed: chapter qa_list missing.")

    os.replace(tmp_path, js_path)
    return js_path


# ============================================================================
# 9. GEMINI GENERATION WITH SEAMLESS MULTI-MODEL FALLBACK
# ============================================================================

def generate_with_fallback(
    client: genai.Client,
    models: List[str],
    subject: Dict[str, Any],
    qtype: Dict[str, Any],
    chapter: int,
) -> Tuple[Any, str]:
    """Try each ranked live model in order until one yields fully validated data."""
    system_instruction, user_prompt = build_prompt(subject, qtype, chapter)
    temperature = 0.3 if subject["category"] == "practical_commerce" else 0.35

    errors: List[str] = []

    for model_name in models:
        print(f"[TRY] Model: {model_name} | {subject['id']} | {qtype['id']} | Ch {chapter}")
        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
                response_mime_type="application/json",
                max_output_tokens=get_max_output_tokens(model_name),
            )

            response = client.models.generate_content(
                model=model_name,
                contents=user_prompt,
                config=config,
            )

            raw_text = getattr(response, "text", None)
            if not raw_text:
                raise ValueError("Model returned empty response text.")

            parsed = extract_json_payload(raw_text)
            validated = validate_and_normalize(parsed, subject, qtype, chapter)
            print(f"[OK] Verified output generated by {model_name}")
            return validated, model_name

        except Exception as exc:
            err_msg = f"{model_name}: {type(exc).__name__} - {exc}"
            print(f"[FALLBACK] {err_msg}")
            errors.append(err_msg)
            time.sleep(2)

    summary = "\n  - ".join(errors)
    raise RuntimeError(f"All candidate Gemini models failed:\n  - {summary}")


# ============================================================================
# 10. MAIN EXECUTION ENTRYPOINT
# ============================================================================

def main() -> int:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("[ERROR] GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        return 1

    tracker = load_tracker()
    if tracker.get("status") == "completed":
        print("[DONE] All Std 11 Commerce subjects, question types, and chapters are already completed.")
        return 0

    subj_idx = int(tracker["current_subject_index"])
    type_idx = int(tracker["current_type_index"])
    chapter = int(tracker["current_chapter"])

    if subj_idx >= len(SUBJECTS):
        tracker["status"] = "completed"
        save_tracker(tracker)
        print("[DONE] Curriculum generation marked as completed.")
        return 0

    subject = SUBJECTS[subj_idx]
    subject_types = get_question_types_for_subject(subject)

    if type_idx >= len(subject_types):
        print(f"[ERROR] Invalid current_type_index {type_idx} for {subject['id']}.", file=sys.stderr)
        return 1

    qtype = subject_types[type_idx]
    chapter_name = subject["chapter_names"].get(chapter, f"પ્રકરણ {chapter}")

    print("=" * 72)
    print(f"TASK: {subject['id']} ({subject['name_gu']})")
    print(f"TYPE: {qtype['id']} ({qtype['title']})")
    print(f"CHAPTER: {chapter} / {subject['chapters']} - {chapter_name}")
    print("=" * 72)

    client = genai.Client(api_key=api_key)

    prefer_pro = (
        subject["category"] == "practical_commerce"
        and qtype["id"] in ("Practical_Sums", "4_Marks")
    )
    candidate_models = discover_ranked_models(client, prefer_pro=prefer_pro)

    validated_data, model_used = generate_with_fallback(
        client=client,
        models=candidate_models,
        subject=subject,
        qtype=qtype,
        chapter=chapter,
    )

    saved_path = save_verified_js_file(
        subject=subject,
        qtype=qtype,
        chapter=chapter,
        new_data=validated_data,
    )
    print(f"[SAVED] Verified JS database file: {saved_path.relative_to(ROOT_DIR)}")

    updated_tracker = advance_tracker(
        state=tracker,
        subject=subject,
        qtype=qtype,
        chapter=chapter,
        model_used=model_used,
    )
    save_tracker(updated_tracker)
    print(
        f"[TRACKER] Updated -> status={updated_tracker['status']}, "
        f"subject_idx={updated_tracker['current_subject_index']}, "
        f"type_idx={updated_tracker['current_type_index']}, "
        f"chapter={updated_tracker['current_chapter']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
    
