import os
from google import genai
from google.genai import types
from pptx import Presentation
from pydantic import BaseModel, Field


class QAPair(BaseModel):
    question: str = Field(description="A realistic question an instructor or panelist might ask.")
    suggested_answer: str = Field(description="A clear, confident sample answer grounded in the presentation.")


class PresentationFeedback(BaseModel):
    overall_summary: str = Field(description="Encouraging 2-3 sentence overview of the presentation.")
    strengths: list[str] = Field(description="3 key strengths of the slides or script.")
    improvements: list[str] = Field(description="3 actionable improvements for clarity, pacing, or structure.")
    qa_pairs: list[QAPair] = Field(description="5 likely Q&A questions and strong sample answers.")


def extract_pptx_text(uploaded_file) -> str:
    prs = Presentation(uploaded_file)
    slides_output = []
    for idx, slide in enumerate(prs.slides, start=1):
        texts = [
            shape.text.strip()
            for shape in slide.shapes
            if hasattr(shape, "text") and shape.text.strip()
        ]
        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        block = f"Slide {idx}:\n" + ("\n".join(texts) if texts else "(Visual slide)")
        if notes:
            block += f"\nSpeaker Notes: {notes}"
        slides_output.append(block)
    return "\n\n".join(slides_output)


def analyze_presentation_content(content_text: str) -> PresentationFeedback:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured in environment variables.")

    client = genai.Client(api_key=api_key)
    prompt = (
        "You are CalmStage's supportive academic presentation coach. "
        "Review the student's presentation slides or speaking script below. "
        "Provide an encouraging summary, 3 clear strengths, 3 actionable improvements, "
        "and 5 likely instructor/panel Q&A questions with confident sample answers.\n\n"
        f"{content_text[:25000]}"
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=PresentationFeedback,
        ),
    )
    return response.parsed