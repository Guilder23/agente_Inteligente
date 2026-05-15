import os

from dotenv import load_dotenv

from apps.whatsapp.services.cloud_api import send_text_message


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    load_dotenv(os.path.join(base_dir, ".env"))

    access_token = os.environ.get("WHATSAPP_ACCESS_TOKEN", "")
    phone_number_id = os.environ.get("WHATSAPP_PHONE_NUMBER_ID", "")
    api_version = os.environ.get("WHATSAPP_API_VERSION", "v25.0")

    to = os.environ.get("WHATSAPP_TO", "59177910962")
    body = os.environ.get("WHATSAPP_BODY", "Hola desde Python y Django 🚀")

    result = send_text_message(
        access_token=access_token,
        phone_number_id=phone_number_id,
        api_version=api_version,
        to=to,
        body=body,
    )

    print({"ok": result.ok, "status_code": result.status_code, "data": result.data})


if __name__ == "__main__":
    main()
