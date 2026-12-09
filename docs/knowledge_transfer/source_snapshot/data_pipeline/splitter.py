"""
splitter.py — Patient-stratified, zero-leakage dataset partitioner for Kermany CXR.
Parses patient IDs from filenames and guarantees zero patient overlap across train/val/test.
"""

import os
import re
import json
import logging
import random
from pathlib import Path
from typing import Dict, List, Any, Tuple

logger = logging.getLogger(__name__)
if not logger.handlers:
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(name)s] %(levelname)s: %(message)s")

PNEUMONIA_PATTERNS = [
    re.compile(r"^person(\d+)_(virus|bacteria)_(\d+)", re.IGNORECASE),
    re.compile(r"^person(\d+)_", re.IGNORECASE),
]

NORMAL_PATTERNS = [
    re.compile(r"^(?:NORMAL2-IM|IM)-(\d+)-", re.IGNORECASE),
    re.compile(r"^NORMAL-(\d+)-", re.IGNORECASE),
]


def extract_patient_info(file_path: Path, class_name: str) -> Tuple[str, str]:
    """
    Extracts unique patient identifier and pathology subtype from filename.
    Returns: (patient_id, subtype)
    """
    stem = file_path.stem
    subtype = "normal"
    
    if class_name == "PNEUMONIA":
        match = PNEUMONIA_PATTERNS[0].match(stem)
        if match:
            patient_id = f"pneu_{match.group(1)}"
            subtype = match.group(2).lower()
            return patient_id, subtype
        
        match2 = PNEUMONIA_PATTERNS[1].match(stem)
        if match2:
            patient_id = f"pneu_{match2.group(1)}"
            subtype = "unspecified"
            return patient_id, subtype
        
        # Fallback if non-standard name
        patient_id = f"pneu_unknown_{stem}"
        return patient_id, "unspecified"
    
    else:  # NORMAL
        for pat in NORMAL_PATTERNS:
            match = pat.match(stem)
            if match:
                patient_id = f"norm_{match.group(1)}"
                return patient_id, "normal"
        patient_id = f"norm_unknown_{stem}"
        return patient_id, "normal"


