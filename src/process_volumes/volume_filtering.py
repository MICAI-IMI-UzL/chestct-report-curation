""" Extracts properties (spacing, size, ...) and filters out irrelevant volumes """

import json
import logging
import pandas as pd
from tqdm import tqdm
import nibabel as nib
from pathlib import Path
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)



def create_json(ids: list, volume_path: str):
    # load all volume paths
    root = Path(volume_path)
    all_paths = root.rglob("*")
    volumes = [
        (id, str(path))
        for path in all_paths if
        path.is_file() and
        path.name.endswith((".nii", ".nii.gz"))
        for id in ids if id in str(path)
    ]

    # extract properties for each volume
    stats, num_skipped = [], 0
    for id, path in tqdm(volumes):
        volume = nib.load(path)

        # skip for (mostly) documents
        if len(volume.shape) != 3:
            num_skipped += 1
            logger.debug(f'Skipping {path}, shape is {volume.shape} | Total skipped: {num_skipped}')
            continue

        shape = volume.header.get_data_shape()
        spacing = volume.header.get_zooms()
        stats.append({
            'id': id,
            'path': path,
            'size_x': shape[0] * spacing[0].item(),
            'size_y': shape[1] * spacing[1].item(),
            'size_z': shape[2] * spacing[2].item(),
            'spacing_x': spacing[0].item(),
            'spacing_y': spacing[1].item(),
            'spacing_z': spacing[2].item()
        })
    return stats



def get_volume_properties(ids: list, volume_path: str, output_path: str):
    # load data if file exists
    if Path(output_path).is_file():
        with Path(output_path).open() as f:
            data = json.load(f)
        # all ids are present in the json file
        if all(any(id in vol['path'] for vol in data) for id in ids):
            logger.info(f'Loaded volume properties from existing file: {output_path}!')
            return data
    
    # extract volue properties
    logger.info(f'Creating JSON volume property file under output path: {output_path}!')
    data = create_json(ids, volume_path)
    # save json file
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    return data



@log_execution
def volume_filtering(
        ids: pd.DataFrame,
        max_spacing: list,
        max_size: list,
        min_size: list,
        input_volume_filtering: str,
        output_volume_filtering: str,
        **kwargs
        ):
        
    # get size and spacing of all nifti volumes
    max_sizex, max_sizey, max_sizez = max_size
    min_sizex, min_sizey, min_sizez = min_size
    max_spacingx, max_spacingy, max_spacingz = max_spacing
    volume_stats = get_volume_properties(ids, input_volume_filtering, output_volume_filtering)
    logging.info(f'Extracted volume properties for [{len(volume_stats)}] volumes')

    # filter out based on attributes
    volume_stats = [
        path for path in volume_stats if
        path['spacing_x'] <= max_spacingx and
        path['spacing_y'] <= max_spacingy and
        path['spacing_z'] <= max_spacingz and
        min_sizex <= path['size_x'] <= max_sizex and
        min_sizey <= path['size_y'] <= max_sizey and
        min_sizez <= path['size_z'] <= max_sizez
    ]
    logging.info(f'After filtering by properties, [{len(volume_stats)}] volumes remain')
    return volume_stats
