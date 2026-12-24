""" Extracts binary anomaly labels from each report using a locally hosted LLM """

import json
import logging
import requests
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from src.utils.helpers import log_execution
from src.utils.helpers import get_numbered_sentences
from prompts.constants import FINDINGS, FINDING_DESCRIPTIONS

logger = logging.getLogger(__name__)



@log_execution
def report_label_extraction(
    model_name: str,
    model_url: str,
    prompt_label_extraction: str,
    output_report_translation: str,
    output_label_extraction: str,
    **kwargs
    ):
    
    # load translated reports
    assert Path(output_report_translation).is_file(), f'Output from previous step does not exist: {output_report_translation}'
    reports_translated = pd.read_csv(output_report_translation)

    # load existing labels
    predictions, predicted = [], []
    if Path(output_label_extraction).is_file():
        # load from saved file
        labels = pd.read_csv(output_label_extraction)
        labels = labels[labels["id"].isin(reports_translated['id'])]
        logging.info(f'Loaded {len(labels)} / {len(reports_translated)} labels from {output_label_extraction}')

        # add existing translations to output
        predictions = labels.to_dict(orient="records")
        predicted = [el['id'] for el in predictions]
        # return if all reports are already translated
        if len(predictions) == len(reports_translated):
            return predicted


    # load prompt
    with open(prompt_label_extraction, encoding="utf-8") as f:
        BASE_PROMPT = f.read()
    
    # extract labels
    for _, row in tqdm(reports_translated.iterrows(), total=len(reports_translated)):
        id, report = row["id"], row["report_translated"]
        # skip for existing predictions
        if id in predicted:
            continue

        # split report into sentences
        sentences, sentences_numbered = get_numbered_sentences(report)
        sentences_list_str = "\n".join(sentences_numbered)
        row_result = {"id": id}

        for finding in FINDINGS:
            descr = FINDING_DESCRIPTIONS[finding]['description']
            alts = FINDING_DESCRIPTIONS[finding]['typical_phrases']
            alts = ','.join(alts)
            
            prompt = BASE_PROMPT.format(
                finding=finding,
                description=descr,
                typical_phrases=alts,
                sentences_list=sentences_list_str
                )
            
            payload = {
                "model": model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.0,
                    "top_p": 1.0
                },
                "format": {
                    "type": "object",
                    "properties": {
                        "present": {"type": "boolean"},
                        "evidence": {"type": "integer"}
                    },
                    "required": ["present", "evidence"],
                    "additionalProperties": False
                }
            }

            try:
                response = requests.post(model_url, json=payload, timeout=240)
                response.raise_for_status()
                content = response.json()
                content = json.loads(content['response'])
            except Exception as e:
                print(f"Error on {id} | {finding}: {e}")
                content = {}

            # parse outputs
            present = content.get("present")
            evidence_idx = content.get("evidence")
            # store label and grounding
            row_result[finding] = int(bool(present))
            if 0 <= evidence_idx < len(sentences):
                evidence_sentence = sentences[evidence_idx]
            else:
                evidence_sentence = ""
            row_result[f"{finding}__evidence"] = evidence_sentence

        predictions.append(row_result)


    # save extracted labels as csv and return
    logging.info(f'Saving binary anomaly labels to output path: {output_label_extraction}')
    columns = ["id"] + FINDINGS + [f"{f}__evidence" for f in FINDINGS]
    labels = pd.DataFrame(predictions, columns=columns)
    labels.to_csv(output_label_extraction, index=False)
    return list(labels['id'])
