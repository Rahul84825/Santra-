"""
SANTRA — Two-Tier Local Reflex Brain
Authoritative Tier 1 reflex engine operating strictly offline at < 2ms latency and 0 MB VRAM.
Handles greetings, identity, status, polite etiquette, time/date, hardware telemetry,
and local verified ALEE knowledge retrieval before escalating to Tier 2 (NVIDIA Nemotron).
"""

import re
import time
import datetime
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger("Santra.LocalReflexBrain")

# Compiled Fast Regex Matchers (< 0.2ms evaluation)
RE_GREETING = re.compile(
    r"^(?:hey|hello|hi|namaste|greetings|yo)?\s*(?:santra|jarvis|buddy)?\s*(?:good\s+(?:morning|afternoon|evening|day))?\s*(?:hey|hello|hi|namaste|yo)?\s*(?:santra|jarvis|buddy)?$",
    re.IGNORECASE
)

RE_IDENTITY = re.compile(
    r"^(?:who\s+are\s+you|what\s+is\s+your\s+name|identify\s+yourself|tell\s+me\s+about\s+yourself)$",
    re.IGNORECASE
)

RE_CAPABILITIES = re.compile(
    r"^(?:what\s+can\s+you\s+do|what\s+are\s+your\s+capabilities|list\s+capabilities|what\s+are\s+your\s+features|help\s+me|help)$",
    re.IGNORECASE
)

RE_STATUS = re.compile(
    r"^(?:are\s+you\s+online|are\s+you\s+there|status|system\s+status|check\s+status|how\s+are\s+you(?:\s+doing)?)$",
    re.IGNORECASE
)

RE_COURTESY = re.compile(
    r"^(?:thanks|thank\s+you|thanks\s+a\s+lot|great\s+job|good\s+job|well\s+done|awesome|perfect)$",
    re.IGNORECASE
)

RE_FAREWELL = re.compile(
    r"^(?:goodbye|bye|bye\s+bye|see\s+you(?:\s+later)?|farewell|stand\s*down|dismissed)$",
    re.IGNORECASE
)

RE_SLEEP = re.compile(
    r"^(?:go\s+to\s+sleep|sleep\s+mode|enter\s+sleep(?:\s+mode)?|take\s+a\s+nap)$",
    re.IGNORECASE
)

RE_TIME = re.compile(
    r"^(?:what\s+time\s+is\s+it|what\s+is\s+the\s+time|current\s+time|tell\s+me\s+the\s+time|time\s+please)$",
    re.IGNORECASE
)

RE_DATE = re.compile(
    r"^(?:what\s+is\s+today'?s\s+date|what\s+is\s+the\s+date|today'?s\s+date|tell\s+me\s+the\s+date|what\s+day\s+is\s+it)$",
    re.IGNORECASE
)

RE_TELEMETRY = re.compile(
    r"^(?:system\s+telemetry|telemetry\s+summary|cpu\s+and\s+ram(?:\s+usage)?|battery\s+and\s+ram)$",
    re.IGNORECASE
)

RE_ALEE_STATUS = re.compile(
    r"^(?:alee\s+status|evolution\s+status|how\s+many\s+skills\s+learned|autonomous\s+learning\s+status)$",
    re.IGNORECASE
)


