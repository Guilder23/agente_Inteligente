from __future__ import annotations

import re
from dataclasses import dataclass
from typing import BinaryIO
from typing import Any

import requests


_DIGITS_ONLY = re.compile(r"\D+")


def normalize_phone(value: str) -> str:
    """Normalize phone numbers to digits-only E.164 without '+'."""
    value = (value or "").strip()
    return _DIGITS_ONLY.sub("", value)


@dataclass(frozen=True)
class WhatsAppSendResult:
    ok: bool
    status_code: int
    data: dict[str, Any]


def _missing_config(*, access_token: str, phone_number_id: str) -> WhatsAppSendResult | None:
    if not access_token:
        return WhatsAppSendResult(
            ok=False,
            status_code=500,
            data={"error": "Falta WHATSAPP_ACCESS_TOKEN en el servidor (.env)"},
        )

    if not phone_number_id:
        return WhatsAppSendResult(
            ok=False,
            status_code=500,
            data={"error": "Falta WHATSAPP_PHONE_NUMBER_ID en el servidor (.env)"},
        )

    return None


def send_text_message(
    *,
    access_token: str,
    phone_number_id: str,
    to: str,
    body: str,
    api_version: str = "v25.0",
    timeout_seconds: int = 20,
) -> WhatsAppSendResult:
    missing = _missing_config(access_token=access_token, phone_number_id=phone_number_id)
    if missing:
        return missing

    normalized_to = normalize_phone(to)
    if not normalized_to:
        return WhatsAppSendResult(
            ok=False,
            status_code=400,
            data={"error": "El campo 'to' es inválido"},
        )

    body = (body or "").strip()
    if not body:
        return WhatsAppSendResult(
            ok=False,
            status_code=400,
            data={"error": "El mensaje (body) no puede estar vacío"},
        )

    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": normalized_to,
        "type": "text",
        "text": {"body": body},
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout_seconds)
    except requests.RequestException as exc:
        return WhatsAppSendResult(
            ok=False,
            status_code=502,
            data={"error": "No se pudo conectar con WhatsApp Cloud API", "details": str(exc)},
        )

    try:
        data = response.json()
    except ValueError:
        data = {"error": "Respuesta no-JSON desde la API", "text": response.text}

    ok = 200 <= response.status_code < 300
    return WhatsAppSendResult(ok=ok, status_code=response.status_code, data=data)


def upload_media(
    *,
    access_token: str,
    phone_number_id: str,
    file_name: str,
    file_obj: BinaryIO,
    content_type: str,
    api_version: str = "v25.0",
    timeout_seconds: int = 60,
) -> WhatsAppSendResult:
    missing = _missing_config(access_token=access_token, phone_number_id=phone_number_id)
    if missing:
        return missing

    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/media"

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    data = {
        "messaging_product": "whatsapp",
    }

    files = {
        "file": (file_name, file_obj, content_type),
    }

    try:
        response = requests.post(url, headers=headers, data=data, files=files, timeout=timeout_seconds)
    except requests.RequestException as exc:
        return WhatsAppSendResult(
            ok=False,
            status_code=502,
            data={"error": "No se pudo conectar con WhatsApp Cloud API (upload media)", "details": str(exc)},
        )

    try:
        resp_data = response.json()
    except ValueError:
        resp_data = {"error": "Respuesta no-JSON desde la API", "text": response.text}

    ok = 200 <= response.status_code < 300
    return WhatsAppSendResult(ok=ok, status_code=response.status_code, data=resp_data)


def send_image_message(
    *,
    access_token: str,
    phone_number_id: str,
    to: str,
    media_id: str,
    caption: str = "",
    api_version: str = "v25.0",
    timeout_seconds: int = 20,
) -> WhatsAppSendResult:
    missing = _missing_config(access_token=access_token, phone_number_id=phone_number_id)
    if missing:
        return missing

    normalized_to = normalize_phone(to)
    if not normalized_to:
        return WhatsAppSendResult(ok=False, status_code=400, data={"error": "El campo 'to' es inválido"})

    media_id = (media_id or "").strip()
    if not media_id:
        return WhatsAppSendResult(ok=False, status_code=400, data={"error": "media_id requerido"})

    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    image_obj: dict[str, Any] = {"id": media_id}
    caption = (caption or "").strip()
    if caption:
        image_obj["caption"] = caption

    payload = {
        "messaging_product": "whatsapp",
        "to": normalized_to,
        "type": "image",
        "image": image_obj,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout_seconds)
    except requests.RequestException as exc:
        return WhatsAppSendResult(
            ok=False,
            status_code=502,
            data={"error": "No se pudo conectar con WhatsApp Cloud API", "details": str(exc)},
        )

    try:
        data = response.json()
    except ValueError:
        data = {"error": "Respuesta no-JSON desde la API", "text": response.text}

    ok = 200 <= response.status_code < 300
    return WhatsAppSendResult(ok=ok, status_code=response.status_code, data=data)


def send_document_message(
    *,
    access_token: str,
    phone_number_id: str,
    to: str,
    media_id: str,
    caption: str = "",
    filename: str = "",
    api_version: str = "v25.0",
    timeout_seconds: int = 20,
) -> WhatsAppSendResult:
    missing = _missing_config(access_token=access_token, phone_number_id=phone_number_id)
    if missing:
        return missing

    normalized_to = normalize_phone(to)
    if not normalized_to:
        return WhatsAppSendResult(ok=False, status_code=400, data={"error": "El campo 'to' es inválido"})

    media_id = (media_id or "").strip()
    if not media_id:
        return WhatsAppSendResult(ok=False, status_code=400, data={"error": "media_id requerido"})

    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    doc_obj: dict[str, Any] = {"id": media_id}
    caption = (caption or "").strip()
    if caption:
        doc_obj["caption"] = caption
    filename = (filename or "").strip()
    if filename:
        doc_obj["filename"] = filename

    payload = {
        "messaging_product": "whatsapp",
        "to": normalized_to,
        "type": "document",
        "document": doc_obj,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout_seconds)
    except requests.RequestException as exc:
        return WhatsAppSendResult(
            ok=False,
            status_code=502,
            data={"error": "No se pudo conectar con WhatsApp Cloud API", "details": str(exc)},
        )

    try:
        data = response.json()
    except ValueError:
        data = {"error": "Respuesta no-JSON desde la API", "text": response.text}

    ok = 200 <= response.status_code < 300
    return WhatsAppSendResult(ok=ok, status_code=response.status_code, data=data)
