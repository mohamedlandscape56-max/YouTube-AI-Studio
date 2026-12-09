"""Template-based content planning helpers.

These endpoints create editable drafts, not live trend findings or AI-generated facts.
"""
from typing import Literal

from pydantic import BaseModel, Field


Language = Literal["ar", "en"]
VideoFormat = Literal["shorts", "long_form", "both"]


class IdeaRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=180)
    language: Language = "ar"
    audience: str = Field(default="general viewers", min_length=2, max_length=120)
    region: str = Field(default="global", min_length=2, max_length=80)
    format: VideoFormat = "both"
    count: int = Field(default=5, ge=1, le=10)


class ScriptRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=220)
    language: Language = "ar"
    format: Literal["shorts", "long_form"] = "shorts"
    audience: str = Field(default="general viewers", min_length=2, max_length=120)
    tone: str = Field(default="engaging and clear", min_length=2, max_length=80)
    key_points: list[str] = Field(default_factory=list, max_length=8)


class MetadataRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=220)
    language: Language = "ar"
    audience: str = Field(default="general viewers", min_length=2, max_length=120)
    keywords: list[str] = Field(default_factory=list, max_length=15)


def generate_ideas(payload: IdeaRequest) -> dict:
    if payload.language == "ar":
        patterns = [
            ("دليل عملي", "كيف تبدأ في {topic}؟ خطوات واضحة للمبتدئين"),
            ("أخطاء شائعة", "ابتعد عن هذه الأخطاء عند التعامل مع {topic}"),
            ("مقارنة", "ما الفرق بين أشهر الطرق في {topic}؟"),
            ("اختبار وتجربة", "جرّبنا {topic}: ما الذي يستحق وقتك فعلًا؟"),
            ("أسئلة الجمهور", "أهم الأسئلة التي تحتاج إجابة عنها حول {topic}"),
            ("خرافة أم حقيقة", "الحقيقة وراء أشهر المعلومات المتداولة عن {topic}"),
            ("قائمة سريعة", "5 نقاط يجب معرفتها قبل أن تبدأ في {topic}"),
            ("حل مشكلة", "حل عملي لمشكلة شائعة في {topic}"),
            ("تحديثات", "ما الجديد الذي يستحق المتابعة في {topic}؟"),
            ("رأي مدعوم", "متى يكون {topic} خيارًا مناسبًا؟"),
        ]
        ideas = [
            {"angle": label, "title": title.format(topic=payload.topic),
             "hook": f"هل تواجه صعوبة في {payload.topic}؟ إليك ما يجب معرفته.",
             "format": payload.format, "audience": payload.audience}
            for label, title in patterns[:payload.count]
        ]
        notice = "أفكار عصف ذهني مبنية على قوالب تحريرية؛ ليست ترندات مؤكدة ولا تعتمد على بيانات YouTube الحية."
    else:
        patterns = [
            ("Practical guide", "How to get started with {topic}: a clear beginner guide"),
            ("Common mistakes", "Avoid these common mistakes with {topic}"),
            ("Comparison", "The key differences between popular approaches to {topic}"),
            ("Experiment", "We tested {topic}: what is actually worth your time?"),
            ("Audience questions", "The most important questions about {topic}, answered"),
            ("Myth vs fact", "The truth behind common claims about {topic}"),
            ("Quick list", "5 things to know before trying {topic}"),
            ("Problem solving", "A practical fix for a common {topic} problem"),
            ("What is new", "What is worth following now in {topic}?"),
            ("Evidence-led opinion", "When is {topic} the right choice?"),
        ]
        ideas = [
            {"angle": label, "title": title.format(topic=payload.topic),
             "hook": f"Are you trying to understand {payload.topic}? Start with this.",
             "format": payload.format, "audience": payload.audience}
            for label, title in patterns[:payload.count]
        ]
        notice = "These are editorial brainstorming prompts, not verified trends or live YouTube findings."
    return {"ideas": ideas, "source_type": "template_brainstorm",
            "live_trend_data": False, "notice": notice}


