import re
import yaml
import logging
import requests
from pathlib import Path
from functools import wraps


logger = logging.getLogger(__name__)


def log_execution(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        logging.info(f"Starting step: {func.__name__}")

        result = func(*args, **kwargs)

        if func.__name__ in ['volume_filtering', 'volume_segmentation']:
            logging.info(f'Number of studies after running {func.__name__}: [{len(set([el['id'] for el in result]))}]')
        else:
            logging.info(f'Number of studies after running {func.__name__}: [{len(result)}]')
        logging.info(f"Successfully ran step: {func.__name__}\n")
        return result

    return wrapper



def validate_configuration(config):
    # log configuration
    logger.info("Running with config:")
    logger.info("\n%s", yaml.dump(config, sort_keys=False, default_flow_style=False))

    # check existence of input file
    if not Path(config['file_paths']['input_csv']).is_file():
        raise FileNotFoundError(f"input_csv not found: {config['input_csv']}")
    logger.info('Input csv file exists!')

    # check model endpoints 
    for params in (
            config['report_translation'],
            config['report_label_extraction'],
            config['report_region_extraction']
        ):
        url = params.get('model_url')
        
        if params.get('skip') or not url:
            continue

        try:
            requests.head(url, timeout=5)
        except requests.exceptions.RequestException:
            raise ConnectionError(f"Model URL not reachable: {url}") from None
        logger.info(f'Model endpoint: {url} is reachable!')


    # report filtering
    filt = config.get('report_filtering') or {}
    share = filt.get('relevant_words_share')
    if share is not None and not 0.0 <= share <= 1.0:
        raise ValueError(f"relevant_words_share must be in [0, 1], got {share}")
    if filt.get('relevant_words_count', 0) < 0:
        raise ValueError("relevant_words_count must be non-negative")

    # volume filtering: 3 positive values each, min <= max
    vf = config.get('volume_filtering') or {}
    min_size, max_size = vf.get('min_size'), vf.get('max_size')
    for key in ('min_size', 'max_size', 'max_spacing'):
        vec = vf.get(key)
        if vec is not None and (len(vec) != 3 or any(v <= 0 for v in vec)):
            raise ValueError(f"{key} must be 3 positive values, got {vec}")
    if min_size and max_size and any(a > b for a, b in zip(min_size, max_size)):
        raise ValueError(f"min_size {min_size} exceeds max_size {max_size}")

    # volume standardization
    vs = config.get('volume_standardization') or {}
    ts = vs.get('target_spacing')
    if ts is not None and (len(ts) != 3 or any(v <= 0 for v in ts)):
        raise ValueError(f"target_spacing must be 3 positive values, got {ts}")
    orient = vs.get('orientation_code')
    if orient is not None:
        chars = list(orient.upper())
        if len(chars) != 3 or any(sum(c in ax for c in chars) != 1 for ax in ('RL', 'AP', 'SI')):
            raise ValueError(f"invalid orientation_code: {orient!r}")
    print()
        


def get_numbered_sentences(text):
    """Split text into numbered sentences """
    if not isinstance(text, str):
        return []

    # split report into sentences
    text = text.strip()
    parts = re.split(r'(?<=[\.\?\!])\s+|\n+', text)
    sentences = [part.strip() for part in parts if part.strip()]

    # sentence numbering
    sentences_list = []
    for idx, sent in enumerate(sentences):
        # escape braces, avoid issues during prompt formatting
        s_escaped = sent.replace("{", "{{").replace("}", "}}")
        sentences_list.append(f"{idx}: {s_escaped}")
    return sentences, sentences_list
