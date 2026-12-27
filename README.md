<p align="center"><img src="docs/images/banner.png" alt="OmniCrops: leaf disease check for 14 crops, from lab images to field photos"></p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-1B6B3A?logo=python&logoColor=white">
  <img alt="Django 5.2" src="https://img.shields.io/badge/Django-5.2_LTS-123524?logo=django&logoColor=white">
  <img alt="ONNX Runtime" src="https://img.shields.io/badge/ONNX_Runtime-CPU-4C7B3A?logo=onnx&logoColor=white">
  <img alt="Languages" src="https://img.shields.io/badge/Languages-English_%7C_বাংলা-F2B81C">
  <a href="../../actions/workflows/tests.yml"><img alt="Tests" src="../../actions/workflows/tests.yml/badge.svg"></a>
</p>

<p align="center">
  <b>Take a photo of a sick leaf. See what it may be. Know how far you can trust the answer.</b>
</p>

<p align="center">
  <a href="#try-it">Try it</a> |
  <a href="#what-it-does">What it does</a> |
  <a href="#results">Results</a> |
  <a href="#the-model">The model</a> |
  <a href="#how-it-is-built">How it is built</a> |
  <a href="#limits">Limits</a> |
  <a href="#cite">Cite</a>
</p>

This is the website of the paper **OmniCrops: A CNN-Transformer hybrid for multi-crop leaf disease classification, from lab images to field photos**. It runs the final model **OmniNet-LG** on a normal processor. No graphics card is needed.

![Home page](docs/images/home.png)

## Try it

### Live site

> **https://YOUR-SITE-ADDRESS** (the authors add the address here)

Open **Check a leaf** and press one of the three sample photos. No account is needed.

### In the browser with GitHub Codespaces

Press **Code**, then **Codespaces**, then **Create codespace on main**. The site opens by itself after a few minutes. You need a GitHub account.

### On your own computer

Linux or macOS with Python 3.10 or newer and about 1 GB of free memory:

```bash
git clone https://github.com/nafeesalmahadi/omnicrops-web.git
cd omnicrops-web
bash start.sh
```

The script installs the packages, downloads the model (236 MB) and starts the site at http://127.0.0.1:8000.

<details>
<summary><b>With Docker</b></summary>

```bash
docker build -t omnicrops .
docker run --rm -p 8000:8000 -e SECRET_KEY=try-it-locally -e HTTPS_ONLY=0 omnicrops
```

Then open http://127.0.0.1:8000. The container downloads the model at the first start.
</details>

## What it does

| | |
|---|---|
| **Checks leaves** | Up to five photos at once from the camera or the gallery, with a tool to trim the photo to one leaf |
| **Says how safe the answer is** | *Sure*, *sure but never tested in the field* or *not sure*. If it is not sure it gives no treatment advice |
| **Explains the answer** | Signs, cause, what to do now and how to prevent it. The three closest answers stand side by side |
| **Shows where the model looks** | It covers small parts of the photo one by one and measures how much the confidence falls |
| **Speaks two languages** | English and Bangla on every page, with an option to read the result aloud |
| **Protects photos** | Results are private. The place saved in a phone photo is removed. Users can delete everything |
| **Collects field photos** | With permission of the user and a label from an expert, ready to train the next model |
| **Works with other apps** | A small JSON interface for one photo at a time |

<p align="center"><img src="docs/images/result.png" alt="Result page"></p>
<p align="center"><img src="docs/images/phone.png" alt="Four pages on a phone, three in Bangla and one in dark mode"></p>

<p align="center"><img src="docs/images/parts.png" alt="Important parts of a corn leaf: the long spot stays bright"></p>

<sub>These answers come from the real OmniNet-LG model on lab photos of PlantVillage. In the last picture the bright parts are the ones that matter most for the answer.</sub>

## Results

Eight models were trained and tested under the same rules. The lab test has 3,487 PlantVillage images. The field test has 2,881 PlantDoc photos of 28 classes.

