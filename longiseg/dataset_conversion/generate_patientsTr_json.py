# This file makes part of the  Optimization of prognostic factors
# for H&N cancer treatment through longitudinal analysis of PET/CT data (LongiTEP).
# Coded by : Santiago and Claude
# Anotated by : Santiago and Claude
# file creation date : 8 dec 2026

from typing import Tuple, Union, List
import os

from batchgenerators.utilities.file_and_folder_operations import save_json, join


def generate_PatientsTr_json(output_folder: str, 
                             patients_dir: str, 
                             TREATMENT_STATUS:dict, 
                             TREATMENT_STATUS_ORDER:List[str],
                             CASE_NAME_PATTERN,
                             output_filename: str = "patientsTr.json"):
    """Builds the baseline / follow-ups list of every patient usable by LesionLocator_track.

    Only the timepoints present in labels_onlyT_dir (GT masks containing a tumor, label 1)
    are considered. Timepoint codes are mapped with TREATMENT_STATUS and ordered with
    TREATMENT_STATUS_ORDER (pre < per20gy < per40gy < post); codes without a mapping are
    dropped. A timepoint is kept only if its CT (_0000) exists in images_dir. Patients with
    at least 2 kept timepoints are returned: the earliest is the baseline, the others are
    the follow-ups in chronological order.

    Returns a json file that should have the following structure:
    {
    "TEMPORAL_001": [
        "TEMPORAL_001_0",
        "TEMPORAL_001_1",
        "TEMPORAL_001_3",
        "TEMPORAL_001_2"
        ...
    ],
    "TEMPORAL_002": [
        "TEMPORAL_002_1",
        "TEMPORAL_002_2",
        ...
    ],
    ...
    } 
    """
    timepoints = {}
    for fname in sorted(os.listdir(patients_dir)):
        match = CASE_NAME_PATTERN.match(fname)
        if not match:
            continue
        patient_id, code = match.groups()
        status = TREATMENT_STATUS.get(code)
        case = f"{patient_id}_{code}"
        if status is None:
            print(f"{case}: timepoint code {code} has no treatment status, dropped")
            continue
        timepoints.setdefault(patient_id, []).append((TREATMENT_STATUS_ORDER.index(status), case))

    patients = {}
    for patient_id, tps in sorted(timepoints.items()):
        if len(tps) < 2:
            print(f"{patient_id}: only {len(tps)} timepoint with tumor, not usable for tracking")
            continue
        patients[patient_id] = [case for _, case in sorted(tps)]

    print(f"{len(patients)} patients with a baseline and >=1 follow-up "
          f"({sum(len(p) - 1 for p in patients.values())} follow-ups)")
    save_json(patients, join(output_folder, output_filename), sort_keys=False)
