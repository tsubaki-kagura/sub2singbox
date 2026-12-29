from .provider import select_provider


def main() -> None:
    provider = select_provider() # 选择提供商
    subscription = provider.load_subscription() # 加载订阅
    provider.parse_subscription(subscription) # 解析订阅
