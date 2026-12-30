from .provider import select_provider


def main() -> None:
    provider = select_provider() # 选择订阅提供商
    provider.generate_config() # 生成配置文件
