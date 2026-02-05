"""Stream type classes for tap-satismeter."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from singer_sdk import typing as th

from tap_satismeter.client import SatismeterIncrementalStream, SatismeterStream

if TYPE_CHECKING:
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
            "answers",
            th.ArrayType(
                th.ObjectType(
                    th.Property("label", th.StringType),
                    th.Property("id", th.StringType),
                    th.Property("value", th.CustomType({"type": ["string", "integer", "number"]})),
                    th.Property("type", th.StringType),
                    th.Property("metric", th.StringType),
                )
            ),
        ),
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
