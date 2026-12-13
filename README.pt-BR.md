<div align="center">

# Dois Curtos e Um Longo

*Two Short, One Long* · [English](README.md)

**[Assistir ao curta](https://cortezmatheus.github.io/dois-curtos-e-um-longo/?lang=pt)** &nbsp; · &nbsp; [Baixar em 1080p](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/two-short-one-long-1080p.mp4) &nbsp; · &nbsp; [Abrir as 13 cenas](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/tag/v1.0.0)

[![Lume encosta um filamento de luz no visor de Bento. Clique para assistir.](docs/stills/05-wide.jpg)](https://cortezmatheus.github.io/dois-curtos-e-um-longo/?lang=pt)

**42 segundos &nbsp; · &nbsp; 1.008 quadros &nbsp; · &nbsp; 24 fps &nbsp; · &nbsp; Blender 5.2 LTS**

</div>

No fundo do mar, a bateria de Bento está acabando. Ele dá dois toques rápidos na lanterna e segura o botão no terceiro. Seis segundos depois, alguém responde.

Pedi ao Codex que abrisse o Blender e criasse uma animação. Acabamos planejando a história quadro a quadro, revendo gestos e acertando até a luz nos parafusos do capacete. Aqui estão a animação e o código que gera os personagens, as cenas e a música.

## Comece pelo encontro

Baixe [05-first-contact.blend](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/05-first-contact.blend) e abra no Blender 5.2 LTS. Vá até o quadro **40**. Na aba *Cena 3D* dá pra mexer na câmera, nos materiais e nos personagens. A aba *Fotograma* mostra a imagem final. As texturas e o áudio estão dentro do arquivo.

Pra gerar essa cena do zero, instale o Blender 5.2 LTS e o Python 3.11 ou mais recente. Em um ambiente virtual novo, execute

```sh
git clone https://github.com/cortezmatheus/dois-curtos-e-um-longo.git
cd dois-curtos-e-um-longo
python -m pip install -r requirements.txt
python recriar.py 05 --quadro
```

Abra o arquivo `work/curta/toqueV3.blend` ou a prévia em `work/curta/prova05/0040.png`. Se o programa não encontrar o Blender, indique o caminho do executável com `--blender`.

| Comando | O que gera |
| --- | --- |
| `python recriar.py --list` | Lista dos planos, nomes dos projetos e quadros de referência |
| `python recriar.py --som` | Música e efeitos em `work/curta/som-42.wav` |
| `python recriar.py 02b 05 11` | Três cenas editáveis |
| `python recriar.py --todos` | As 13 cenas, sem renderizar o filme |
| `python recriar.py --filme --threads 4` | Filme, clipes, fotogramas, cenas empacotadas e montagem |
| `python download.py 05 music` | Cópia pronta do encontro e da trilha |
| `python download.py --all` | Todos os materiais da versão 1.0.0, cerca de 2,33 GB |

O filme exige FFmpeg com libx264 e AAC, além do FFprobe. Reserve pelo menos 20 GB livres para o trabalho e várias horas para o render. Por padrão, o programa usa a CPU. Com uma placa NVIDIA compatível, acrescente `--device cuda`. Se o render parar, repita o mesmo comando. Para testar mudanças no código, use uma pasta nova, porque o programa reaproveita as cenas e os quadros válidos.

## Por trás da câmera

O projeto levou **19h55** da criação da pasta de pré-produção ao MP4 final, incluindo ajustes e pausas. Os tempos registrados pelo Blender nos 1.008 quadros somam **15h32 de render**. Usamos um Ryzen 7 5800X e uma GTX 1650 em momentos diferentes.

- [Caderno de direção em português](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/storyboard.zip) · extraia tudo e abra `index.html` pra ver os 12 estudos de imagem feitos com IA, prompts, animatic e o primeiro render 4K.
- [Tempos de cada gesto](work/curta/direcao.md) · [Iluminação do bronze](work/curta/refino.py) · [Movimentos da mão](work/curta/mecanica.py)
- [Partitura](work/farol_som.py) · [Instrumentos digitais](work/synthesis.py) · [Efeitos](work/curta/som.py)
- [Montagem do Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/edit.zip) · mantenha a pasta `Planos` ao lado de `Montagem.blend`.

## Créditos e licenças

Um filme de [@cortezmatheus](https://github.com/cortezmatheus), feito com o OpenAI Codex. O Blender Cycles renderizou a animação 3D localmente. O Python sintetizou a música e os efeitos.

O código está sob [GPL 3.0](LICENSE). O filme, os arquivos de cena, a arte, o áudio e a documentação estão sob [CC BY 4.0](LICENSE-ART.txt). Ao compartilhar ou adaptar, dê crédito a **Dois Curtos e Um Longo, de @cortezmatheus**, inclua links para [o projeto](https://github.com/cortezmatheus/dois-curtos-e-um-longo) e para [a licença](https://creativecommons.org/licenses/by/4.0/deed.pt-br) e indique suas alterações.
