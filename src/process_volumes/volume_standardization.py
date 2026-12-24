""" Standardizes volumes (consistent spacing, orientation and crop to lung region) """

import logging
import numpy as np
import pandas as pd
from tqdm import tqdm
import SimpleITK as sitk
from pathlib import Path
from functools import partial
from multiprocessing import Pool
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)



def reorient_and_resample(path_vol: str, path_seg: str, tgt_orientation: str, tgt_spacing: list):
    # load and reorient images
    vol = sitk.ReadImage(path_vol)
    seg = sitk.ReadImage(path_seg)
    vol = sitk.DICOMOrient(vol, tgt_orientation)
    seg = sitk.DICOMOrient(seg, tgt_orientation)

    # compute new size based on target spacing
    original_spacing = vol.GetSpacing()
    original_size = vol.GetSize()
    new_size = [
        int(round(original_size[i] * (original_spacing[i] / tgt_spacing[i])))
        for i in range(3)
    ]

    # resample volume (linear interpolation)
    resampled_vol = sitk.Resample(
        vol,
        new_size,
        sitk.Transform(),
        sitk.sitkLinear,
        vol.GetOrigin(),
        tgt_spacing,
        vol.GetDirection(),
        0,
        vol.GetPixelID()
    )
    # resample segmentation (nearest-neighbor interpolation)
    resampled_seg = sitk.Resample(
        seg,
        new_size,
        sitk.Transform(),
        sitk.sitkNearestNeighbor,
        seg.GetOrigin(),
        tgt_spacing,
        seg.GetDirection(),
        0,
        seg.GetPixelID()
    )
    return resampled_vol, resampled_seg


def crop_to_lungs(
        vol_sitk: sitk.Image,
        seg_sitk: sitk.Image,
        lung_labels: list = (10,11,12,13,14),
        pad_voxels: int = 5
        ):
    
    # compute lung mask
    seg_np = sitk.GetArrayFromImage(seg_sitk)  # (z,y,x)
    mask = np.isin(seg_np, list(lung_labels))

    # find bounding box in numpy (z,y,x)
    zs, ys, xs = np.where(mask)
    min_z, max_z = zs.min(), zs.max()
    min_y, max_y = ys.min(), ys.max()
    min_x, max_x = xs.min(), xs.max()

    # compute padded bounds
    pad_z = pad_y = pad_x = int(pad_voxels)
    pmin_z = max(0, min_z - pad_z)
    pmax_z = min(seg_np.shape[0] - 1, max_z + pad_z)
    pmin_y = max(0, min_y - pad_y)
    pmax_y = min(seg_np.shape[1] - 1, max_y + pad_y)
    pmin_x = max(0, min_x - pad_x)
    pmax_x = min(seg_np.shape[2] - 1, max_x + pad_x)

    # convert numpy bbox (z,y,x) -> SimpleITK index (x,y,z)
    start_x = int(pmin_x)
    start_y = int(pmin_y)
    start_z = int(pmin_z)
    size_x = int(pmax_x - pmin_x + 1)
    size_y = int(pmax_y - pmin_y + 1)
    size_z = int(pmax_z - pmin_z + 1)

    start_index = (start_x, start_y, start_z)
    size = (size_x, size_y, size_z)

    # crop to the lung area
    roi_vol = sitk.RegionOfInterest(vol_sitk, size, start_index)
    roi_seg = sitk.RegionOfInterest(seg_sitk, size, start_index)
    return roi_vol, roi_seg


def preprocess_single_volume(
        sample: list,
        tgt_orientation: str,
        tgt_spacing: list,
        crop2lungs: bool,
        output_path: Path
        ):
    _, vol, segm = sample

    # sanity check
    if not (vol.exists() and segm.exists()):
        return None
    # reorient, resample and crop to lungs (if specified)
    vol_sitk, seg_sitk = reorient_and_resample(vol, segm, tgt_orientation, tgt_spacing)
    if crop2lungs:
        vol_sitk, seg_sitk = crop_to_lungs(vol_sitk, seg_sitk)

    # save processed files
    path_out_vol  = output_path / 'volumes' / vol.name
    path_out_segm = output_path / 'segmentations' / vol.name
    sitk.WriteImage(vol_sitk, path_out_vol, useCompression=True)
    sitk.WriteImage(seg_sitk, path_out_segm, useCompression=True)



@log_execution
def volume_standardization(
        volumes: pd.DataFrame,
        tgt_orientation: str,
        tgt_spacing: list,
        crop2lungs: bool,
        output_report_translation: str,
        output_label_extraction: str,
        output_region_extraction: str,
        output_volume_final: str,
        **kwargs
        ):
    
    # create output directories
    output_volume_final = Path(output_volume_final)
    output_vol = output_volume_final / 'volumes'
    output_segm = output_volume_final / 'segmentations'
    output_vol.mkdir(exist_ok=True, parents=True)
    output_segm.mkdir(exist_ok=True, parents=True)

    # get existing file names
    output_vol_existing  = {p.stem for p in output_vol.glob('*.nii.gz')}
    output_segm_existing = {p.stem for p in output_segm.glob('*.nii.gz')}
    volume_ids = {Path(p).stem for (_, p, _) in volumes}
    # skip step if all standardized volumes exist
    if output_vol_existing == output_segm_existing == volume_ids:
        logging.info(f'Skipping volume standardization, files exist!')
    else:
        # standardize volumes
        logging.info(f'Standardizing {len(volumes)} volumes and segmentations!')
        worker = partial(preprocess_single_volume,
                        tgt_orientation=tgt_orientation,
                        tgt_spacing=tgt_spacing,
                        crop2lungs=crop2lungs,
                        output_path=output_volume_final)

        with Pool(processes=24) as pool:
            for _ in tqdm(pool.imap_unordered(worker, volumes), total=len(volumes)):
                pass
        logging.info(f'Saved {len(volumes)} standardized volumes!')



    # check file existence
    assert Path(output_report_translation).exists(), f'{output_report_translation} does not exist'
    assert Path(output_label_extraction).exists(), f'{output_label_extraction} does not exist!'
    assert Path(output_region_extraction).exists(), f'{output_region_extraction} does not exist'
    logging.info('Saving final reports, region reports and binary anomaly labels!')

    # only keep remaining ids
    remaining_ids = [id for (id, _, _) in volumes]
    labels = pd.read_csv(output_label_extraction)
    translations = pd.read_csv(output_report_translation)
    region_reports = pd.read_csv(output_region_extraction)

    labels = labels[labels['id'].isin(remaining_ids)]
    translations = translations[translations['id'].isin(remaining_ids)]
    region_reports = region_reports[region_reports['id'].isin(remaining_ids)]
    assert len(labels) == len(translations) == region_reports['id'].nunique()

    # save filtered dataframes
    labels.to_csv(output_volume_final / Path(output_label_extraction).name, index=False)
    translations.to_csv(output_volume_final / Path(output_report_translation).name, index=False)
    region_reports.to_csv(output_volume_final / Path(output_region_extraction).name, index=False)
    return remaining_ids
