"""Stable serialization for the existing UI and selector fingerprints."""
import ast


def dump_ui_ast(value: object) -> str:
    """Match the pinned compact AST format, regardless of Python's dump defaults."""
    if isinstance(value, ast.AST):
        fields = []
        for name, child in ast.iter_fields(value):
            # Python 3.12 prints empty list fields, 3.13+ omits them. An actual
            # empty list literal remains an ast.List node with its own context.
            if isinstance(child, list) and not child:
                continue
            # Omit absent optional fields, but retain explicit Constant(value=None).
            if child is None and getattr(type(value), name, ...) is None:
                continue
            fields.append(f"{name}={dump_ui_ast(child)}")
        return f"{type(value).__name__}({', '.join(fields)})"
    if isinstance(value, list):
        return "[" + ", ".join(dump_ui_ast(item) for item in value) + "]"
    return repr(value)
