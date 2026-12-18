# App dos Livros Akáshicos

Gera o livro completo em PDF (cálculos automáticos + texto escrito pela API do Claude).

## Como funciona
1. A cliente paga (Revolut). Crias um código em /admin?key=A_TUA_CHAVE e envias-lho.
2. Ela abre a página, põe o código e os dados, e ao fim de 10 a 20 minutos descarrega o PDF.
3. Cada código só serve uma vez. Se a geração falhar, o código é reposto.

## Variáveis de ambiente (nunca no código)
- ANTHROPIC_API_KEY: a tua chave da consola da Anthropic
- ADMIN_KEY: palavra-passe longa para a página de códigos
- DATA_DIR: pasta persistente (ex. /data) onde ficam os códigos
- MAPAPP_MODEL: opcional (por omissão claude-sonnet-5-5)
- MAPAPP_AUTORA: assinatura da carta (por omissão Sílvia Palma)
- MAPAPP_TITULO: título na capa
- MAPAPP_DRY=1: modo de teste, texto falso, sem gastar nada

## Pôr online (Render, Fly.io, Railway...)
Serviço Docker a partir desta pasta (Dockerfile incluído), com disco persistente em /data e as variáveis acima. Uma só instância (os trabalhos correm em memória), cerca de 1 GB de RAM.

## No blog
Blogger e WordPress.com muitas vezes bloqueiam iframes. O mais seguro é um botão ou link "Gerar o meu livro" para o endereço da app.

## Privacidade (RGPD)
Os dados de nascimento e o texto livre vão para a API da Anthropic para escrever o livro. O PDF é apagado do servidor ao fim de 24 horas (KEEP_HOURS) e os dados do formulário não são guardados. Mantém a caixa de consentimento e põe uma política de privacidade no blog.

## Custos
Cerca de 1 € por livro (confirma os preços na consola da Anthropic e define um limite mensal lá).

## Testar localmente
MAPAPP_DRY=1 ADMIN_KEY=abc python -m flask --app app run
