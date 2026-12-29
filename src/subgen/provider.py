from dataclasses import dataclass
from pathlib import Path
from base64 import b64decode

import requests


if not (subs_dir_path := Path('subscription')).exists():
    subs_dir_path.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True, slots=True)
class Provider:
    title: str
    dashboard: str

    def load_subscription(self) -> list[str]:
        sub_file_path = subs_dir_path / f'{self.title}.raw'
        if not sub_file_path.exists():
            sub_link = input(f'请输入{self.title}提供的订阅链接: ')
            print('获取订阅中...')
            raw_bytes = requests.get(sub_link, headers={
                'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) subgen/0.1',
            }, timeout=(3, 10)).content
            sub_file_path.write_bytes(b64decode(raw_bytes))
            print(f'获取成功, 已将订阅保存至: {sub_file_path}')
        print('加载订阅中...')
        subscription = sub_file_path.read_text(encoding='utf-8').split()
        print('加载成功')
        return subscription


    def __repr__(self) -> str:
        return f'{self.title}({self.dashboard})'


providers = (
    Provider('良心云', 'https://良心云.cc/#/dashboard'),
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