def create_patient_split_manifest(
    data_dir: Path,
    output_manifest: Path = Path("data/split_manifest.json"),
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Scans data directory, extracts patient IDs, performs patient-stratified split,
    and writes reproducible manifest to JSON.
    """
    logger.info(f"Scanning directory: {data_dir} for CXR images...")
    
    # Collect all image files
    all_files = []
    for ext in ("*.jpeg", "*.jpg", "*.png", "*.JPEG", "*.JPG", "*.PNG"):
        all_files.extend(list(data_dir.rglob(ext)))
        
    logger.info(f"Found {len(all_files)} total image files.")
    if len(all_files) == 0:
        raise FileNotFoundError(f"No CXR images found in {data_dir}")
        
    # Group images by class and patient ID
    patient_records: Dict[str, Dict[str, Any]] = {}
    
    for f in all_files:
        parent_name = f.parent.name.upper()
        if "PNEUMONIA" in parent_name:
            class_name = "PNEUMONIA"
            label = 1
        elif "NORMAL" in parent_name:
            class_name = "NORMAL"
            label = 0
        else:
            # Check grandparent or filename
            if "PNEUMONIA" in str(f).upper():
                class_name = "PNEUMONIA"
                label = 1
            else:
                class_name = "NORMAL"
                label = 0
                
        pid, subtype = extract_patient_info(f, class_name)
        
        if pid not in patient_records:
            patient_records[pid] = {
                "patient_id": pid,
                "class_name": class_name,
                "label": label,
                "subtypes": set(),
                "files": []
            }
        patient_records[pid]["subtypes"].add(subtype)
        patient_records[pid]["files"].append(str(f.resolve()))

    logger.info(f"Identified {len(patient_records)} unique patient cohorts across all files.")
    
    # Stratify patient IDs by class
    pneumonia_patients = [pid for pid, r in patient_records.items() if r["label"] == 1]
    normal_patients = [pid for pid, r in patient_records.items() if r["label"] == 0]
    
    logger.info(f"Pneumonia patients: {len(pneumonia_patients)} | Normal patients: {len(normal_patients)}")
    
    rng = random.Random(seed)
    rng.shuffle(pneumonia_patients)
    rng.shuffle(normal_patients)
    
    def partition_list(items: List[str]) -> Tuple[List[str], List[str], List[str]]:
        n = len(items)
        n_train = int(round(n * train_ratio))
        n_val = int(round(n * val_ratio))
        train = items[:n_train]
        val = items[n_train:n_train + n_val]
        test = items[n_train + n_val:]
        return train, val, test

    pneu_train, pneu_val, pneu_test = partition_list(pneumonia_patients)
    norm_train, norm_val, norm_test = partition_list(normal_patients)
    
    train_pids = set(pneu_train + norm_train)
    val_pids = set(pneu_val + norm_val)
    test_pids = set(pneu_test + norm_test)
    
    # Verify strict disjointness
    leakage_train_val = train_pids.intersection(val_pids)
    leakage_train_test = train_pids.intersection(test_pids)
    leakage_val_test = val_pids.intersection(test_pids)
    
    assert len(leakage_train_val) == 0, f"Patient leakage detected between train and val: {leakage_train_val}"
    assert len(leakage_train_test) == 0, f"Patient leakage detected between train and test: {leakage_train_test}"
    assert len(leakage_val_test) == 0, f"Patient leakage detected between val and test: {leakage_val_test}"
    logger.info("Patient disjointness verified: 0% patient leakage across all splits.")
    
    # Build image records
    split_records = {"train": [], "val": [], "test": []}
    
    for pid, r in patient_records.items():
        if pid in train_pids:
            split_name = "train"
        elif pid in val_pids:
            split_name = "val"
        else:
            split_name = "test"
            
        for f_path in r["files"]:
            _, subtype = extract_patient_info(Path(f_path), r["class_name"])
            split_records[split_name].append({
                "path": f_path,
                "label": r["label"],
                "class_name": r["class_name"],
                "patient_id": pid,
                "subtype": subtype,
                "split": split_name
            })
            
    manifest = {
        "metadata": {
            "source_dir": str(data_dir.resolve()),
            "seed": seed,
            "train_ratio": train_ratio,
            "val_ratio": val_ratio,
            "test_ratio": test_ratio,
            "total_images": len(all_files),
            "total_patients": len(patient_records),
            "patient_disjointness_verified": True
        },
        "summary": {
            "train": {
                "images": len(split_records["train"]),
                "patients": len(train_pids),
                "pneumonia_images": sum(1 for x in split_records["train"] if x["label"] == 1),
                "normal_images": sum(1 for x in split_records["train"] if x["label"] == 0),
            },
            "val": {
                "images": len(split_records["val"]),
                "patients": len(val_pids),
                "pneumonia_images": sum(1 for x in split_records["val"] if x["label"] == 1),
                "normal_images": sum(1 for x in split_records["val"] if x["label"] == 0),
            },
            "test": {
                "images": len(split_records["test"]),
                "patients": len(test_pids),
                "pneumonia_images": sum(1 for x in split_records["test"] if x["label"] == 1),
                "normal_images": sum(1 for x in split_records["test"] if x["label"] == 0),
            }
        },
        "records": split_records
    }
    
    output_manifest.parent.mkdir(parents=True, exist_ok=True)
    with open(output_manifest, "w") as f:
        json.dump(manifest, f, indent=2)
        
    logger.info(f"Saved split manifest to {output_manifest}")
    logger.info(f"Split Summary: Train={manifest['summary']['train']['images']} imgs ({manifest['summary']['train']['patients']} pts) | "
                f"Val={manifest['summary']['val']['images']} imgs ({manifest['summary']['val']['patients']} pts) | "
                f"Test={manifest['summary']['test']['images']} imgs ({manifest['summary']['test']['patients']} pts)")
    return manifest


if __name__ == "__main__":
    import sys
    raw_path = Path("data/raw/chest_xray")
    if not raw_path.exists():
        raw_path = Path("data/raw")
    create_patient_split_manifest(raw_path)