| Model | Parameters (million) | Lab accuracy | Field, no field photos in training | Field, with field photos in training |
|---|---:|---:|---:|---:|
| **OmniNet-LG (ours)** | 58.2 | 98.90% | **45.16%** | **78.34%** |
| ViT-Base | 85.8 | **99.23%** | 41.13% | 77.89% |
| OmniNet-CS | 59.0 | 98.64% | 44.95% | 77.40% |
| ConvNeXt-Tiny | 27.8 | 99.02% | 44.91% | 76.74% |
| OmniNet-EV | 29.4 | 98.32% | 38.60% | 73.00% |
| Swin-Tiny | 27.5 | 98.94% | 41.62% | 72.89% |
| EfficientNetV2-S | 20.2 | 98.48% | 33.63% | 68.41% |
| ResNet-50 | 23.6 | 93.89% | 24.68% | 42.94% |

<sub>Lab: mean of two runs. Field without field photos: two runs combined. Field with field photos: 3-fold test in which every photo was tested by a model that never saw it.</sub>

What we learned:

- **A high lab score says little about the field.** All eight models lose more than half of their accuracy.
- **Field photos help most.** About 130 of them raised the accuracy of OmniNet-LG by 16 points.
- **The best models are close.** Without field photos there is no clear difference between OmniNet-LG, ConvNeXt-Tiny and OmniNet-CS. With field photos there is none between OmniNet-LG, ViT-Base and OmniNet-CS.
- **Not every idea worked.** The leaf map of our model did not help on field photos.

## The model

![OmniNet-LG](docs/images/architecture.png)

OmniNet-LG joins ConvNeXt-Tiny and Swin-Tiny. The two exchange information between image regions through cross-attention. A small leaf map tells them where the leaf is.

<details>
<summary><b>Steps of the study</b></summary>

![Steps of the study](docs/images/methodology.png)
</details>

The file in this project was trained with field photos in a last step. Its confidence was corrected on field photos too. The site calls an answer safe from the limit in `model/model_info.json` (0.77). In our tests about nine of ten such answers were right.

## How it is built

```mermaid
flowchart LR
  A[Phone or computer] -->|photo| B[Django]
  B --> C{File is a real photo?}
  C -->|no| A
  C -->|yes| D[Photo hints: dark, blurry, small]
  D --> E[OmniNet-LG in ONNX Runtime]
  E --> F{Confidence above the limit?}
  F -->|yes| G[Answer with advice]
  F -->|no| H[Three closest answers and help for a new photo]
  G --> I[(Database)]
  H --> I
  I --> J[Expert checks the photo] --> K[Photos for the next training]
```

```text
config/                 settings and addresses
diagnosis/
  services/engine.py    runs the model, with the same photo steps as in training
  services/quality.py   hints about the photo
  services/parts.py     important parts of the photo
  knowledge.py          texts of the 38 classes in English and Bangla
  views.py, api.py      pages and JSON interface
  tests.py              automatic tests
templates/, static/     pages, styles and scripts, no outside services
locale/bn/              Bangla texts of the pages
model/                  model files (downloaded, not in Git)
deploy/, docs/          Azure setup and guides
```

**JSON interface**

```bash
curl -F "photo=@leaf.jpg" -F "crop=tomato" http://127.0.0.1:8000/api/v1/predict/
```

**Tests** (they run without the model file)

```bash
DEBUG=1 .venv/bin/python manage.py test
```

**Guides:** [Put it online on Azure](docs/AZURE.md) | [Guide for the owner of the site](docs/OWNER_GUIDE.md)

## Limits

- This is a research demo. It was not tested with farmers and it does not replace an agriculture officer.
- About one of five field photos can still get a wrong answer.
- Ten of the 38 classes were never tested on field photos. The site says so.
- The model always answers with one of its 38 classes, also for other plants.
- Naming the crop and trimming the photo were not part of the tests in the paper.
- The advice texts are general and an expert has not checked them yet.

## Cite

```bibtex
@unpublished{mahadi2026omnicrops,
  author = {Mahadi, Nafees Al and others},
  title  = {{OmniCrops}: A {CNN}-Transformer hybrid for multi-crop leaf disease classification, from lab images to field photos},
  note   = {Manuscript},
  year   = {2026}
}
```

**Data:** PlantVillage (Hughes and Salathé, 2015) and PlantDoc (Singh et al., 2020). **Font:** Anek, SIL Open Font License. **Contact:** use the contact page of the site or open an issue.
