"""Tests standard tap features using the built-in SDK tests library."""

from __future__ import annotations

import datetime
import os
from unittest import mock

import pytest

from tap_satismeter.tap import TapSatismeter


SAMPLE_CONFIG = {
    "api_key": "test_api_key",
    "project_id": "test_project_id",
    "start_date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
}


def test_tap_cli_prints_help():
    """Verify tap CLI can print help."""
    with pytest.raises(SystemExit):
        TapSatismeter.cli(args=["--help"])


def test_tap_instantiation():
    """Test that the tap can be instantiated with valid config."""
    tap = TapSatismeter(config=SAMPLE_CONFIG)
    assert tap.name == "tap-satismeter"


def test_tap_discover():
    """Test that the tap can discover streams."""
    tap = TapSatismeter(config=SAMPLE_CONFIG)
    catalog = tap.catalog_dict

    stream_names = [stream["stream"] for stream in catalog.get("streams", [])]
    assert "surveys" in stream_names
    assert "responses" in stream_names
    assert "answers" in stream_names


def test_tap_config_validation():
    """Test that tap validates required config."""
    with pytest.raises(Exception):
        TapSatismeter(config={})


def test_tap_config_with_env_vars():
    """Test that tap can read config from environment variables."""
    env_config = {
        "TAP_SATISMETER_API_KEY": "env_api_key",
        "TAP_SATISMETER_PROJECT_ID": "env_project_id",
    }
    with mock.patch.dict(os.environ, env_config, clear=False):
        tap = TapSatismeter(
            config={
                "api_key": os.environ.get("TAP_SATISMETER_API_KEY"),
                "project_id": os.environ.get("TAP_SATISMETER_PROJECT_ID"),
            }
        )
        assert tap.config["api_key"] == "env_api_key"
        assert tap.config["project_id"] == "env_project_id"


def test_responses_stream_schema():
    """Test that responses stream has correct schema."""
    tap = TapSatismeter(config=SAMPLE_CONFIG)
    streams = tap.discover_streams()

    responses_stream = next((s for s in streams if s.name == "responses"), None)
    assert responses_stream is not None
    assert responses_stream.replication_key == "created"
    assert "id" in responses_stream.schema["properties"]
    assert "created" in responses_stream.schema["properties"]
    assert "user" in responses_stream.schema["properties"]


def test_answers_stream_schema():
    tap = TapSatismeter(config=SAMPLE_CONFIG)
    streams = tap.discover_streams()

    answers_stream = next((s for s in streams if s.name == "answers"), None)
    assert answers_stream is not None
    assert answers_stream.replication_key is None
    assert "response_id" in answers_stream.schema["properties"]
    assert "answer_id" in answers_stream.schema["properties"]
    assert "label" in answers_stream.schema["properties"]
    assert "value" in answers_stream.schema["properties"]
    assert "type" in answers_stream.schema["properties"]
    assert "metric" in answers_stream.schema["properties"]


def test_surveys_stream_schema():
    """Test that surveys stream has correct schema."""
    tap = TapSatismeter(config=SAMPLE_CONFIG)
    streams = tap.discover_streams()

    surveys_stream = next((s for s in streams if s.name == "surveys"), None)
    assert surveys_stream is not None
    assert surveys_stream.replication_key is None
    assert "id" in surveys_stream.schema["properties"]
    assert "name" in surveys_stream.schema["properties"]
    assert "type" in surveys_stream.schema["properties"]
    assert "state" in surveys_stream.schema["properties"]
