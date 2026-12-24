""" Assigns report senteces to predefined organs using a locally hosted LLM """

import json
import logging
import requests
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from prompts.constants import REGIONS
from src.utils.helpers import log_execution
from src.utils.helpers import get_numbered_sentences


logger = logging.getLogger(__name__)



@log_execution
def report_region_extraction(
    model_name: str,
    model_url: str,
    prompt_region_extraction: str,
    output_report_translation: str,
    output_region_extraction: str,
    **kwargs
    ):
    
    # load translated reports
    assert Path(output_report_translation).is_file(), f'Output from previous step does not exist: {output_report_translation}'
    reports_translated = pd.read_csv(output_report_translation)
    
    # load existing region reports
    predictions, predicted, errors = [], [], 0
    if Path(output_region_extraction).is_file():
        # load from saved file
        regions = pd.read_csv(output_region_extraction)
        regions = regions[regions["id"].isin(reports_translated['id'])]
        logging.info(f'Loaded {regions['id'].nunique()} / {len(reports_translated)} region reports from {output_region_extraction}')

        # add existing region reports to output
        predictions = list(regions.itertuples(index=False, name=None))
        predicted = list(set([id for (id, _, _) in predictions]))
        # return if all reports are already translated
        if regions['id'].nunique() == len(reports_translated):
            return predicted

    
    # load prompt
    with open(prompt_region_extraction, encoding="utf-8") as f:
        BASE_PROMPT = f.read()
    
    # extract region reports
    for _, row in tqdm(reports_translated.iterrows(), total=len(reports_translated)):
        id, report = row["id"], row["report_translated"]
        # skip for existing predictions
        if id in predicted:
            continue

        # split report into sentences
        sentences, sentences_numbered = get_numbered_sentences(report)
        sentences_list_str = "\n".join(sentences_numbered)
        prompt = BASE_PROMPT.format(sentences_list=sentences_list_str)

        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.0,
                "top_p": 1.0
            },
            "format": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "idx": {
                            "type": "integer"
                        },
                        "region": {
                            "type": "string",
                            "enum": [
                                "Lung",
                                "Trachea and Bronchie",
                                "Mediastinum",
                                "Heart",
                                "Esophagus",
                                "Pleura",
                                "Bone",
                                "Thyroid",
                                "Breast",
                                "Abdomen",
                                "Others"
                            ]
                        }
                    },
                    "required": ["idx", "region"]
                }
            }
        }


        try:
            response = requests.post(model_url, json=payload)
            response = response.json()['response']
            output = json.loads(response)

            # ensure all input sentences present in output and no hallucinaitons occur
            valid = (sorted([el['idx'] for el in output]) == list(range(len(sentences))))
            if not valid:
                logging.info(f'Error for:\n{prompt}')
                logging.info(f'Output:\n{output}')
                errors +=1
                continue

        except Exception as e:
            logging.info(f"Error: {e}")
        
        # extract and concat sentences about each region
        for region in REGIONS:
            region_sentences = [sentences[el['idx']] for el in output if el['region'].lower() == region]
            region_sentences = ' '.join(region_sentences)
            if len(region_sentences) > 0:
                predictions.append((id, region, region_sentences))


    # save extracted region reports as csv and return
    logging.info(f'Number of errors: {errors}')
    logging.info(f'Saving region reports to output path: {output_region_extraction}')
    predictions = pd.DataFrame(predictions, columns=['id', 'Anatomy', 'Sentence'])
    predictions.to_csv(output_region_extraction, index=False)
    return list(predictions['id'].unique())
