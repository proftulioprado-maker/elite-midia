# Modelos visuais da @agenciaelitedigitalpro

Identidade (igual aos posts de 09/12): fundo grafite (#222931 → #111419) com grade sutil e brilho laranja no canto superior direito; laranja #F7610A; branco; cinza #A5AAB4; fonte Poppins (Bold/Medium/Regular); logo `marca/logo-elite-horizontal.png` no rodapé; caixas "DICA DE OURO" com borda laranja.

Gerador único: `python3 elite/modelos/elite_engine.py spec.json PASTA_SAIDA` (rodar a partir da raiz do repositório). Precisa de Pillow, numpy, ffmpeg e Poppins em /usr/share/fonts/truetype/google-fonts/ (se faltar, baixe do repositório oficial google/fonts no GitHub, pasta ofl/poppins).

- `carrossel`: capa + 3 a 8 slides de conteúdo + slide final automático "Siga para aprender mais @agenciaelitedigitalpro" (total de 5 a 10 imagens 1080x1350).
- `reel`: vídeo 1080x1920 de ~20 a 40 s (gancho → 3 a 6 cenas → "Siga para aprender mais"), trilha instrumental própria sintetizada no script (sem áudio de terceiros), barra de progresso e `capa.jpg`.
- `imagem`: post estático 1080x1350 com faixa "Siga @agenciaelitedigitalpro para aprender mais".

Exemplos de spec no topo do arquivo `elite_engine.py`. O script para com erro se o texto não couber; encurte e rode de novo.

Estratégia de conteúdo: 1ª linha/capa = ganho irrecusável (um benefício concreto e desejável); depois uma dica fantástica e prática que segura a pessoa até o fim; fechamento sempre pedindo para seguir o perfil para aprender mais.
