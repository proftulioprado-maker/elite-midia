# Modelos visuais da @rotina.musical

Identidade: fundo preto quente com degradê e brilho dourado; dourado #E2B248, branco #F5F2EB, cinza #A5A096; fonte Poppins (Bold/Medium/Regular); barras de equalizador douradas como enfeite; "@rotina.musical" em dourado no rodapé.
Emojis: Noto Color Emoji (tamanho 109, embedded_color=True), redimensionados.

- modelo_post_adivinhe.py: post 1080x1350 "Adivinhe a música" com 4 itens numerados.
- modelo_story_respostas.py: story 1080x1920 com as respostas.

Use estes arquivos como base de estilo para qualquer post novo (carrossel 1080x1350 por slide, story 1080x1920).

- modelo_reel_acerta_5s.py "TÍTULO" "ARTISTA": Reel 1080x1920 de 11s, sem música (áudio mudo), formato "Acerta em 5 segundos?" com contagem 5..1 e revelação aos 6s. O dono adiciona a música pelo app do Instagram.

- reel_engine.py spec.json saida.mp4: Reel 1080x1920 COM trilha instrumental própria (sintetizada no script, sem áudio de terceiros) e capa "-capa.jpg" ao lado (no quiz, capa sem a resposta). Formatos: "emojis" (adivinhe 1 música pelos emojis, 11s), "batalha" (A vs B, 10s), "fato" (Você sabia? com 2-4 frases checadas, 4s por frase + 4s). Exemplos de spec no topo do arquivo; mude "seed" para variar a trilha.
