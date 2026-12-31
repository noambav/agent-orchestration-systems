"""Draws one Deck from Slides."""

from pptx import Presentation

from deck_generator.outline.slides import Slide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.code import draw_code_slide
from deck_generator.rendering.layouts.comparison import draw_comparison_slide
from deck_generator.rendering.layouts.diagram import draw_diagram_slide
from deck_generator.rendering.layouts.explanation import draw_explanation_slide
from deck_generator.rendering.layouts.frame import draw_slide_number
from deck_generator.rendering.layouts.sources import draw_sources_slide
from deck_generator.rendering.layouts.title import draw_title_slide

LAYOUTS = {
    "title": draw_title_slide,
    "explanation": draw_explanation_slide,
    "code": draw_code_slide,
    "comparison": draw_comparison_slide,
    "diagram": draw_diagram_slide,
    "sources": draw_sources_slide,
}
BLANK = 6


def draw_deck(slides: list[Slide], sources: list[Source]):
    """Draw a Deck in memory. Every source ID on the Slides must exist in `sources`."""
    sources_by_id = {source.id: source for source in sources}
    deck = Presentation()
    deck.slide_width, deck.slide_height = theme.SLIDE_WIDTH, theme.SLIDE_HEIGHT
    for number, content in enumerate(slides, start=1):
        slide = deck.slides.add_slide(deck.slide_layouts[BLANK])
        cited = [sources_by_id[source_id] for source_id in content.sources]
        LAYOUTS[content.type](slide, content, cited)
        if content.type != "title":
            draw_slide_number(slide, number)
        slide.notes_slide.notes_text_frame.text = content.notes
    return deck
