""" Translates reports to the specified target language """

import logging
import requests
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)


@log_execution
def report_translation(
    skip: bool,
    model_name: str,
    model_url: str,
    source_lang: str,
    source_lang_code: str,
    target_lang: str,
    target_lang_code: str,
    output_report_normalization: str,
    output_report_translation: str,
    **kwargs
    ):

    # load normalized reports
    assert Path(output_report_normalization).is_file(), f'Output from previous step does not exist: {output_report_normalization}'
    reports_normalized = pd.read_csv(output_report_normalization)
    
    if skip: # skip translating, e.g. if report language is already correct
        logging.info(f'Skipping report translation!')
        translation = reports_normalized.assign(report_translated=reports_normalized['report_normalized'])
        translation.to_csv(output_report_translation, index=False)
        return list(translation['id'])
    
    
    # load existing translations
    results, translated = [], []
    if Path(output_report_translation).is_file():
        # load from saved file
        translations = pd.read_csv(output_report_translation)
        translations = translations[translations["id"].isin(reports_normalized['id'])]
        logging.info(f'Loaded {len(translations)} / {len(reports_normalized)} translations from {output_report_translation}')

        # add existing translations to output
        results = list(translations.itertuples(index=False, name=None))
        translated = [id for (id, _, _) in results]
        # return if all reports are already translated
        if len(results) == len(reports_normalized):
            return translated
    

    base_prompt = (
    f"You are a professional {source_lang} ({source_lang_code}) to {target_lang} ({target_lang_code}) translator. "
    f"Your goal is to accurately convey the meaning and nuances of the original {source_lang} text while adhering "
    f"to {target_lang} grammar, vocabulary, and cultural sensitivities.\nProduce only the {target_lang} translation, "
    f"without any additional explanations or commentary. Please translate the following {source_lang} text into {target_lang}:\n\n\n"
    )

    # translate reports
    for _, row in tqdm(reports_normalized.iterrows(), total=len(reports_normalized)):
        id, report = row["id"], row["report_normalized"]
        # skip already translated reports
        if id in translated:
            continue

        payload = {
            "model": model_name,
            "prompt": base_prompt + report,
            "stream": False,
            "options": {"temperature": 0.0, "top_p": 1.0}
        }

        try:
            response = requests.post(model_url, json=payload)
            response = response.json()['response']
            results.append((id, report, response))
        except Exception as e:
            logging.info(f"Error: {e}")

    # save translations as csv and return
    logging.info(f'Saving translations to output path: {output_report_translation}')
    results = pd.DataFrame(results, columns=['id', 'report_normalized', 'report_translated'])
    results.to_csv(output_report_translation, index=False)
    return list(results['id'])
