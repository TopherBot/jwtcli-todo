# jwtcli‑todo

A minimal command‑line todo list application that is secured with JSON Web Tokens (JWT). It showcases:

- **Pydantic‑typed configuration** (`Settings` class)
- **JWT verification** using a secret key
- **Typed, clean Python code** with `argparse`
- A single‑file implementation suitable for learning or quick prototyping.

## Prerequisites

```bash
python -V   # 3.9+ recommended
pip install pydantic[dotenv] pyjwt
```

## Usage

1. **Set the secret key** (default is `change_me`). It is recommended to override it via an environment variable:

```bash
export JWTCLI_TODO_SECRET_KEY='my_super_secret'
```

2. **Generate a JWT** for a user (e.g., `alice`). You can use any JWT library; here is an example with Python:

```python
import jwt, datetime, os
secret = os.getenv('JWTCLI_TODO_SECRET_KEY', 'change_me')
payload = {
    'sub': 'alice',            # subject / username
    'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=8)
}
print(jwt.encode(payload, secret, algorithm='HS256'))
```

3. **Run the CLI** – pass the token via the `--token` flag or the `JWTCLI_TODO_TOKEN` environment variable.

```bash
# Add a todo
python main.py add "Buy milk" --token <YOUR_JWT>

# List todos
python main.py list --token <YOUR_JWT>

# Remove a todo by its index (starting at 1)
python main.py remove 1 --token <YOUR_JWT>
```

## Configuration

The tool reads configuration from environment variables (or a `.env` file) using Pydantic:

- `JWTCLI_TODO_DATA_PATH` – path to the JSON file storing todos (default: `todos.json`).
- `JWTCLI_TODO_SECRET_KEY` – secret key for JWT verification.

## License

MIT – see the `LICENSE` file if you add one.
