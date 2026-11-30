import json
import os
import unittest
from unittest.mock import patch

from langchain_core.messages import AIMessage

from generation import (
    MODEL_REQUEST_TIMEOUT_SECONDS,
    StudyMaterial,
    generate_study_material,
)


class GenerationTests(unittest.TestCase):
    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("generation.ChatGroq")
    @patch("generation.Groq")
    def test_recorded_audio_is_processed_as_structured_study_material(
        self,
        groq_class,
        model_class,
    ):
        expected = StudyMaterial(
            short_summary="Plants use light to make sugars.",
            summary_points=[f"Key point {index}" for index in range(5)],
            diagram=["Light", "Chlorophyll", "Glucose", "Oxygen"],
        )
        transcription_client = groq_class.return_value
        transcription_client.audio.transcriptions.create.return_value.text = (
            "Plants use light to make sugars."
        )
        model_class.return_value.invoke.return_value = AIMessage(
            content=json.dumps(expected.model_dump())
        )

        result = generate_study_material(
            "Photosynthesis",
            "YXVkaW8=",
            "audio/webm",
        )

        self.assertEqual(result["short_summary"], expected.short_summary)
        self.assertEqual(len(result["summary_points"]), 5)
        self.assertEqual(len(result["diagram"]), 4)
        prompt_messages = model_class.return_value.invoke.call_args.args[0]
        self.assertIn("one valid JSON object", prompt_messages[0].content)
        self.assertIn("Plants use light to make sugars.", prompt_messages[1].content)
        transcription_client.audio.transcriptions.create.assert_called_once_with(
            file=("recording.webm", b"audio"),
            model="whisper-large-v3-turbo",
            response_format="json",
        )
        self.assertEqual(model_class.call_args.kwargs["model"], "openai/gpt-oss-120b")
        model_class.return_value.with_structured_output.assert_not_called()
        self.assertEqual(
            model_class.call_args.kwargs["api_key"].get_secret_value(),
            "test-key",
        )
        model_class.assert_called_once()
        self.assertEqual(
            model_class.call_args.kwargs["timeout"],
            MODEL_REQUEST_TIMEOUT_SECONDS,
        )
        self.assertEqual(model_class.call_args.kwargs["max_retries"], 0)

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("generation.Groq")
    def test_empty_transcript_is_reported_instead_of_generating_empty_material(
        self,
        groq_class,
    ):
        groq_class.return_value.audio.transcriptions.create.return_value.text = "  "

        with self.assertRaisesRegex(RuntimeError, "empty transcript"):
            generate_study_material("Photosynthesis", "YXVkaW8=", "audio/webm")

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
    @patch("generation.ChatGroq")
    @patch("generation.Groq")
    def test_invalid_model_json_returns_an_actionable_error(
        self,
        groq_class,
        model_class,
    ):
        groq_class.return_value.audio.transcriptions.create.return_value.text = "Transcript."
        model_class.return_value.invoke.return_value = AIMessage(content="not JSON")

        with self.assertRaisesRegex(ValueError, "invalid JSON study material"):
            generate_study_material("Photosynthesis", "YXVkaW8=", "audio/webm")


if __name__ == "__main__":
    unittest.main()
