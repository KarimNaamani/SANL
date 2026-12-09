"""
SANL - StoryText Locator

Locates a SANL marker inside the logical representation of a
Scribus <StoryText> element.

The Locator does not modify anything.
It only identifies the portion of text corresponding to a SANL
marker and the Scribus text segments involved.
"""

from __future__ import annotations

from dataclasses import dataclass

from .story_text_reader import StoryText


@dataclass(slots=True)
class StoryTextLocation:
    """
    Location of a SANL marker inside a StoryText.

    start/end positions are expressed in the logical text
    reconstructed by StoryTextReader.

    end is exclusive.
    """

    start: int
    end: int

    start_segment: int
    end_segment: int

    start_offset: int
    end_offset: int


class StoryTextLocator:
    """
    Locate a SANL marker inside a StoryText.
    """

    def locate(
        self,
        story_text: StoryText,
        marker: str,
    ) -> StoryTextLocation | None:
        """
        Locate the first occurrence of marker.

        Returns None if the marker cannot be found.
        """

        if not marker:
            return None

        start = story_text.text.find(marker)

        if start < 0:
            return None

        end = start + len(marker)

        #
        # Find the actual position of every text segment inside
        # the logical text.
        #
        # This cannot be calculated by simply adding segment
        # lengths because <para> elements contribute "\r"
        # characters to the logical text but do not create
        # StoryTextSegment objects.
        #

        segment_positions: list[tuple[int, int]] = []

        search_position = 0

        for segment in story_text.segments:

            segment_start = story_text.text.find(
                segment.text,
                search_position,
            )

            if segment_start < 0:
                return None

            segment_end = segment_start + len(segment.text)

            segment_positions.append(
                (
                    segment_start,
                    segment_end,
                )
            )

            search_position = segment_end

        #
        # Find the segment containing the beginning of the marker.
        #

        start_segment = None
        start_offset = None

        for index, (segment_start, segment_end) in enumerate(
            segment_positions
        ):

            if segment_start <= start < segment_end:

                start_segment = index
                start_offset = start - segment_start

                break

        #
        # Find the segment containing the end of the marker.
        #
        # "end" is exclusive.
        #

        end_segment = None
        end_offset = None

        for index, (segment_start, segment_end) in enumerate(
            segment_positions
        ):

            if segment_start < end <= segment_end:

                end_segment = index
                end_offset = end - segment_start

                break

        #
        # The marker was found in the logical text, so normally
        # both segment positions must also have been found.
        #

        if (
            start_segment is None
            or end_segment is None
            or start_offset is None
            or end_offset is None
        ):
            return None

        return StoryTextLocation(
            start=start,
            end=end,
            start_segment=start_segment,
            end_segment=end_segment,
            start_offset=start_offset,
            end_offset=end_offset,
        )