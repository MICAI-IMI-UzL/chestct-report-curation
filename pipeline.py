import yaml
import logging
import argparse
from pathlib import Path
from types import SimpleNamespace

from src.utils.helpers import validate_configuration, log_execution
from src.process_reports.report_filtering import report_filtering
from src.process_reports.report_translation import report_translation
from src.process_reports.report_normalization import report_normalization
from src.process_reports.report_label_extraction import report_label_extraction
from src.process_reports.report_region_extraction import report_region_extraction

from src.process_volumes.volume_filtering import volume_filtering
from src.process_volumes.volume_selection import volume_selection
from src.process_volumes.volume_segmentation import volume_segmentation
from src.process_volumes.volume_standardization import volume_standardization



@log_execution
def run_pipeline(config):

    """ PROCESS REPORTS """
    # normalize report language
    _ = report_normalization(
        **config.file_paths,
        **config.report_normalization
        )
    # translate reports to target language
    _ = report_translation(
        **config.file_paths,
        **config.report_translation,
        )
    # extract binary labels from reports
    _ = report_label_extraction(
        **config.file_paths,
        **config.report_label_extraction,
        )
    # extract region-level sentences from reports
    _ = report_region_extraction(
        **config.file_paths,
        **config.report_region_extraction,
        )
    # filter out short and irrelevant reports
    ids = report_filtering(
        **config.file_paths,
        **config.report_filtering,
        )


    """ PROCESS VOLUMES """
    # filter out unsuitable volumes
    vols = volume_filtering(
        ids,
        **config.file_paths,
        **config.volume_filtering,
        )
    # create organ segmentations
    vols = volume_segmentation(
        vols,
        **config.file_paths,
        **config.volume_segmentation,
        )
    # select one volume per id
    vols = volume_selection(
        vols,
        )
    # standardize volume attributes
    ids = volume_standardization(
        vols,
        **config.file_paths,
        **config.volume_standardization,
        )
    return ids


if __name__ == "__main__":
    # parse arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="path to configuration yaml")
    args = parser.parse_args()

    # initialize logging
    Path('./results').mkdir(exist_ok=True, parents=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.FileHandler("./results/pipeline.log"), logging.StreamHandler()]
    )
    
    # load config
    with open(args.config, "r") as file:
        config = yaml.safe_load(file)
    validate_configuration(config)
    config = SimpleNamespace(**config)

    _ = run_pipeline(config)
    logging.info('Pipeline run successful')
