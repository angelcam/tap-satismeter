"""Stream type classes for tap-satismeter."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from singer_sdk import typing as th

from tap_satismeter.client import SatismeterIncrementalStream, SatismeterStream

if TYPE_CHECKING:
    from collections.abc import Iterable

    from singer_sdk.helpers.types import Context


class SurveysStream(SatismeterStream):
    """Stream for SatisMeter surveys (campaigns)."""

    name = "surveys"
    primary_keys = ("id",)
    replication_key = None

    schema = th.PropertiesList(
        th.Property("id", th.StringType, required=True),
        th.Property("name", th.StringType),
        th.Property("type", th.StringType),
        th.Property("state", th.StringType),
    ).to_dict()

    @property
    def path(self) -> str:  # type: ignore[override]
        return f"/projects/{self.project_id}/campaigns"


class ResponsesStream(SatismeterIncrementalStream):
    """Stream for SatisMeter survey responses with incremental replication."""

    name = "responses"
    primary_keys = ("id",)
    replication_key = "created"

    schema = th.PropertiesList(
        th.Property("id", th.StringType, required=True),
        th.Property("project", th.StringType),
        th.Property("campaign", th.StringType),
        th.Property("created", th.DateTimeType),
        th.Property(
            "user",
            th.ObjectType(
                th.Property("id", th.StringType),
                th.Property("name", th.StringType),
                th.Property("email", th.StringType),
                th.Property("userId", th.StringType),
                th.Property("deleted", th.BooleanType),
                th.Property(
                    "traits",
                    th.ObjectType(
                        th.Property("createdAt", th.DateTimeType),
                        th.Property("email", th.StringType),
                        th.Property("name", th.StringType),
                        additional_properties=True,
                    ),
                ),
            ),
        ),
        th.Property(
            "device",
            th.ObjectType(
                th.Property("os", th.StringType),
                th.Property("type", th.StringType),
            ),
        ),
        th.Property("referrer", th.StringType),
        th.Property("method", th.StringType),
        th.Property("language", th.StringType),
    ).to_dict()

    @property
    def path(self) -> str:  # type: ignore[override]
        return f"/projects/{self.project_id}/responses"

    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        params = super().get_url_params(context, next_page_token)

        start_date = self.config.get("start_date")
        if start_date and "startDate" not in params:
            params["startDate"] = start_date

        return params

    def generate_child_contexts(
        self,
        record: dict,
        context: Context | None,
    ) -> Iterable[dict | None]:
        response_id = record.get("id")
        answers = record.get("answers", [])

        for answer in answers:
            yield {
                "response_id": response_id,
                "answer_id": answer.get("id"),
                "label": answer.get("label"),
                "value": answer.get("value"),
                "type": answer.get("type"),
                "metric": answer.get("metric"),
            }


class AnswersStream(SatismeterStream):
    name = "answers"
    primary_keys = ("response_id", "answer_id")
    replication_key = None

    parent_stream_type = ResponsesStream
    ignore_parent_replication_key = True
    state_partitioning_keys: list[str] = []

    schema = th.PropertiesList(
        th.Property("response_id", th.StringType, required=True),
        th.Property("answer_id", th.StringType, required=True),
        th.Property("label", th.StringType),
        th.Property("value", th.CustomType({"type": ["string", "integer", "number", "null"]})),
        th.Property("type", th.StringType),
        th.Property("metric", th.StringType),
    ).to_dict()

    @property
    def path(self) -> str:  # type: ignore[override]
        return ""

    def get_records(self, context: Context | None) -> Iterable[dict]:
        if context:
            yield dict(context)
