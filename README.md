Classic Cartoonizer 
Um sistema determinístico de processamento digital de imagens (PDI) que converte fotografias em representações artísticas utilizando técnicas clássicas de visão computacional. Este projeto implementa cinco modalidades sem o uso de aprendizado de máquina: Detecção de Bordas, Quantização de Cores, Cartoon, HQ (meio-tom em P&B) e Pintura (pinceladas orientadas por gradiente).

 Visão Geral Técnica
O sistema aplica uma série de operadores clássicos de PDI para alcançar os efeitos artísticos desejados. Cada modalidade é construída a partir de um pipeline de operações modulares.

Pré-processamento: Aplicação de filtragem de mediana para suprimir ruído de impulso, preservando a nitidez das bordas.

Detecção de Bordas (Canny): Uma sequência que inclui suavização Gaussiana, cálculo de gradientes com o operador de Sobel, supressão de não-máximos e histerese com limiares adaptativos baseados na mediana da intensidade da imagem.

Morfologia Matemática: Operações de dilatação/erosão e suas composições (abertura/fechamento) para refinar a espessura e a continuidade das pinceladas e contornos.

Filtragem com Preservação de Bordas: Uso de filtragem bilateral para suavizar as transições de cores em regiões homogêneas sem borrar os contornos.

Quantização de Cores: Algoritmo k-means aplicado no espaço de cores Lab, onde o parâmetro K controla o nível de abstração cromática.

Composição do Efeito Cartoon: Uma operação bitwise entre as bordas invertidas e a imagem quantizada para sobrepor contornos escuros em cores chapadas.

Efeito HQ: Combinação de bordas de alta sensibilidade com dithering ordenado (usando uma matriz de Bayer) para simular a aparência de impressões em meio-tom.

Efeito de Pintura: Geração determinística de pinceladas orientadas por gradiente em múltiplas escalas, que são acumuladas em um buffer para construir a imagem final.

 Estrutura do Projeto
O repositório está organizado de forma modular para separar lógica, dados e configuração.

Plaintext

cartoonizador/
├── data/
│   ├── entradas/          # Imagens de entrada
│   └── saidas/            # Resultados do processamento
├── src/
│   └── cartoonizer/
│       ├── __init__.py
│       ├── main.py        # CLI e menu interativo
│       ├── ops.py         # Operadores (bordas, morfologia, dither, etc.)
│       └── pipeline.py    # Encadeamento dos efeitos
├── config/
│   └── settings.json      # Presets e parâmetros (opcional)
├── .vscode/
│   └── launch.json        # Configurações de execução rápida (opcional)
├── requirements.txt
└── README.md
⚙️ Instalação e Configuração
Siga os passos abaixo para configurar o ambiente e instalar as dependências necessárias.

Pré-requisitos
Python 3.11+ (3.12 ou 3.13 recomendado)

Sistema Operacional: Windows 10/11, Linux ou macOS

pip atualizado

Ambiente Virtual e Dependências
Crie um ambiente virtual e instale os pacotes a partir do arquivo requirements.txt.

Windows (PowerShell):

PowerShell

# Criar e ativar o ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Atualizar o pip e instalar as dependências
pip install --upgrade pip
pip install -r requirements.txt
Linux/macOS (bash):

Bash

# Criar e ativar o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

# Atualizar o pip e instalar as dependências
pip install --upgrade pip
pip install -r requirements.txt
Instalação do OpenCV (se necessário)
Se o OpenCV não for instalado corretamente via requirements.txt, você pode instalá-lo manualmente:

Bash

# Versão com GUI
pip install opencv-contrib-python==4.10.0.84

# Ou versão headless (para servidores, sem GUI)
pip install opencv-contrib-python-headless
Preparar Diretórios de Dados
Crie as pastas para as imagens de entrada e saída.

Windows (PowerShell):

PowerShell

New-Item -ItemType Directory -Force -Path .\data\entradas
New-Item -ItemType Directory -Force -Path .\data\saidas
Linux/macOS (bash):

Bash

mkdir -p data/entradas data/saidas
Configuração Opcional com TypeScript/Node.js
Se o projeto utilizar um arquivo de configuração gerado externamente:

Bash

npm ci
npm run build  # Gera o arquivo config/settings.json
 Efeitos e Parâmetros
Cada efeito possui um pipeline específico e parâmetros-chave que podem ser ajustados.

1. Detecção de Bordas
Sequência: Imagem → Escala de Cinza → Filtro de Mediana → Canny Adaptativo → (Opcional) Dilatação.

Presets:

Simple: Limiares mais altos, resultando em menos bordas e traços finos.

Complete: Limiares mais baixos com dilatação, capturando mais detalhes com traços mais grossos.

Parâmetros Principais: canny_sigma (sensibilidade) e espessura_borda (tamanho do elemento estruturante para dilatação).

2. Quantização de Cores (k-means)
Sequência: Imagem → Filtro Bilateral → Conversão para Lab → k-means → Reconstrução → Conversão para BGR.

Presets:

Simple: K baixo (4-6) e suavização leve, para um efeito chapado.

Complete: K médio/alto (10-16) e suavização intensa, para preservar nuances.

