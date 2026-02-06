"""SatisMeter tap class."""

from __future__ import annotations

import sys

from singer_sdk import Tap
from singer_sdk import typing as th

from tap_satismeter.streams import AnswersStream, ResponsesStream, SurveysStream

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override


class TapSatismeter(Tap):
    """Singer tap for SatisMeter."""

    name = "tap-satismeter"

    config_jsonschema = th.PropertiesList(
        th.Property(
            "api_key",
            th.StringType,
            required=True,
            secret=True,
            title="API Key",
            description="SatisMeter API key for authentication",
        ),
        th.Property(
            "project_id",
            th.StringType,
            required=True,
            title="Project ID",
            description="The SatisMeter project ID to fetch data from",
        ),
        th.Property(
            "start_date",
            th.DateTimeType,
            title="Start Date",
            description="ISO-8601 date for initial sync. Default is 30 days ago if not specified.",
        ),
    ).to_dict()

    @override
    def discover_streams(self) -> list:
        return [
            SurveysStream(self),
            ResponsesStream(self),
            AnswersStream(self),
        ]


if __name__ == "__main__":
    TapSatismeter.cli()
