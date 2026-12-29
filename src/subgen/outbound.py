from pydantic import BaseModel, Field
from urllib.parse import urlsplit, parse_qs
from typing import cast

from .config import TLS, UTLS, Reality, Transport


class BaseOutbound(BaseModel):
    type: str
    tag: str


class UrltestOutbound(BaseOutbound):
    type: str = 'urltest'
    outbounds: list[str] = Field(default_factory=list)


class SelectorOutbound(UrltestOutbound):
    type: str = 'selector'
    tag: str = 'proxy-out'
    default: str


class VlessOutbound(BaseOutbound):
    type: str = 'vless'
    server: str
    server_port: int
    uuid: str
    flow: str | None = None
    tls: TLS
    transport: Transport | None = None


def parse_query(url_split_result):
    query, parse_result = parse_qs(url_split_result.query), {}
    for key, value in query.items():
        value = [item for item in value if item not in ('none', '0')]
        if len(value) and len(value) == 1:
            parse_result[key] = value[0]
    return parse_result


def create_direct_outbound():
    return BaseOutbound(type='direct', tag='direct-out')


def create_urltest_outbound(tag: str) -> UrltestOutbound:
    return UrltestOutbound(tag=tag)


def create_selector_outbound(default: str) -> SelectorOutbound:
    return SelectorOutbound(default=default)


def create_outbound(title: str, link: str) -> BaseOutbound:
    result = urlsplit(link)
    query = parse_query(result)
    match result.scheme:
        case 'vless':
            match query['type']:
                case 'tcp':
                    return VlessOutbound(
                        tag=title,
                        server=cast(str, result.hostname),
                        server_port=cast(int, result.port),
                        uuid=cast(str, result.username),
                        flow=query['flow'],
                        tls=TLS(
                            server_name=query['sni'],
                            utls=UTLS(fingerprint=query['fp']),
                            reality=Reality(
                                public_key=query['pbk'],
                                short_id=query['sid']
                            )
                        )
                    )
                case 'ws':
                    return VlessOutbound(
                        tag=title,
                        server=cast(str, result.hostname),
                        server_port=cast(int, result.port),
                        uuid=cast(str, result.username),
                        tls=TLS(
                            server_name=query['sni'],
                            utls=UTLS(fingerprint=query['fp'])
                        ),
                        transport=Transport(
                            type='ws',
                            path=query['path'],
                            headers={ 'Host': query['host'] }
                        )
                    )
                case _:
                    print(f'暂未支持 vless + {query['type']} 协议')
        case _:
            print(f'暂未支持 {result.scheme} 协议')
    return create_direct_outbound()


outbound_tag_mapping = {
    '香港': 'proxy-hk-out',
    '新加坡': 'proxy-sg-out',
    '日本': 'proxy-jp-out',
    '美国': 'proxy-us-out',
    '英国伦敦': 'proxy-uk-out',
    '台湾': 'proxy-tw-out'
}
