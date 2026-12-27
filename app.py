import hmac
import os
import time
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from g4f.client import Client
from werkzeug.exceptions import HTTPException

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
app.json.ensure_ascii = False

API_KEY = os.getenv("API_KEY", "").strip()
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "60"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "5000"))

if REQUEST_TIMEOUT <= 0:
    raise ValueError("REQUEST_TIMEOUT must be a positive integer.")


def error_response(message, status_code, error_type="invalid_request_error", code=None):
    """Return an OpenAI-compatible error response."""
    return jsonify(
        {
            "error": {
                "message": message,
                "type": error_type,
                "param": None,
                "code": code,
            }
        }
    ), status_code


def is_authorized():
    """Validate the bearer token when API_KEY is configured."""
    if not API_KEY:
        return True

    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token.strip():
        return False

    return hmac.compare_digest(
        token.strip().encode("utf-8"),
        API_KEY.encode("utf-8"),
    )


def validate_messages(messages):
    """Validate and normalize text-based chat messages."""
    if not isinstance(messages, list) or not messages:
        raise ValueError("'messages' must be a non-empty array.")

    normalized = []

    for index, message in enumerate(messages):
        if not isinstance(message, dict):
            raise ValueError(f"messages[{index}] must be an object.")

        role = message.get("role")
        content = message.get("content")

        if role not in ("system", "user", "assistant"):
            raise ValueError(
                f"messages[{index}].role must be 'system', 'user', or 'assistant'."
            )

        if not isinstance(content, str) or not content.strip():
            raise ValueError(
                f"messages[{index}].content must be a non-empty string."
            )

        normalized.append({"role": role, "content": content})

    return normalized


@app.get("/health")
def health():
    """Report gateway availability without contacting upstream providers."""
    return jsonify(
        {
            "status": "ok",
            "service": "g4f-gateway-abill-v7",
            "default_model": DEFAULT_MODEL,
        }
    ), 200


@app.post("/v1/chat/completions")
def chat_completions():
    """Generate a chat completion through g4f."""
    if not is_authorized():
        response, status_code = error_response(
            "Invalid or missing API key.",
            401,
            "authentication_error",
            "invalid_api_key",
        )
        response.headers["WWW-Authenticate"] = "Bearer"
        return response, status_code

    if not request.is_json:
        return error_response(
            "Content-Type must be application/json.",
            415,
            code="unsupported_media_type",
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "Request body must be a valid JSON object.",
            400,
            code="invalid_json",
        )

    model = data.get("model", DEFAULT_MODEL)

    if not isinstance(model, str) or not model.strip():
        return error_response(
            "'model' must be a non-empty string.",
            400,
            code="invalid_model",
        )

    model = model.strip()

    try:
        messages = validate_messages(data.get("messages"))
    except ValueError as exc:
        return error_response(str(exc), 400, code="invalid_messages")

    stream = data.get("stream", False)

    if not isinstance(stream, bool):
        return error_response(
            "'stream' must be a boolean.",
            400,
            code="invalid_stream",
        )

    if stream:
        return error_response(
            "Streaming is not supported. Set 'stream' to false.",
            400,
            code="stream_not_supported",
        )

    options = {}

    if "temperature" in data:
        temperature = data["temperature"]

        if (
            isinstance(temperature, bool)
            or not isinstance(temperature, (int, float))
            or not 0 <= temperature <= 2
        ):
            return error_response(
                "'temperature' must be a number between 0 and 2.",
                400,
                code="invalid_temperature",
            )

        options["temperature"] = temperature

    if "max_tokens" in data:
        max_tokens = data["max_tokens"]

        if (
            isinstance(max_tokens, bool)
            or not isinstance(max_tokens, int)
            or max_tokens <= 0
        ):
            return error_response(
                "'max_tokens' must be a positive integer.",
                400,
                code="invalid_max_tokens",
            )

        options["max_tokens"] = max_tokens

    if "top_p" in data:
        top_p = data["top_p"]

        if (
            isinstance(top_p, bool)
            or not isinstance(top_p, (int, float))
            or not 0 <= top_p <= 1
        ):
            return error_response(
                "'top_p' must be a number between 0 and 1.",
                400,
                code="invalid_top_p",
            )

        options["top_p"] = top_p

    completion_id = f"chatcmpl-{uuid.uuid4().hex}"
    created = int(time.time())

    try:
        client = Client()
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            stream=False,
            timeout=REQUEST_TIMEOUT,
            **options,
        )

        choices = getattr(completion, "choices", None)

        if not choices:
            return error_response(
                "The upstream provider returned no choices.",
                502,
                "upstream_error",
                "empty_response",
            )

        choice = choices[0]
        message = getattr(choice, "message", None)
        content = getattr(message, "content", None)

        if not isinstance(content, str) or not content.strip():
            return error_response(
                "The upstream provider returned an empty response.",
                502,
                "upstream_error",
                "empty_response",
            )

        result = {
            "id": completion_id,
            "object": "chat.completion",
            "created": created,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": content,
                    },
                    "finish_reason": getattr(choice, "finish_reason", None) or "stop",
                }
            ],
        }

        usage = getattr(completion, "usage", None)

        if usage is not None:
            token_counts = {}

            for field in ("prompt_tokens", "completion_tokens", "total_tokens"):
                value = (
                    usage.get(field)
                    if isinstance(usage, dict)
                    else getattr(usage, field, None)
                )

                if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                    token_counts[field] = value

            if len(token_counts) == 3:
                result["usage"] = token_counts

        return jsonify(result), 200

    except TimeoutError:
        app.logger.warning("Upstream request timed out: %s", completion_id)
        return error_response(
            "The upstream provider timed out.",
            504,
            "upstream_error",
            "gateway_timeout",
        )

    except Exception:
        app.logger.exception("Upstream request failed: %s", completion_id)
        return error_response(
            "Unable to generate a response from the upstream provider.",
            502,
            "upstream_error",
            "provider_error",
        )


@app.errorhandler(HTTPException)
def handle_http_exception(exc):
    """Return JSON instead of Flask's default HTML error pages."""
    response, status_code = error_response(
        exc.description,
        exc.code or 500,
        "invalid_request_error" if (exc.code or 500) < 500 else "server_error",
        exc.name.lower().replace(" ", "_"),
    )

    for header, value in exc.get_headers():
        if header.lower() not in ("content-type", "content-length"):
            response.headers.add(header, value)

    return response, status_code


@app.errorhandler(Exception)
def handle_unexpected_exception(exc):
    """Avoid exposing internal error details to API clients."""
    app.logger.exception("Unexpected gateway error")
    return error_response(
        "An internal server error occurred.",
        500,
        "server_error",
        "internal_server_error",
    )


if __name__ == "__main__":
    if not API_KEY:
        app.logger.warning(
            "API_KEY is not configured. The chat endpoint is publicly accessible."
        )

    app.run(host=HOST, port=PORT, debug=False, threaded=True)