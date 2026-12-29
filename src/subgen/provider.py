from dataclasses import dataclass
from pathlib import Path
from base64 import b64decode
from urllib.parse import unquote

from .outbound import create_outbound, create_direct_outbound

import requests
import re
import json


if not (sub_dir_path := Path('subscription')).exists():
    sub_dir_path.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True, slots=True, kw_only=True)
class Provider:
    title: str
    dashboard: str
    pattern: re.Pattern

    def load_subscription(self) -> list[tuple[str, str]]:
        if not (sub_file_path := sub_dir_path / f'{self.title}.raw').exists():
            sub_link = input(f'请输入{self.title}提供的订阅链接: ')
            print('获取订阅中...')
            raw_bytes = requests.get(sub_link, headers={
                'user-agent': 'Mozilla/5.0 (Wayland; Linux x86_64) subgen/0.1',
            }, timeout=(3, 10)).content
            sub_file_path.write_bytes(b64decode(raw_bytes))
            print(f'获取成功, 已将订阅保存至: {sub_file_path}')
        print('加载订阅中...')
        sub_text = sub_file_path.read_text(encoding='utf-8')
        subscription = self.filter_by_pattern_and_dedupe(sub_text.split())
        print('加载成功')
        return subscription


    def filter_by_pattern_and_dedupe(self, subscription: list[str]) -> list[tuple[str, str]]:
        valid_subscription = {}
        for sub_link in subscription:
            link, title = sub_link.split('#')
            if self.pattern.match(title := unquote(title)):
                valid_subscription[link] = title
        return [(title, link) for link, title in valid_subscription.items()]


    def parse_subscription(self, subscription: list[tuple[str, str]]):
        print('解析订阅中...')
        (outbounds := [create_direct_outbound()]).extend([
            create_outbound(title, link)
            for title, link in subscription
        ])
        sub_file_path = sub_dir_path / f'{self.title}.json'
        with open(sub_file_path, 'w', encoding='utf-8') as sub_file:
            json.dump([
                outbound.model_dump(exclude_none=True)
                for outbound in outbounds
            ], sub_file, ensure_ascii=False, indent=2)
        print(f'解析成功, 已将配置写入: {sub_file_path}')


    def __repr__(self) -> str:
        return f'{self.title}({self.dashboard})'


providers = (
    Provider(
        title='良心云',
        dashboard='https://良心云.cc/#/dashboard',
        pattern=re.compile(r'^.{2}\w+\d{2}(\|.+){2}$')
    ),
)

prompt = f'''
支持的提供商:
{
    '\n'.join((f'{idx}. {provider}' for idx, provider in enumerate(providers, 1)))
}
请选择提供商编号: '''.lstrip()


def select_provider() -> Provider:
    try:
        number = int(input(prompt))
    except ValueError:
        exit('请输入正确的提供商编号')
    if number < 1 or number > len(providers):
        exit(f'没有编号为 {number} 的提供商')
    return providers[number - 1]