def generate_script(payload: ScriptRequest) -> dict:
    is_ar = payload.language == "ar"
    points = payload.key_points or (
        [f"اشرح الفكرة الأساسية في {payload.topic}.",
         "قدّم مثالًا عمليًا يمكن للمشاهد فهمه.",
         "اذكر حدًا أو تحذيرًا مهمًا وتجنب المبالغة."]
        if is_ar else
        [f"Explain the core idea behind {payload.topic}.",
         "Give a practical example viewers can understand.",
         "Mention an important limitation and avoid overclaiming."]
    )
    if is_ar:
        if payload.format == "shorts":
            sections = [
                {"name": "Hook", "text": f"هل تعرف أهم شيء يجب فهمه عن {payload.topic}؟"},
                {"name": "Value", "text": " ".join(points)},
                {"name": "Close", "text": "احفظ الفيديو وشاركنا سؤالك أو تجربتك في التعليقات."},
            ]
            duration = "30–60 ثانية"
        else:
            sections = [
                {"name": "Hook", "text": f"في هذا الفيديو سنفهم {payload.topic}، وما الذي تحتاج معرفته قبل اتخاذ أي خطوة."},
                {"name": "Introduction", "text": f"سنشرح الموضوع لجمهور: {payload.audience}، بأسلوب {payload.tone}."},
                {"name": "Main points", "text": " ".join(points)},
                {"name": "Conclusion", "text": "لخّص أهم ثلاث نقاط، واذكر ما يحتاج إلى تحقق إضافي."},
                {"name": "CTA", "text": "اشترك إذا كان المحتوى مفيدًا، واكتب الموضوع الذي تريد شرحه لاحقًا."},
            ]
            duration = "6–10 دقائق (قابل للتعديل)"
        notice = "مسودة منظمة قابلة للتحرير، وليست نصًا مولدًا بواسطة نموذج لغوي أو بحثًا موثقًا. تحقق من الحقائق قبل التسجيل."
    else:
        if payload.format == "shorts":
            sections = [
                {"name": "Hook", "text": f"What is the most important thing to understand about {payload.topic}?"},
                {"name": "Value", "text": " ".join(points)},
                {"name": "Close", "text": "Save this video and share your question or experience in the comments."},
            ]
            duration = "30–60 seconds"
        else:
            sections = [
                {"name": "Hook", "text": f"In this video, we unpack {payload.topic} and what you should know before taking action."},
                {"name": "Introduction", "text": f"This is designed for {payload.audience}, using a {payload.tone} tone."},
                {"name": "Main points", "text": " ".join(points)},
                {"name": "Conclusion", "text": "Recap the three key takeaways and identify anything that needs further verification."},
                {"name": "CTA", "text": "Subscribe if this was useful, and suggest the next topic in the comments."},
            ]
            duration = "6–10 minutes (adjustable)"
        notice = "This is an editable structured draft, not an LLM-generated or researched script. Verify factual claims before recording."
    return {"topic": payload.topic, "language": payload.language,
            "format": payload.format, "estimated_duration": duration,
            "tone": payload.tone, "sections": sections,
            "source_type": "template_draft", "notice": notice}


def generate_metadata(payload: MetadataRequest) -> dict:
    tags = list(dict.fromkeys([payload.topic, *payload.keywords]))[:15]
    if payload.language == "ar":
        title = f"{payload.topic}: دليل واضح وأهم ما تحتاج معرفته"
        description = (f"في هذا الفيديو نستعرض {payload.topic} بطريقة واضحة تناسب {payload.audience}. "
                       "تحقق من المعلومات والتفاصيل قبل اتخاذ أي قرار. اكتب سؤالك في التعليقات.")
        labels = ["شرح", "دليل", "نصائح"]
    else:
        title = f"{payload.topic}: A clear guide to what matters"
        description = (f"This video explores {payload.topic} for {payload.audience}. "
                       "Verify details before making decisions. Leave your questions in the comments.")
        labels = ["guide", "explained", "tips"]
    return {"title_options": [title, f"{payload.topic}: What you should know"],
            "description": description, "keywords": tags + labels,
            "source_type": "template_metadata",
            "notice": "Metadata suggestions are drafts. Review accuracy, relevance, and platform policies before publishing."}
