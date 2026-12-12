# Auditoria MODAVO — WordPress x inventário
Data da consulta: 2026-12-12

## Contagem verificada
- WordPress publicados: 29
- WordPress rascunhos: 23
- Total WordPress (publicados + rascunhos): 52
- Registros atualmente no `inventario.csv`: 146
- Diferença até a lista-alvo de 300: 154 registros ainda ausentes do inventário versionado.

## IDs publicados no WordPress
100, 98, 94, 93, 92, 91, 90, 89, 88, 87, 86, 85, 84, 83, 82, 81, 80, 79, 78, 77, 76, 75, 74, 73, 72, 63, 62, 61, 64.

## Rascunhos e referências de origem
| WordPress ID | Referência de origem (slug modavo-ref-NNN) |
|---:|---:|
| 146 | 97 |
| 147 | 101 |
| 145 | 58 |
| 143 | 27 |
| 144 | 99 |
| 141 | 200 |
| 142 | 15 |
| 139 | 157 |
| 140 | 159 |
| 138 | 156 |
| 136 | 205 |
| 137 | 126 |
| 135 | 154 |
| 133 | 152 |
| 134 | 153 |
| 132 | 150 |
| 131 | 148 |
| 130 | 146 |
| 129 | 45 |
| 128 | 68 |
| 127 | 199 |
| 126 | 206 |
| 124 | 137 |

## O que esta auditoria confirma
- A consulta direta ao WordPress confirma 29 publicados e 23 rascunhos.
- Os 23 rascunhos possuem referência interna explícita no slug e foram associados aos IDs indicados acima.
- A base versionada contém 146 registros, não 300.

## O que ainda NÃO está confirmado
- Não há, no inventário atual, 300 registros para conciliar.
- Os 29 publicados ainda precisam ser cruzados com a lista de origem por URL afiliada e/ou ID MLB.
- Não se deve considerar produto publicado apenas por título parecido.
- Não se deve declarar concluída a reconciliação dos 300 até recuperar os 154 registros ausentes e fechar o cruzamento por URL/MLB.

## Próxima execução
1. Recuperar os 154 produtos que faltam da lista original do Mercado Livre.
2. Cruzar os 29 publicados por URL afiliada original e ID MLB.
3. Classificar cada um dos 300: publicado, rascunho existente, duplicado, candidato não cadastrado ou dado não recuperado.
4. Preservar links alternativos e histórico.
5. Não publicar, excluir nem alterar status do WordPress nesta etapa.
