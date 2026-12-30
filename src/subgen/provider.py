from dataclasses import dataclass
from pathlib import Path
from base64 import b64decode
from urllib.parse import unquote
from typing import ClassVar

from .config import Config
from .outbound import (
    create_outbound,
    create_direct_outbound,
    create_urltest_outbound,
    create_selector_outbound,
    outbound_tag_mapping,
)

import requests
import re
import json
import random


@dataclass(frozen=True, slots=True, kw_only=True)
class Provider:
    sub_dir_path: ClassVar[Path] = Path('subscription')
    config_file_path: ClassVar[Path] = Path('templates/config.json')

    title: str
    dashboard: str
    pattern: re.Pattern


    # 加载订阅
    def load_subscription(self) -> dict[str, dict[str, str]]:
        if not (sub_file_path := Config.SUBSCRIPTIONS_DIRECTORY / f'{self.title}.raw').exists():
            self.fetch_remote_subscription(sub_file_path)
        print('加载订阅中...')
        sub_text = sub_file_path.read_text(encoding='utf-8')
        subscription = self.filter_and_dedupe(sub_text.split())
        print('加载成功')
        return subscription


    # 获取远程订阅
    def fetch_remote_subscription(self, sub_file_path: Path):
        sub_link = input(f'请输入{self.title}提供的订阅链接: ')
        print('获取订阅中...')
        raw_bytes = requests.get(sub_link, headers={
            'user-agent': 'Mozilla/5.0 (Wayland; Linux x86_64) subgen/0.1',
        }, timeout=(3, 10)).content
        sub_file_path.write_bytes(b64decode(raw_bytes))
        print(f'获取成功, 已将订阅保存至: {sub_file_path}')


    # 过滤无效订阅并去除重复订阅
    def filter_and_dedupe(self, subscription: list[str]) -> dict[str, dict[str, str]]:
        valid_subscription = {}
        for sub_link in subscription:
            link, title = sub_link.split('#')
            if matcher := self.pattern.match(title := unquote(title)):
                valid_subscription.setdefault(matcher['region'], {})[link] = title
        return {
            region: {
                title: link
                for link, title in link_and_title.items()
            }
            for region, link_and_title in valid_subscription.items()
        }


    # 解析订阅
    def parse_subscription(self, subscription: dict[str, dict[str, str]]):
        print('解析订阅中...')
        outbounds, urltest_outbound_tags = [create_direct_outbound()], []
        for region, title_and_link in subscription.items():
            urltest_outbound = create_urltest_outbound(outbound_tag_mapping[region])
            urltest_outbound_tags.append(urltest_outbound.tag)
            outbounds.append(urltest_outbound)
            for title, link in title_and_link.items():
                outbound = create_outbound(title, link)
                urltest_outbound.outbounds.append(outbound.tag)
                outbounds.append(outbound)
        selector_outbound = create_selector_outbound(random.choice(urltest_outbound_tags))
        selector_outbound.outbounds.extend(urltest_outbound_tags)
        outbounds.append(selector_outbound)
        sub_file_path = Config.SUBSCRIPTIONS_DIRECTORY / f'{self.title}_config.json'
        with open(sub_file_path, 'w', encoding='utf-8') as sub_file:
            with open(Config.SUBSCRIPTION_TEMPLATE_FILE, encoding='utf-8') as template_file:
                template = json.load(template_file)
                template['outbounds'] = [
                    outbound.model_dump(exclude_none=True)
                    for outbound in outbounds
                ]
                json.dump(template, sub_file, ensure_ascii=False, indent=2)
        print(f'解析成功, 已将配置写入: {sub_file_path}')


    # 生成配置文件
    def generate_config(self):
        subscription = self.load_subscription()
        self.parse_subscription(subscription)


    def __repr__(self) -> str:
        return f'{self.title}({self.dashboard})'


providers = (
    Provider(
        title='良心云',
        dashboard='https://良心云.cc/#/dashboard',
        pattern=re.compile(r'^.{2}(?P<region>\w+?)(?:高速)?\d{2}(\|.+){2}$')
    ),
)

prompt = f'''
支持的提供商:
{
    '\n'.join((f'{idx}. {provider}' for idx, provider in enumerate(providers, 1)))
}
请选择提供商编号: '''.lstrip()


# 选择订阅提供商
def select_provider() -> Provider:
    if not Config.SUBSCRIPTIONS_DIRECTORY.exists():
        Config.SUBSCRIPTIONS_DIRECTORY.mkdir(parents=True, exist_ok=True)
        print(f'订阅缓存目录: {Config.SUBSCRIPTIONS_DIRECTORY} 已创建')
    try:
        number = int(input(prompt))
    except ValueError:
        exit('请输入正确的提供商编号')
    if number < 1 or number > len(providers):
        exit(f'没有编号为 {number} 的提供商')
    return providers[number - 1]
