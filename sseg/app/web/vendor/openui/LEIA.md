# OpenUI no SSEG.exe

`@openuidev/browser-bundle` 0.2.2 (MIT, LICENSE nesta pasta), de https://www.npmjs.com/package/@openuidev/browser-bundle.
Desenha o bloco `sseg-tabela` do chat (2.19.0). Os dados vêm de `sseg/scripts/dados/tabelas/`; o OpenUI só desenha.

**Uma alteração no pacote:** a Table mostrava 10 linhas por página (constante `aRr=10` logo depois do esquema
da `Col`). Trocado para `aRr=100`, para a tabela de exigências aparecer inteira (pedido do Átila, 04/12/2026).
Ao atualizar o pacote, refazer a troca e conferir que o texto `"action"]).optional()}),aRr=10` aparece uma vez só.
