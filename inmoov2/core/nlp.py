"""
core/nlp.py
───────────
Language detection, Darija → Fusha normalisation,
and the Q&A response engine.

The Darija map converts common Moroccan dialect words/phrases
to Standard Arabic equivalents BEFORE dataset lookup, so the
AR dataset only needs Standard Arabic keys.
"""

import json
import logging
import re
from datetime import datetime

from config.settings import QA_EN_PATH, QA_AR_PATH

logger = logging.getLogger(__name__)

# ── Language helpers ──────────────────────────────────────────────────────────

def is_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))


def detect_lang(text: str) -> str:
    return "ar" if is_arabic(text) else "en"


def _norm(text: str) -> str:
    return text.lower().strip()


# ── Darija → Fusha map ────────────────────────────────────────────────────────
# Sorted longest-first so longer phrases replace before substrings.

_DARIJA_RAW: list[tuple[str, str]] = [
    # Greetings
    ("واش نتا مزيان",       "كيف حالك"),
    ("كيف داير",            "كيف حالك"),
    ("كيدايرين",            "كيف حالك"),
    ("كيداير",              "كيف حالك"),
    ("اش حالك",             "كيف حالك"),
    ("لاباس",               "كيف حالك"),
    ("لباس",                "كيف حالك"),
    ("صباح الخير",          "صباح النور"),
    ("مساء الخير",          "مساء النور"),
    # Identity
    ("شكون نتا",            "من انت"),
    ("شكون أنت",            "من انت"),
    ("اشنو اسمك",           "ما اسمك"),
    ("اش سميتك",            "ما اسمك"),
    ("شنو اسمك",            "ما اسمك"),
    ("اش كاتدير",           "ماذا تستطيع ان تفعل"),
    ("فاش كاتعاون",         "ماذا تستطيع ان تفعل"),
    ("واش كاتعرف",          "ماذا تستطيع ان تفعل"),
    # Food & hunger
    ("بغيت شي حاجة باردة",  "أريد شيئاً بارداً"),
    ("بغيت شي حاجة سخونة",  "أريد شيئاً دافئاً"),
    ("عندي الجوع",          "انا جائع"),
    ("بغيت ناكل",           "انا جائع"),
    ("جعانة",               "انا جائع"),
    ("جعان",                "انا جائع"),
    ("اش ناكل للفطور",      "اقترح فطور"),
    ("اقتراح فطور",         "اقترح فطور"),
    ("فطور ديال",           "اقترح فطور"),
    ("اش ناكل للغدا",       "اقترح غداء"),
    ("اقتراح غدا",          "اقترح غداء"),
    ("اش ناكل للعشا",       "اقترح عشاء"),
    ("اقتراح عشا",          "اقترح عشاء"),
    ("بغيت نشرب",           "ماذا اشرب"),
    ("اش نشرب",             "ماذا اشرب"),
    ("صنع أتاي",            "اصنع شاي"),
    ("صنع اتاي",            "اصنع شاي"),
    ("دير أتاي",            "اصنع شاي"),
    ("دير اتاي",            "اصنع شاي"),
    ("بغيت أتاي",           "اصنع شاي"),
    ("دير قهوة",            "اصنع قهوة"),
    ("بغيت قهوة",           "اصنع قهوة"),
    ("واش الماكلة مزالت كواسة", "هل الطعام ما زال صالحا"),
    ("واش مزال مزيان",      "هل الطعام ما زال صالحا"),
    ("واش نحطو فالثلاجة",   "هل اضعه في الثلاجة"),
    ("نحط فالثلاجة",        "هل اضعه في الثلاجة"),
    ("اش يبقى فالثلاجة",   "ماذا يجب ان يبقى في الثلاجة"),
    ("فين نحط الخبز",       "اين احفظ الخبز"),
    ("فين نحط الفاكهة",     "اين احفظ الفاكهة"),
    # Kitchen
    ("الفران مشعل",         "هل الفرن مشتغل"),
    ("خلي الفران",          "اطفئ الفرن"),
    ("طفي الفران",          "اطفئ الفرن"),
    ("طفي الكزوينة",        "اطفئ الموقد"),
    ("خليت الكزوينة مشعلة","هل تركت الموقد مشتغلا"),
    ("الماكلة محترقة",      "الطعام يحترق"),
    ("الكزوينة حامية",      "المقلاة ساخنة جدا"),
    ("الماكلة حامضة",       "طعامي مالح جداً"),
    ("الحريرة غليظة",       "الحساء ثقيل جداً"),
    ("الحريرة رقيقة",       "الحساء رقيق جداً"),
    ("الرز ما طابش",        "الارز لم ينضج"),
    ("الرز فوق",            "الارز مفرط النضج"),
    # Cleaning
    ("كيف ننظف الكوزينة",   "كيف انظف المطبخ"),
    ("كيف ننظف البيت",      "كيف انظف البيت"),
    ("الدار موسخة",         "البيت متسخ"),
    ("كيف نغسل الحوايج",    "كيف اغسل الملابس"),
    ("القمامة عامرة",       "القمامة ممتلئة"),
    ("الزبل عامر",          "القمامة ممتلئة"),
    ("كيف ندير الغسيل",     "كيف اغسل الملابس"),
    ("فين نبدا فالنظافة",   "من اين ابدا بالتنظيف"),
    # Temperature & comfort
    ("الدار سخونة",         "الغرفة حارة"),
    ("البيت سخون",          "الغرفة حارة"),
    ("سخون بزاف",           "الجو حار جدا"),
    ("البيت بارد",          "الغرفة باردة"),
    ("برد بزاف",            "الجو بارد جدا"),
    ("شحال الدرجة",         "ما هي درجة الحرارة"),
    ("شحال الحرارة",        "ما هي درجة الحرارة"),
    ("حول الفنتيلاتور",     "شغل المروحة"),
    ("طفي الفنتيلاتور",     "اطفئ المروحة"),
    ("حول الكليماتيزور",    "شغل المكيف"),
    ("طفي الكليماتيزور",    "اطفئ المكيف"),
    ("حول الشوفاج",         "شغل التدفئة"),
    ("طفي الشوفاج",         "اطفئ التدفئة"),
    ("حول الضو",            "اشعل الضوء"),
    ("طفي الضو",            "اطفئ الضوء"),
    ("الحجرة معتمة",        "الغرفة مظلمة"),
    ("حل الريدو",           "افتح الستائر"),
    ("سد الريدو",           "اغلق الستائر"),
    # Doors & security
    ("واش الباب مسدود",     "هل الباب مغلق"),
    ("سد الباب",            "اغلق الباب"),
    ("حل الباب",            "افتح الباب"),
    ("كاين شي واحد فالباب", "هناك شخص عند الباب"),
    ("فين المفاتيح",        "اين المفاتيح"),
    ("ضيعت المفاتيح",       "لا استطيع ايجاد مفاتيحي"),
    ("فين تيليفوني",        "اين هاتفي"),
    ("ضيعت التيليفون",      "لا استطيع ايجاد هاتفي"),
    ("ضيعت البورتوفاي",     "لا استطيع ايجاد محفظتي"),
    # Shopping
    ("دير ليا ليستا",       "اصنع لي قائمة تسوق"),
    ("اش نشري",             "ماذا اشتري"),
    ("خلصات الحليب",        "نفد الحليب"),
    ("خلصات البيض",         "نفد البيض"),
    ("خلصات الخبز",         "نفد الخبز"),
    ("خلصات الزيت",         "نفد الزيت"),
    ("خلصات السكر",         "نفد السكر"),
    ("محتاجين ماكلة",       "نحتاج طعاما"),
    ("خلصات الماء",         "نفد الماء"),
    # Reminders
    ("فكرني باش نسرب",      "ذكرني بالشرب"),
    ("فكرني باش نطفي الفران","ذكرني باطفاء الفرن"),
    ("فكرني باش نشري الخضرة","ذكرني بشراء الخضار"),
    ("فكرني باش ناخد الدوا", "ذكرني بأخذ الدواء"),
    ("فكرني باش نتصل بالطبيب","ذكرني بالاتصال بالطبيب"),
    ("فكرني باش ندفع",      "ذكرني بالدفع"),
    # Emergencies
    ("كاين الما فالارض",    "هناك ماء على الارض"),
    ("الروبيني كيسرب",      "الصنبور يتسرب"),
    ("كاين ريحة خايبة",     "هناك رائحة سيئة"),
    ("كاين شي صوت غريب",    "هناك ضوضاء غريبة"),
    ("الضو طاح",            "الكهرباء انقطعت"),
    ("الكهرباء مقطوعة",     "الكهرباء انقطعت"),
    ("النيت ما خدامش",      "الانترنت لا يعمل"),
    ("الويفي ما خدامش",     "الانترنت لا يعمل"),
    ("الغسالة خدامة",       "الغسالة تعمل"),
    ("الغسالة خلصات",       "الغسالة انتهت"),
    ("كاين الدخان",         "هناك دخان في المطبخ"),
    ("كاين النار",          "هناك حريق"),
    # Health
    ("راسي كيدير",          "عندي صداع"),
    ("عندي الحمى",          "الطفل عنده حمى"),
    ("الولد مريض",          "الطفل مريض"),
    ("الولد عندو سخانة",    "الطفل عنده حمى"),
    ("كيفاش نقوي المناعة",  "كيف أقوي المناعة"),
    ("كيفاش ننعس مزيان",    "كيف أنام بشكل أفضل"),
    ("كيفاش نريح ظهري",     "ما الجيد لآلام الظهر"),
    ("شحال من ما نشرب",     "كم من الماء يجب ان اشرب"),
    # Family & children
    ("الدراري ما بغاوش ياكلو","طفلي لا يأكل"),
    ("الدراري ما بغاوش ينعسو","طفلي لا ينام"),
    ("كيفاش نهضر مع الدراري","كيف أتحدث مع أطفالي"),
    ("علم ليا شي حكاية",    "احك لي قصة"),
    ("احك لي حكاية",        "احك لي قصة"),
    ("قول لي نكتة",         "احك لي نكتة"),
    ("دير ليا نكتة",        "احك لي نكتة"),
    ("قول لي شي حاجة مضحكة","احك لي نكتة"),
    ("علمني شي حاجة",       "أخبرني بحقيقة ممتعة"),
    ("قول لي معلومة",       "أخبرني بحقيقة مثيرة للاهتمام"),
    ("فكرة للعب مع الدراري","ما هي العاب للاطفال"),
    # Emotions & motivation
    ("مشا عليا النهار",     "مرّ عليّ يوم صعب"),
    ("النهار كان صعيب",     "مرّ عليّ يوم صعب"),
    ("محتاج تشجيع",         "احتاج تشجيعا"),
    ("مكيفرحنيش",           "انا حزين"),
    ("مشا عليا كولشي",      "انا محبط"),
    ("عيا بيا كولشي",       "انا متعب"),
    ("فرحانة",              "انا سعيد"),
    ("فرحان",               "انا سعيد"),
    # Deep conversation
    ("اش هو معنى الحياة",   "ما هو معنى الحياة"),
    ("علاش كنحلمو",         "لماذا نحلم"),
    ("علاش السما زرقا",     "لماذا السماء زرقاء"),
    ("علاش كننعسو",         "لماذا ننام"),
    ("اش هو السعادة",       "ما هي السعادة"),
    ("كيفاش نكون شخص مزيان","كيف اكون شخصا افضل"),
    ("كيفاش نربي ولادي",    "كيف اربي اطفالي"),
    ("اش هو الحب",          "ما هو الحب"),
    ("كيفاش نسامح",         "كيف اسامح"),
    ("علاش الفاميلا مهمة",  "لماذا العائلة مهمة"),
    ("اش هو البيت المزيان", "ما الذي يصنع منزلاً جيداً"),
    ("اش هو الذكاء الاصطناعي","ما هو الذكاء الاصطناعي"),
    # Goodbyes & thanks
    ("بسلامة",              "مع السلامة"),
    ("تصبح على خير",        "مع السلامة"),
    ("نشوفك",               "مع السلامة"),
    ("شكرا بزاف",           "شكرا"),
    ("مرسي بزاف",           "شكرا"),
    ("مرسي",                "شكرا"),
    ("بارك الله فيك",       "شكرا"),
]

