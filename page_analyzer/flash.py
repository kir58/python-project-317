from fastapi import Request


def flash(request: Request, message: str, category: str = "error") -> None:
    request.session.setdefault("_messages", []).append(
        {"message": message, "category": category}
    )


def get_flashed_messages(request: Request) -> list[dict]:
    return request.session.pop("_messages", [])