Parâmetros Principais: k_cores, bilateral_d, bilateral_sigma_c, bilateral_sigma_s.

3. Cartoon (Composição Clássica)
Sequência: Imagem Quantizada + Bordas Canny Invertidas → bitwise_and para sobrepor contornos escuros.

Parâmetros Principais: k_cores, canny_sigma, espessura_borda.

4. HQ (Preto e Branco com Meio-tom)
Sequência: Bordas de alta sensibilidade → Escala de Cinza → (Opcional) Dithering Ordenado (Bayer) → Ajuste de contraste.

Parâmetros Principais: canny_sigma, espessura_borda, usar_halftone, halftone_n.

5. Pintura (Pinceladas Orientadas)
Sequência por escala: Suavização Gaussiana → Gradientes de Sobel (gx/gy) → Orientação do gradiente → Amostragem de pontos significativos → Traçado de linhas orientadas → Acumulação e normalização.

Parâmetros Principais: Listas de escalas (strokes_radii, strokes_steps, strokes_thresh, strokes_len) e stroke_jitter.

 Uso
O sistema pode ser operado através de um menu interativo ou diretamente pela linha de comando (CLI).

Menu Interativo
Para uma experiência guiada, execute o menu de texto interativo:

Bash

python src/cartoonizer/main.py
O menu oferece as seguintes opções:

Detecção de Bordas

Quantização de Cores

Efeito Cartoon

Estilo HQ

Efeito de Pintura

Conversão Completa (todos os estilos)

Sair

O fluxo típico é: selecionar uma opção → escolher uma ou mais imagens de data/entradas/ → selecionar um preset (quando aplicável) → aguardar o processamento → os resultados serão salvos em data/saidas/.

Exemplos de Linha de Comando (CLI)
Para automação e controle granular, utilize os argumentos da CLI.

Efeito Cartoon (cores chapadas + bordas finas):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo cartoon --k_cores 10 --canny_sigma 0.33 --espessura_borda 2
Detecção de Bordas (Simples):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo bordas --canny_sigma 0.70 --espessura_borda 1
Detecção de Bordas (Completa):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo bordas --canny_sigma 0.33 --espessura_borda 3
Quantização de Cores (Simples, K=6):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo quantizacao --k_cores 6 --bilateral_d 3 --bilateral_sigma_c 30 --bilateral_sigma_s 30
Efeito HQ com meio-tom (matriz de Bayer 8×8):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo hq --canny_sigma 0.25 --espessura_borda 2 --usar_halftone true --halftone_n 8
Efeito de Pintura (parâmetros padrão de múltiplas escalas):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo pintura
Processar todos os estilos para o mesmo conjunto de imagens:

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo all
Execução no VS Code (Opcional)
Configure o arquivo .vscode/launch.json para apontar para src/cartoonizer/main.py e inclua os argumentos desejados (ex: "--estilo", "<mode>"). Pressione F5 para iniciar a execução.

 Boas Práticas e Dicas
Use imagens de resolução moderada para equilibrar o tempo de execução e a qualidade. Para lotes grandes, considere redimensionar as imagens previamente.

Ajuste k_cores (quantização) e canny_sigma (bordas) de acordo com o conteúdo da imagem. Retratos geralmente funcionam bem com um K mais baixo, enquanto cenas urbanas detalhadas podem exigir um K mais alto e bordas "completas".

No efeito HQ, o parâmetro halftone_n controla a granularidade do meio-tom (valores mais altos resultam em pontos mais espaçados e regulares).

Para resultados reproduzíveis, fixe as sementes (seeds) em algoritmos com amostragem pseudoaleatória (como o de pintura).

 Limitações Conhecidas
Sensibilidade a Parâmetros: Imagens com características muito diferentes podem exigir ajuste fino dos parâmetros para resultados ótimos.

Processamento Sequencial: O processamento de grandes lotes é sequencial. Uma versão futura poderia integrar paralelização.

Métricas de Avaliação: Este projeto foca na avaliação visual. Métricas quantitativas como SSIM ou PSNR poderiam ser integradas em versões futuras para análises comparativas.

 Licença e Créditos
Este projeto é livre para uso educacional e acadêmico. Para uso comercial, por favor, credite o autor. O sistema foi estruturado como um baseline de PDI clássico, com ênfase na clareza técnica, modularidade e reprodutibilidade.

 Comandos de Instalação Rápida
Copie e cole o bloco de comandos correspondente ao seu sistema operacional para uma configuração rápida.

<details>
<summary><strong>Windows (PowerShell)</strong></summary>

PowerShell

# 1. Configurar ambiente e dependências
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

# 2. Configuração TypeScript (opcional)
npm ci
npm run build

# 3. Preparar diretórios
New-Item -ItemType Directory -Force -Path .\data\entradas
New-Item -ItemType Directory -Force -Path .\data\saidas

# 4. Executar
python src/cartoonizer/main.py
</details>

<details>
<summary><strong>Linux / macOS (bash)</strong></summary>

Bash

# 1. Configurar ambiente e dependências
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 2. Configuração TypeScript (opcional)
npm ci
npm run build

# 3. Preparar diretórios
mkdir -p data/entradas data/saidas

# 4. Executar
python src/cartoonizer/main.py
</details>