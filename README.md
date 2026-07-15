# Chroma Key Script

Remove fundo verde (ou qualquer cor sólida) de imagens automaticamente, gerando PNGs com transparência real — sem precisar de Photoshop, seleção manual ou IA de detecção de objeto.

Funciona pelo mesmo princípio do chroma key de editores de vídeo (CapCut, Premiere, OBS): calcula a distância de cor de cada pixel em relação ao verde do fundo, em vez de tentar "adivinhar" onde está o sujeito.

## Por que não usar o "Remover fundo" do Photoshop?

Pra fundo de cor sólida e conhecida (chroma key), o método por cor é mais preciso e mais rápido:
- Não erra em ilustrações flat/vetoriais (a IA do Photoshop foi treinada pra fotos)
- Não deixa franja verde nem come partes brancas/cinzas do personagem
- Processa uma pasta inteira de uma vez, sem repetir cliques imagem por imagem

## Requisitos

- Python 3.8+
- Pillow
- numpy

```bash
pip install pillow numpy
```

## Uso

### Uma imagem só

```bash
python chroma_key.py entrada.jpg saida.png
```

Se rodar sem argumentos, usa nomes de arquivo padrão de exemplo.

### Uma pasta inteira (lote)

```bash
python chroma_key.py --pasta ./pasta_com_imagens ./pasta_de_saida
```

Processa todos os `.jpg`, `.jpeg` e `.png` da pasta de entrada e salva os resultados como `nome_sem_fundo.png` na pasta de saída.

## Como funciona

Para cada pixel, calcula o **excesso de verde**:

```
excesso_verde = G - max(R, B)
```

- **Fundo verde puro**: valor alto (G bem maior que R e B) → fica transparente
- **Personagem (preto, branco, cinza, cores neutras)**: R ≈ G ≈ B → valor perto de zero → fica opaco

Entre os dois extremos existe uma rampa suave (feather), evitando serrilhado na borda. Nos pixels de transição também é feita **supressão de spill**: o canal verde é reduzido pra eliminar a franja verde que sobra no contorno do desenho.

## Ajustando para outra cor de verde

Os parâmetros `low` e `high` (dentro da função `chroma_key`) controlam a rampa:

- `low` (padrão 10): abaixo disso, o pixel fica 100% opaco (é considerado personagem)
- `high` (padrão 100): acima disso, o pixel fica 100% transparente (é considerado fundo)

Se sobrar franja verde na borda → **diminua** `high`.
Se estiver "comendo" partes do personagem (sumindo pedaço do desenho) → **aumente** `low` e/ou `high`.

Exemplo chamando direto no código:

```python
from chroma_key import chroma_key
chroma_key("entrada.jpg", "saida.png", low=15, high=90)
```

## Limitações

- Feito para **fundo de cor sólida e uniforme** (chroma key clássico). Não é indicado para fotos com fundo natural/complexo — nesse caso, use uma ferramenta de detecção de sujeito (Photoshop, Remove.bg, etc.).
- Cada geração de imagem pode sair com um tom de verde ligeiramente diferente — vale conferir o resultado e recalibrar `low`/`high` se necessário.
