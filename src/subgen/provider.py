from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Provider:
    title: str
    dashboard: str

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