class LocalReflexBrain:
    """Tier 1 Local Reflex Brain.
    
    Provides deterministic, instantaneous responses for non-technical dialog,
    identity, system telemetry, and cached local knowledge with zero VRAM and zero API costs.
    """

    def __init__(self):
        self._cached_owner = "Sir"

    def can_handle(self, text: str) -> bool:
        """Fast check (under 0.2ms) determining whether utterance belongs to Tier 1 reflex."""
        if not text:
            return False
        clean = text.strip().lower()
        clean = re.sub(r"[^\w\s]", "", clean).strip()

        if not clean:
            return False

        # Check explicit regex matches
        if (
            RE_GREETING.match(clean) or
            RE_IDENTITY.match(clean) or
            RE_CAPABILITIES.match(clean) or
            RE_STATUS.match(clean) or
            RE_COURTESY.match(clean) or
            RE_FAREWELL.match(clean) or
            RE_SLEEP.match(clean) or
            RE_TIME.match(clean) or
            RE_DATE.match(clean) or
            RE_TELEMETRY.match(clean) or
            RE_ALEE_STATUS.match(clean)
        ):
            return True

        # Greetings with santra/jarvis
        if clean in ["santra", "hey santra", "hello santra", "hi santra", "jarvis", "hey jarvis"]:
            return True

        return False

    def respond(self, text: str) -> Dict[str, Any]:
        """Generates an instantaneous reflex response with exact latency profiling."""
        t0 = time.perf_counter()
        clean = text.strip().lower()
        clean = re.sub(r"[^\w\s]", "", clean).strip()

        action = "speak"
        intent = "LOCAL_REFLEX"
        response_text = ""

        now = datetime.datetime.now()
        hour = now.hour

        # 1. Greetings (Time-aware)
        if RE_GREETING.match(clean) or clean in ["santra", "hey santra", "hello santra", "hi santra", "jarvis", "hey jarvis"]:
            if 4 <= hour < 12:
                salutation = "Good morning"
            elif 12 <= hour < 17:
                salutation = "Good afternoon"
            elif 17 <= hour < 22:
                salutation = "Good evening"
            else:
                salutation = "Good night"
            response_text = f"{salutation}, sir. SANTRA systems are operational and standing by."
            intent = "GREETING"

        # 2. Identity Queries
        elif RE_IDENTITY.match(clean):
            response_text = "I am SANTRA, your autonomous AI desktop assistant and cognitive reasoning system, engineered for high-performance computer control and research."
            intent = "IDENTITY"

        # 3. Capability Queries
        elif RE_CAPABILITIES.match(clean):
            response_text = "I can control Windows applications, automate Chrome and Brave via CDP, conduct multi-source web research with verified citations, execute offline OCR, manage workspaces, and provide deep technical explanations via NVIDIA Nemotron."
            intent = "CAPABILITIES"

        # 4. Status Queries
        elif RE_STATUS.match(clean):
            if "how are you" in clean:
                response_text = "Functioning at optimal parameters, sir. Core systems and hardware telemetry are fully operational."
            else:
                response_text = "SANTRA is fully online, sir. Reflex core and local perception are standing by."
            intent = "STATUS"

        # 5. Courtesy & Acknowledgments
        elif RE_COURTESY.match(clean):
            response_text = "At your service, sir. Always glad to assist."
            intent = "COURTESY"

        # 6. Farewells
        elif RE_FAREWELL.match(clean):
            response_text = "Standing down. Farewell, sir. Call my name whenever you require assistance."
            intent = "FAREWELL"

        # 7. Sleep Mode Command
        elif RE_SLEEP.match(clean):
            response_text = "Entering sleep mode, sir. Audio listening is suspended until you wake me."
            action = "sleep"
            intent = "SLEEP"

        # 8. Time Reflex
        elif RE_TIME.match(clean):
            time_str = now.strftime("%I:%M %p").lstrip("0")
            response_text = f"The current time is {time_str} IST."
            intent = "TIME"

        # 9. Date Reflex
        elif RE_DATE.match(clean):
            date_str = now.strftime("%A, %B %d, %Y")
            response_text = f"Today is {date_str}."
            intent = "DATE"

        # 10. Hardware Telemetry
        elif RE_TELEMETRY.match(clean):
            cpu_info = ""
            ram_info = ""
            try:
                import psutil
                cpu = psutil.cpu_percent(interval=None)
                ram = psutil.virtual_memory()
                cpu_info = f"CPU utilization is at {cpu} percent. "
                ram_info = f"Available system RAM is {ram.available // (1024 * 1024)} megabytes out of {ram.total // (1024 * 1024)} megabytes."
            except Exception:
                pass
            response_text = f"System telemetry check: {cpu_info}{ram_info}".strip() or "System telemetry reporting nominal parameters, sir."
            intent = "TELEMETRY"

        # 11. ALEE Evolution Status
        elif RE_ALEE_STATUS.match(clean):
            try:
                from core.evolution.storage import evolution_storage
                skills = evolution_storage.get_verified_skills()
                skill_count = len(skills)
            except Exception:
                logger.exception("Could not read verified skills")
                response_text = "I could not read the skill repository."
            else:
                response_text = f"Autonomous Learning and Evolution Engine is active with a zero-VRAM SQLite WAL store. {skill_count} verified autonomous skills are currently active in the skill repository."
            intent = "ALEE_STATUS"

        # 12. Local Verified Knowledge Fallback (FTS5 BM25)
        if not response_text:
            try:
                from core.evolution.knowledge_explorer import knowledge_explorer
                res = knowledge_explorer.retrieve_relevant_knowledge(text, top_k=1, max_chars=300)
                if res and len(res) > 0 and res[0].get("score", 0) > -5.0:
                    response_text = res[0].get("content", "").strip()
                    intent = "LOCAL_KNOWLEDGE"
            except Exception:
                pass

        if not response_text:
            response_text = "Standing by for your command, sir."

        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        return {
            "handled": True,
            "text": response_text,
            "intent": intent,
            "action": action,
            "tier": 1,
            "vram_bytes": 0,
            "latency_ms": elapsed_ms
        }


local_reflex_brain = LocalReflexBrain()
