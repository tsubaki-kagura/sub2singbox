from .provider import select_provider


def main() -> None:
    provider = select_provider() # 选择提供商
    print(provider)
