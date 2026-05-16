import argparse
import json
import os
from pathlib import Path
from typing import List, Any

import jwt
from pydantic import BaseSettings, Field, ValidationError


class Settings(BaseSettings):
    """Configuration loaded from environment variables or a .env file."""

    data_path: Path = Field(Path("todos.json"), description="File where todos are persisted")
    secret_key: str = Field(..., env="JWTCLI_TODO_SECRET_KEY", description="Secret for JWT verification")

    class Config:
        env_prefix = "JWTCLI_TODO_"
        case_sensitive = False


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        raise SystemExit(f"Configuration error: {exc}")


def verify_token(token: str, secret: str) -> dict:
    """Decode and validate a JWT. Returns the payload if valid, raises SystemExit otherwise."""
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise SystemExit("Token has expired.")
    except jwt.InvalidTokenError as e:
        raise SystemExit(f"Invalid token: {e}")


def load_todos(path: Path) -> List[str]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return [str(item) for item in data]
            raise ValueError
    except (json.JSONDecodeError, ValueError):
        raise SystemExit(f"Corrupted todo file at {path!s}.")


def save_todos(path: Path, todos: List[str]) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def cmd_add(todos: List[str], args: argparse.Namespace) -> None:
    todos.append(args.text)
    print(f"Added todo: {args.text}")


def cmd_list(todos: List[str], _: argparse.Namespace) -> None:
    if not todos:
        print("No todos yet.")
        return
    for idx, item in enumerate(todos, start=1):
        print(f"{idx}. {item}")


def cmd_remove(todos: List[str], args: argparse.Namespace) -> None:
    index = args.index - 1
    if 0 <= index < len(todos):
        removed = todos.pop(index)
        print(f"Removed todo: {removed}")
    else:
        print(f"Invalid index: {args.index}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="jwtcli‑todo – a tiny JWT‑protected todo CLI")
    parser.add_argument("--token", help="JWT token (overrides JWTCLI_TODO_TOKEN env var)")
    sub = parser.add_subparsers(dest="command", required=True)

    add_parser = sub.add_parser("add", help="Add a new todo item")
    add_parser.add_argument("text", help="The todo text")
    add_parser.set_defaults(func=cmd_add)

    list_parser = sub.add_parser("list", help="List all todo items")
    list_parser.set_defaults(func=cmd_list)

    rm_parser = sub.add_parser("remove", help="Remove a todo by its number")
    rm_parser.add_argument("index", type=int, help="1‑based index of the todo to remove")
    rm_parser.set_defaults(func=cmd_remove)

    return parser


def main() -> None:
    settings = load_settings()
    parser = build_parser()
    args = parser.parse_args()

    token = args.token or os.getenv("JWTCLI_TODO_TOKEN")
    if not token:
        raise SystemExit("A JWT token is required via --token or JWTCLI_TODO_TOKEN env var.")

    payload = verify_token(token, settings.secret_key)
    # For this tiny demo we only require a 'sub' claim.
    if "sub" not in payload:
        raise SystemExit("Token missing required 'sub' claim.")

    todos = load_todos(settings.data_path)
    args.func(todos, args)
    save_todos(settings.data_path, todos)


if __name__ == "__main__":
    main()
