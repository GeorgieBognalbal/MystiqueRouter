from rich.console import Console


_console = Console()


def thinking():
    """Return a managed Rich status that clears when the request finishes."""
    return _console.status("Mystique is thinking...", spinner="dots")
