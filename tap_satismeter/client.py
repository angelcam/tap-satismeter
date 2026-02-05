"""REST client handling, including satismeterStream base class."""

from __future__ import annotations

import decimal
import sys
from typing import TYPE_CHECKING, Any

from singer_sdk.authenticators import APIKeyAuthenticator
from singer_sdk.helpers.jsonpath import extract_jsonpath
from singer_sdk.pagination import BaseAPIPaginator
from singer_sdk.streams import RESTStream

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override

if TYPE_CHECKING:
    from collections.abc import Iterable

    import requests
    from singer_sdk.helpers.types import Context


class SatisMeterPaginator(BaseAPIPaginator):
    """Paginator for SatisMeter API using cursor-based pagination."""

    def __init__(self) -> None:
        super().__init__(None)

    @override
    def get_next(self, response: requests.Response) -> str | None:
        data = response.json()
        page = data.get("page", {})
        if page.get("hasNextPage", False):
            return page.get("nextPageCursor")
        return None


class SatismeterStream(RESTStream):
    """Base stream class for SatisMeter."""

    records_jsonpath = "$.data[*]"

    @property
    @override
    def url_base(self) -> str:
        return "https://app.satismeter.com/api/v3"

    @property
    def project_id(self) -> str:
        return self.config["project_id"]

    @property
    @override
    def authenticator(self) -> APIKeyAuthenticator:
        return APIKeyAuthenticator(
            key="Authorization",
            value=f"Bearer {self.config.get('api_key')}",
            location="header",
        )

    @override
    def get_new_paginator(self) -> SatisMeterPaginator:
        return SatisMeterPaginator()

    @override
    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {}

        if next_page_token:
            params["pageCursor"] = next_page_token

        return params

    @override
    def parse_response(self, response: requests.Response) -> Iterable[dict]:
        yield from extract_jsonpath(
            self.records_jsonpath,
            input=response.json(parse_float=decimal.Decimal),
        )


class SatismeterIncrementalStream(SatismeterStream):
    """Base stream with incremental replication support."""

    replication_key = "created"

    @override
    def get_url_params(
        self,
        context: Context | None,
        next_page_token: Any | None,
    ) -> dict[str, Any]:
        params = super().get_url_params(context, next_page_token)

        start_value = self.get_starting_replication_key_value(context)
        if start_value:
            params["startDate"] = start_value

        params["pageSize"] = 100

        return params
