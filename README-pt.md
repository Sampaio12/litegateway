# LiteGateway (Português)

> Um **API Gateway leve e sem dependências** em Python puro — roteamento, balanceamento de carga, limite de taxa, autenticação por chave de API, circuit breaker e métricas em um código pequeno e auditável.

## O que faz

Coloca vários serviços pequenos atrás de um único ponto de entrada: rotas por prefixo mais longo, balanceamento round-robin entre backends, rate limiting por token bucket (global e por rota), autenticação por `X-API-Key` ou Bearer com comparação em tempo constante, circuit breaker por rota e os endpoints embutidos `/__health` e `/__metrics`. Configuração em JSON validada, zero dependências além do Python 3.11+.

## Como rodar

```bash
python examples/echo_backend.py
python -m litegateway --config examples/config.json
curl http://127.0.0.1:8080/api/hello
python -m pytest -q   # 14 testes
```

## Licença

MIT © Marcelo Sampaio — ver [LICENSE](LICENSE).