DARIJA_MAP: list[tuple[str, str]] = sorted(_DARIJA_RAW, key=lambda x: -len(x[0]))


def normalize_darija(text: str) -> str:
    """Replace Darija tokens in *text* with their Standard Arabic equivalents."""
    result = text
    for darija, fusha in DARIJA_MAP:
        if darija in result:
            result = result.replace(darija, fusha)
    return result


# ── Dataset loader ────────────────────────────────────────────────────────────

def load_datasets() -> tuple[dict, dict]:
    with open(QA_EN_PATH, "r", encoding="utf-8") as f:
        qa_en = json.load(f)
    with open(QA_AR_PATH, "r", encoding="utf-8") as f:
        qa_ar = json.load(f)
    logger.info("Datasets loaded — EN: %d  AR: %d", len(qa_en), len(qa_ar))
    return qa_en, qa_ar


# ── Response engine ───────────────────────────────────────────────────────────

class ResponseEngine:
    def __init__(self):
        self.qa_en, self.qa_ar = load_datasets()
        # Build keyword indexes once at startup
        self._idx_en = self._build_index(self.qa_en)
        self._idx_ar = self._build_index(self.qa_ar)
        logger.info(
            "Keyword index built — EN: %d tokens  AR: %d tokens",
            len(self._idx_en), len(self._idx_ar),
        )

    def respond(self, text: str, detected_person: str = "Unknown") -> tuple[str, str]:
        """
        Returns (response_text, lang_code).
        lang_code is "en" or "ar" — used by TTS to pick the right voice.
        """
        lang     = detect_lang(text)
        text_low = _norm(text)

        if lang == "en":
            return self._respond_en(text_low, detected_person)
        else:
            return self._respond_ar(text_low, detected_person)

    # ── English ───────────────────────────────────────────────────────────────

    def _respond_en(self, text_low: str, person: str) -> tuple[str, str]:
        # Face-aware
        if "who am i" in text_low or "who is this" in text_low:
            return (f"You are {person}." if person != "Unknown"
                    else "I do not recognise you yet."), "en"

        if "who is in front of you" in text_low or "who do you see" in text_low:
            return (f"I can see {person}." if person != "Unknown"
                    else "I see an unknown person."), "en"

        # Time / date
        if "time" in text_low:
            return f"The current time is {datetime.now().strftime('%H:%M')}.", "en"
        if "date" in text_low or "day" in text_low:
            return f"Today is {datetime.now().strftime('%A %d %B %Y')}.", "en"

        # Dataset — keyword match first, exact match as fallback
        ans = self._keyword_match(text_low, self.qa_en, self._idx_en)
        if ans:
            return ans, "en"

        return "I heard you, but I do not know how to answer that yet.", "en"

    # ── Arabic / Darija ───────────────────────────────────────────────────────

    def _respond_ar(self, text_low: str, person: str) -> tuple[str, str]:
        # Face-aware
        if any(w in text_low for w in ("من أنا", "من انا", "شكون أنا")):
            return (f"أنت {person}." if person != "Unknown"
                    else "لم أتعرف عليك بعد."), "ar"

        if any(w in text_low for w in ("من أمامك", "من تشوف", "شكون قدامك")):
            return (f"أرى {person}." if person != "Unknown"
                    else "أرى شخصاً غير معروف."), "ar"

        # Normalise Darija → Fusha before lookup
        mapped = normalize_darija(text_low)
        logger.debug("Darija mapped: '%s' → '%s'", text_low, mapped)

        # Time / date (accept Darija + Fusha forms)
        if any(w in mapped for w in ("الوقت", "كم الساعة", "الساعة كم")):
            return f"الوقت الآن هو {datetime.now().strftime('%H:%M')}.", "ar"
        if any(w in mapped for w in ("التاريخ", "اليوم", "اشنو النهار")):
            return f"اليوم هو {datetime.now().strftime('%A %d %B %Y')}.", "ar"

        # Dataset — keyword match first, exact match as fallback
        ans = self._keyword_match(mapped, self.qa_ar, self._idx_ar)
        if ans:
            return ans, "ar"

        return "سمعتك جيداً، لكنني لا أعرف جواب هذا السؤال بعد. هل يمكنك إعادة الصياغة؟", "ar"

    # ── Keyword index (built once at load time) ───────────────────────────────

    @staticmethod
    def _build_index(dataset: dict) -> dict:
        """
        Build a keyword → (answer, original_key, key_word_count) index.

        For each dataset key we extract the most meaningful words
        (stopwords removed) and map each word → answer.
        When multiple keywords from the same key are found in the
        user's speech, that key scores higher — the highest score wins.

        This allows 1-3 spoken words to match a full dataset entry.
        Example: user says "breakfast" → matches "suggest breakfast",
                 "what can i eat for breakfast", "what can i eat for breakfast" etc.
        """
        # English stopwords — short words that carry no intent alone
        _STOP_EN = {
            "i", "a", "an", "the", "is", "it", "in", "on", "at", "to",
            "do", "can", "my", "me", "we", "be", "or", "and", "for",
            "are", "was", "not", "of", "if", "up", "so", "this", "that",
            "what", "how", "why", "who", "when", "where", "should",
            "would", "could", "have", "has", "had", "will", "with",
        }
        # Arabic stopwords
        _STOP_AR = {
            "ما", "هل", "كيف", "من", "في", "على", "إلى", "عن", "مع",
            "لا", "لم", "لن", "هذا", "هذه", "ذلك", "التي", "الذي",
            "أن", "إن", "كان", "يكون", "أو", "و", "ثم", "أنا", "هو",
            "هي", "نحن", "أنت",
        }

        index = {}   # word → [(answer, key, total_keywords_in_key), ...]

        for key, answer in dataset.items():
            key_norm = key.lower().strip()
            words    = key_norm.split()

            # Keep only meaningful words
            meaningful = [
                w for w in words
                if w not in _STOP_EN
                and w not in _STOP_AR
                and len(w) >= 3          # skip very short tokens
            ]
            if not meaningful:
                meaningful = words       # fallback: use all words

            total = len(meaningful)
            for word in meaningful:
                if word not in index:
                    index[word] = []
                index[word].append((answer, key_norm, total))

        return index

    def _keyword_match(self, text_norm: str, dataset: dict, index: dict) -> str | None:
        """
        Score every dataset entry by how many of its keywords appear in
        text_norm. Return the answer with the highest normalised score.

        score = matched_keywords / total_keywords_in_key

        A key with 3 keywords where 2 match scores 0.67.
        A key with 1 keyword that matches scores 1.0 — perfect for short commands.
        Minimum score threshold = 0.4 (at least ~half the keywords must match).
        """
        words = set(text_norm.split())
        scores: dict[str, float] = {}    # key_norm → best score
        answers: dict[str, str]  = {}    # key_norm → answer

        for word in words:
            if word in index:
                for answer, key_norm, total in index[word]:
                    current = scores.get(key_norm, 0)
                    scores[key_norm] = current + (1.0 / max(total, 1))
                    answers[key_norm] = answer

        if not scores:
            return None

        best_key = max(scores, key=lambda k: scores[k])
        best_score = scores[best_key]

        logger.debug("Best keyword match: '%s'  score=%.2f", best_key, best_score)

        # Must meet minimum threshold
        if best_score >= 0.35:
            return answers[best_key]

        # Fallback to exact substring match for very short utterances
        return self._exact_match(text_norm, dataset)

    @staticmethod
    def _exact_match(text_norm: str, dataset: dict) -> str | None:
        """Original longest-substring match — used as fallback."""
        best_key = ""
        best_ans = None
        for key, ans in dataset.items():
            k = key.lower().strip()
            if k in text_norm and len(k) > len(best_key):
                best_key = k
                best_ans = ans
        return best_ans

    # kept for backward compat
    @staticmethod
    def _best_match(text_norm: str, dataset: dict) -> str | None:
        best_key = ""
        best_ans = None
        for key, ans in dataset.items():
            k = key.lower().strip()
            if k in text_norm and len(k) > len(best_key):
                best_key = k
                best_ans = ans
        return best_ans
