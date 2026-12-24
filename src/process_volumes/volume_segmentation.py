""" Create organ segmentations for each volume """

import logging
import subprocess
from tqdm import tqdm
from pathlib import Path
from src.utils.helpers import log_execution

logger = logging.getLogger(__name__)


def totalsegmentator_run(path_in, path_out, task_name):
    subprocess.run(
        [
            "TotalSegmentator",
            "-i", str(path_in),
            "-o", str(path_out),
            "--task", task_name,
            "--fast",
            "--ml"
        ],
        check=True,
        text=True,
        capture_output=True
    )


@log_execution
def volume_segmentation(
    stats: list[dict],
    task_name: str,
    output_volume_segmentation: str,
    **kwargs
    ):

    # create segmentation directory
    out_dir = Path(output_volume_segmentation)
    out_dir.mkdir(parents=True, exist_ok=True)

    # skip for existing segmentations
    volumes_new, to_segment = [], []
    for vol in stats:
        # get file name
        file = Path(vol['path']).name
        path_segm = out_dir / file

        if path_segm.is_file() and path_segm.stat().st_size > 0:
            vol['path_segm'] = str(path_segm)
            volumes_new.append(vol)
        else:
            to_segment.append(vol)
    logger.info(f'Skipping for {len(volumes_new)} existing segmentations')
    logger.info(f'Running task {task_name} for {len(to_segment)} volumes')

    # run segmentation
    errors = []
    for vol in tqdm(to_segment):
        path_in = vol['path']
        path_out = out_dir / Path(vol['path']).name

        try:
            totalsegmentator_run(path_in, path_out, task_name)

            if not path_out.is_file() or path_out.stat().st_size == 0:
                raise RuntimeError(f'No output written to {path_out}')

            vol['path_segm'] = str(path_out)
            volumes_new.append(vol)

        except (subprocess.CalledProcessError, OSError, RuntimeError) as e:
            logger.error(f'Segmentation failed for {path_in}: {e}')

            # show output only when something went wrong
            if isinstance(e, subprocess.CalledProcessError):
                if e.stdout:
                    logger.error(e.stdout.strip()[-2000:])
                if e.stderr:
                    logger.error(e.stderr.strip()[-2000:])

            path_out.unlink(missing_ok=True)
            errors.append(path_in)

        except BaseException: # KeyboardInterrupt, SystemExit
            path_out.unlink(missing_ok=True)
            raise

    logger.info(f'Errors during segmentation: {len(errors)}')
    return volumes_new