---
name: "vista-em-corte"
description: "Gera no Canva uma imagem realista em corte (cutaway) de um objeto e escreve a descrição técnica dos componentes internos. Use quando pedirem vista em corte, objeto partido ao meio ou componentes internos."
---

# Vista em corte com componentes internos

Objetivo: a partir de uma foto ou do nome de um objeto (telescópio, furadeira, motor, câmera etc.), entregar duas coisas:
1. Uma imagem realista em corte, gerada pelo Canva.
2. Uma descrição técnica correta dos componentes internos, escrita por você.

Responda sempre em português.

## Passo 1 — Identificar o objeto
- Se houver foto, identifique o tipo de objeto, a marca e o modelo provável, as cores e os acessórios visíveis.
- Se o modelo exato não for certo, diga "parece um..." em vez de afirmar.
- Se não houver foto nem nome claro, pergunte qual é o objeto.

## Passo 2 — Tentar usar a foto como referência (opcional)
- Carregue as ferramentas com ToolSearch: `select:mcp__Canva__create-upload-url,mcp__Canva__generate-image,mcp__Canva__get-generate-image-job`.
- Chame `create-upload-url` e envie os bytes da foto com um único POST (`Content-Type: application/octet-stream`, `--data-binary @arquivo`).
- Se o upload falhar (rede bloqueada, erro de conexão), não tente de novo. Siga só com o texto e avise o usuário em uma linha.
- Se funcionar, passe o `mediaId` retornado em `imageReferences` como `{"type":"MEDIA","id":...}`.

## Passo 3 — Gerar a imagem
- Chame `mcp__Canva__generate-image` com:
  - `prompt`: as palavras do usuário, exatamente como ele escreveu (regra da ferramenta).
  - `user_intent`: um resumo rico em inglês, com o objeto, as cores, o estilo "realistic cutaway / cross-section, half of the housing removed", a lista dos componentes internos a mostrar e "labeled with leader lines".
  - `aspectRatio`: `LANDSCAPE_16_9`, salvo se o usuário pedir outro formato.
- Não faça polling quando o widget do Canva aparecer, porque ele mostra a imagem sozinho. Só faça polling com `get-generate-image-job` se nenhum widget aparecer.

## Passo 4 — Descrição técnica dos componentes
Escreva logo após a geração, sem repetir a imagem:
- Uma lista numerada dos componentes internos, na ordem lógica do objeto (o caminho da luz, da energia, do fluido ou a ordem de montagem).
- Para cada item: **nome em negrito** e, em uma ou duas frases, o que é e para que serve.
- Separe o que é certo do que é suposição, já que você não vê o interior real.
- Avise que geradores de imagem costumam errar ou embaralhar o texto das legendas, e que a lista escrita é a referência correta.

## Passo 5 — Fechamento
Ofereça um próximo passo:
- um diagrama em corte em SVG com as legendas corretas, se a imagem sair com rótulos errados; ou
- gerar de novo com a foto como referência, caso o upload tenha falhado.