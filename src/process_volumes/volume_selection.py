""" Filter out volumes not containing lungs and select best-fitting volume based on extracted properties """

import logging
import numpy as np
import pandas as pd
import nibabel as nib
from tqdm import tqdm
from pathlib import Path
from functools import partial
from multiprocessing import Pool
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)
LUNG_LABELS = np.array([10, 11, 12, 13, 14], dtype=np.int16)



def process_segmentation(volume, lung_labels):
    path_seg = volume['path_segm']

    try:
        nii = nib.load(path_seg)
        seg = np.asarray(nii.dataobj, dtype=np.int16)
    except Exception as e:
        logger.info(f'Error for file: {path_seg}: {e}')
        volume['contains_lung'] = False
        volume['lung_volume_mm3'] = 0
        return volume

    counts = np.bincount(seg.ravel())
    contains_lung = all(
        lbl < len(counts) and counts[lbl] > 0
        for lbl in lung_labels
    )

    lung_voxels = np.isin(seg, lung_labels).sum()

    # get physical lung volume
    voxel_volume = np.prod(nii.header.get_zooms()[:3])
    lung_volume_mm3 = lung_voxels * voxel_volume
    volume['contains_lung'] = contains_lung
    volume['lung_volume_mm3'] = lung_volume_mm3
    return volume



@log_execution
def volume_selection(volumes: pd.DataFrame):
    # extract lung size in segmentations
    results = []
    worker = partial(process_segmentation, lung_labels=LUNG_LABELS)
    with Pool(processes=24) as pool:
        for res in tqdm(pool.imap_unordered(worker, volumes), total=len(volumes)):
            results.append(res)
    
    # filter out volumes not containing lungs
    results_filtered = [vol for vol in results if vol['contains_lung'] is True]
    logger.info(f'Filtered out [{len(results)-len(results_filtered)}] volumes not containing lungs!')

    best = {} # select one volume per study
    for d in results_filtered:
        if d['id'] not in best or d['lung_volume_mm3'] > best[d['id']]['lung_volume_mm3']:
            best[d['id']] = d
    results_filtered = list(best.values())
    results_filtered = [(vol['id'], Path(vol['path']), Path(vol['path_segm'])) for vol in results_filtered]
    return results_filtered
