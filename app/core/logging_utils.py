def format_tool_call(name: str, args: dict) -> str:
    """Pretty-prints a tool call the way it would read as Python code, e.g.
    search_employees(role='Backend Engineer', min_availability=20) instead
    of the raw dict repr name({'role': 'Backend Engineer', ...})."""

    rendered_args = ", ".join(f"{key}={value!r}" for key, value in args.items())
    return f"{name}({rendered_args})"
