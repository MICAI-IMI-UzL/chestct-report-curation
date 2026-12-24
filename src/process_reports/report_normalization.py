""" Normalizes report texts by replacing special characters, redundant spaces, ... """

import re
import logging
import pandas as pd
from pathlib import Path
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)


def clean_report(report):
    # remove text in parentheses
    report = re.sub(r'\s*\([^)]*\)', '', report)
    # remove characters repeated more than three times consecutively
    report = re.sub(r'(.)\1{3,}', '', report)
    # replace enumeration hyphens with periods if there are 4 or more hyphens
    if report.count(' - ') >= 4:
        report = re.sub(r'\s-\s', '. ', report)
    # remove leading and trailing whitespace
    return report.strip()


@log_execution
def report_normalization(
    input_csv: str,
    skip: bool,
    output_report_normalization: str,
    **kwargs
    ):

    # sanity checks
    assert Path(input_csv).is_file(), f'Input file: {input_csv} does not exist'
    assert Path(input_csv).suffix.lower() == ".csv", f'Input file {input_csv} is not a csv file'
    # load data
    data = pd.read_csv(input_csv)
    # additional sanity checks
    assert list(data.columns) == ['id', 'report'], f'Input csv {input_csv} must only contain columns ["id", "report"]'
    assert data['id'].is_unique, f'Duplicate ids detected in {input_csv}'
    Path(output_report_normalization).parent.mkdir(exist_ok=True, parents=True)

    if skip:
        logging.info(f'Skipping report normalization, saving unaltered reports to {output_report_normalization}')
        data.columns = ['id', 'report_normalized']
        data.to_csv(output_report_normalization, index=False)
        return list(data['id'])

    # apply the cleaning function to the report column
    data.columns = ['id', 'report_normalized']
    data['report_normalized'] = data['report_normalized'].apply(clean_report)
    logging.info(f'Saving normalized reports to {output_report_normalization}')
    data.to_csv(output_report_normalization, index=False)
    return list(data['id'])