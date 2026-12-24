# Pipeline

This repository provides the official implementation of the data curation pipeline presented in the paper: ```Curating Clinical CT Data for Report Generation: An Open Pipeline and Multi-Model Evaluation```. The code enables the transformation of heterogeneous clinical CT volume–report pairs into a structured dataset annotated with binary anomaly labels. The evaluation code used in the publication can be found [here](https://github.com/MICAI-IMI-UzL/report-generation-evaluation).

![Proposed pipeline](figures/pipeline.png)


## General Setup
```bash
# clone repository
git clone https://github.com/MICAI-IMI-UzL/chestct-report-curation
cd chestct-report-curation
```

```bash
# create conda environment and install dependencies
conda create -n pipeline python=3.12 pip -y
conda activate pipeline
pip install -r requirements.txt
```

## Ollama Setup
```bash
# install ollama and verify installation
curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.9.6 sh
ollama --version
```

```bash
# start ollama server and run TranslateGemma on port 11434
# run both commands in separate tmux sessions
OLLAMA_HOST=127.0.0.1:11434 ollama serve
OLLAMA_HOST=localhost:11434 ollama run translategemma:27b
```

```bash
# start ollama server and run Llame 3.3 on port 11435
# run both commands in separate tmux sessions
OLLAMA_HOST=127.0.0.1:11435 ollama serve
OLLAMA_HOST=localhost:11435 ollama run llama3.3:70b
```

```bash
# verify endpoint availability
# successful response returns JSON containing the models available to each ollama instance
curl http://127.0.0.1:11434/api/tags
```

### Notes
- The two Ollama servers use different ports, allowing them to run independently.
- Verify that your machine has sufficient RAM or VRAM to run both models.
- Keep both Ollama servers running while executing the pipeline.

## Example Data

The file `data/input.csv` contains study IDs and example reports for 3 [CT-RATE](https://huggingface.co/datasets/ibrahimhamamci/CT-RATE/tree/main) studies. The reports are **synthetic**. They only illustrate the expected input format and do not describe the actual findings in the volumes.

The CT volumes are not included in this repository. To run the pipeline on the example data:

1. Request access to the [CT-RATE dataset](https://huggingface.co/datasets/ibrahimhamamci/CT-RATE/tree/main) on Hugging Face and accept its terms of use.
2. Download the 6 volumes corresponding to the 3 study IDs in `data/input.csv`.
3. Copy them into `data/volumes/`.

**IMPORTANT:** To process your own data, set the `input_csv` and `input_volume_filtering` parameters in the configuration file. The CSV file must follow the same format as `data/input.csv`. The id field in the csv file is a study identifier. Multiple volumes may belong to each study. Each volume path belonging to a study id must include the study id!

Specify pipeline parameters in the configuration file ```configs/config.yaml```.


## Run pipeline
```bash
# run the pipeline
python3 pipeline.py --config configs/config.yaml
```

Outputs will be stored in ```results/final/```, intermediate results for debugging in ```results/partial/```.