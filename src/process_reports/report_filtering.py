""" Filters reports based on length and relevance (mention of regions) """

import logging
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)



@log_execution
def report_filtering(
        word_count_min: int,
        relevant_regions: list,
        relevant_words_share_min: float,
        skip: bool,
        output_report_translation: str,
        output_region_extraction: str,
        output_report_filtering: str,
        **kwargs
        ):
    
    # sanity checks
    assert Path(output_report_translation).is_file(), f'File {output_report_translation} not found'
    assert Path(output_region_extraction).is_file(), f'File {output_region_extraction} not found'
    # load data
    reports_translated = pd.read_csv(output_report_translation)
    reports_regions = pd.read_csv(output_region_extraction)
    # filter to matching ids only
    reports_translated_ids = reports_translated['id'].to_list()
    reports_regions_ids = reports_regions['id'].unique()

    intersection = [id for id in reports_translated_ids if id in reports_regions_ids]
    only_translated = [id for id in reports_translated_ids if id not in reports_regions_ids]
    only_regions = [id for id in reports_regions_ids if id not in reports_translated_ids]
    logging.info('Studies with translated reports: [{}]; region reports: [{}]; both: [{}]'.format(
        len(reports_translated_ids),
        len(reports_regions_ids),
        len(intersection)
    ))
    logging.info('Studies with only translations: [{}]; only region reports: [{}]'.format(
        len(only_translated),
        len(only_regions)
    ))

    if skip: # do not apply filtering
        logging.info('Skip report filtering and return matching ids')
        return intersection


    # constrain data to matching ids
    logging.info(f'Continuing with the [{len(intersection)}] matching studies...')
    reports_translated = reports_translated[reports_translated['id'].isin(intersection)]
    reports_regions = reports_regions[reports_regions['id'].isin(intersection)]

    # filter out short reports
    mask = reports_translated["report_translated"].fillna("").str.split().str.len().ge(word_count_min)
    reports_translated_filtered = reports_translated[mask].copy()
    reports_translated_removed = reports_translated[~mask].copy()
    
    short_reports = []
    for _, row in reports_translated_removed.iterrows():
        short_reports.append((row['id'], 'report too short', row['report_translated']))
    logging.info(f"Filtered out {len(reports_translated_removed)} short reports!")


    # filter out irrelevant reports
    irrelevant_reports = []
    ids = reports_translated_filtered['id'].to_list()
    for id in tqdm(ids):
        # get full report
        report_full = reports_translated_filtered[reports_translated_filtered['id'] == id]
        report_full = report_full['report_translated'].iloc[0]
        
        # filter out region reports not mentioning lung or pleura
        report_regions = reports_regions[reports_regions['id'] == id]
        anatomies = report_regions['Anatomy'].to_list()
        if 'lung' not in anatomies and 'pleura' not in anatomies:
            irrelevant_reports.append((id, 'lung/pleura not in report', report_full))
            continue
        # get full report of relevant regions
        report_regions = ' '.join(report_regions.loc[report_regions['Anatomy'].isin(relevant_regions), 'Sentence'])

        # filter out reports mostly covering irrelevant regions
        if (len(report_regions) / len(report_full) < relevant_words_share_min) and (len(report_regions.split(' ')) < word_count_min):
            irrelevant_reports.append((id, 'report mostly about other regions', report_full))
            continue
    logging.info(f'Filtered out {len(irrelevant_reports)} irrelevant reports!')
    

    # save filtered out reports
    logging.info(f'Saving filtered-out reports to output path: {output_report_filtering}')
    all_removed = short_reports + irrelevant_reports
    df_removed = pd.DataFrame(all_removed, columns=['id', 'reason', 'report'])
    df_removed.to_csv(output_report_filtering, index=False)
    return [id for id in ids if not any(id == t[0] for t in all_removed)]
