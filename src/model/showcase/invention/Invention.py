from constants import CARD_FRAMES, MATRIX, MATRIX_BOLD
from model.Layer import Layer
from model.regular.RegularCard import RegularCard

# Invention frames whose title/type bars are dark enough to need white text
DARK_BAR_FRAMES = (
    "showcase/invention/darksteel",
    "showcase/invention/phyrexian",
    "showcase/invention/textless/phyrexian",
)

# Invention Power/Toughness dark enough to need white text
DARK_POWER_TOUGHNESS_FRAMES = (
    "showcase/invention/power_toughness/darksteel",
    "showcase/invention/power_toughness/phyrexian",
)


def uses_frame(card: RegularCard, frame_paths: tuple[str, ...]) -> bool:
    """
    Whether any line of the card's Frame(s) cell is one of the given frame paths (directives ignored).
    """

    for frame_line in card.get_metadata(CARD_FRAMES).split("\n"):
        frame_path, _ = card._extract_directives(frame_line)
        if frame_path.lower().strip() in frame_paths:
            return True
    return False


def apply_invention_text_style(card: RegularCard):
    """
    Set the Matrix fonts and the black (or, on the dark darksteel/phyrexian frames, white) text colors
    shared by every invention layout.
    """

    bar_color = (255, 255, 255) if uses_frame(card, DARK_BAR_FRAMES) else (0, 0, 0)
    power_toughness_color = (255, 255, 255) if uses_frame(card, DARK_POWER_TOUGHNESS_FRAMES) else (0, 0, 0)

    # Title Text
    card.TITLE_FONT = MATRIX_BOLD
    card.TITLE_FONT_COLOR = bar_color
    card.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET = (0, 0)

    # Type Text
    card.TYPE_FONT = MATRIX_BOLD
    card.TYPE_FONT_COLOR = bar_color
    card.TYPE_TEXT_DROP_SHADOW_RELATIVE_OFFSET = (0, 0)

    # Power & Toughness Text
    card.POWER_TOUGHNESS_FONT = MATRIX
    card.POWER_TOUGHNESS_FONT_COLOR = power_toughness_color


class Invention(RegularCard):
    """
    A layered image representing a card with the Kaladesh Inventions showcase frame and all the collection
    info on it, with all relevant card metadata.

    Attributes
    ----------
    metadata : dict[str, str | list], optional
        Information about the card (title, mana cost, rules text, frame, etc.)

    base_width : int, optional
        The width of the root image. Determined by the frame layout in the metadata if not given.

    base_height : int, optional
        The height of the root image. Determined by the frame layout in the metadata if not given.

    art_layer : Layer, optional
        The art to use in the art slot of the frame. Renders first, before the frame layers.

    frame_layers : list[Layer], optional
        The layers of card frames. Lower-index layers are rendered first. Renders after art, before collector info.

    collector_layers : list[Layer], optional
        The layers of collector info. Lower-index layers are rendered first. Renders after frames, before text.

    text_layers : list[Layer], optional
        The layers of card text. Lower-index layers are rendered first. Renders after collector info and frames.

    overlay_layers : list[Layer], optional
        Any additional layers to render above everything else on the card. Rendered absolutely last.
    """

    def __init__(
        self,
        metadata: dict[str, str | list["RegularCard"]] = None,
        art_layer: Layer = None,
        frame_layers: list[Layer] = None,
        collector_layers: list[Layer] = None,
        text_layers: list[Layer] = None,
        overlay_layers: list[Layer] = None,
    ):
        super().__init__(
            metadata,
            art_layer,
            frame_layers,
            collector_layers,
            text_layers,
            overlay_layers,
        )

        apply_invention_text_style(self)
