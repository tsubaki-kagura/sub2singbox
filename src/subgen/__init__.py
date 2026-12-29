from .provider import select_provider


def main() -> None:
    select_provider().generate_config()
