---
name: criar-marca
description: Registra o kit visual de uma marca (cores, fontes, logo, voz, tom e chamada pra ação) para as propagandas animadas do estúdio, e gera uma amostra com tudo aplicado. Use quando o usuário pedir uma propaganda/anúncio de uma empresa, produto ou cliente que ainda não está em marcas/, ou quando quiser ajustar a identidade visual de uma marca.
---

# Criar marca

Uma marca é `marcas/<id>/marca.json` (mais o logo, se houver) no projeto do usuário. Exemplo:
`${CLAUDE_PLUGIN_ROOT}/marcas/relampago/marca.json` (marca fictícia).

## Perguntas (só o que faltar)
1. Nome da marca e o que ela vende, pra quem.
2. Cores: peça o hex, um print do site/Instagram ou o logo. Se o usuário mandar imagem, leia as cores dela.
   Precisa de: `primaria` (cor da marca), `destaque` (palavras-chave e detalhes), `fundo` (claro, pra maioria das
   cenas); opcional `escura`, `amarela`, `verde`, `vermelha`.
3. Logo (PNG com fundo transparente, de preferência): copie pra `marcas/<id>/logo.png`.
4. Fonte: só se a fonte estiver instalada no computador (nome da família, ex. "Montserrat ExtraBold").
   Senão fica a padrão do estúdio.
5. Tom de voz (sério, divertido, direto) e chamada pra ação padrão ("Peça já", "Link na bio").
6. Voz: padrão Lendario Midias sociais; se quiser outra, use `vozes` e `voz-teste` (gasta só a frase —
   avise o custo antes).

## marca.json
```json
{
  "nome": "Padaria Exemplo",
  "descricao": "padaria de bairro, pães artesanais",
  "tom": "acolhedor e divertido",
  "cores": {"primaria": "#c8762b", "destaque": "#ffb703", "fundo": "#fff4e6", "escura": "#2b1d12"},
  "fonte_titulo": null, "fonte_corpo": null,
  "logo": "logo.png",
  "voz": null,
  "cta": "Peça já",
  "legenda": {"caixa": "baixa", "cor": "amarela", "ativa": null}
}
```
Regras: contraste bom (texto escuro em fundo claro e vice-versa); `destaque` diferente da `primaria`;
nunca invente logo nem copie marca de terceiros sem o usuário pedir que é dele/do cliente.

## Amostra
`python "${CLAUDE_PLUGIN_ROOT}/estudio/cli.py" marca <id>` → `marcas/<id>/preview.png` (etiqueta, título,
chat, lista, CTA e legenda com as cores da marca). **Olhe a imagem**, ajuste contraste/cores e mostre ao usuário.
Nos vídeos, use `"marca": "<id>"` no topo do video.json.
