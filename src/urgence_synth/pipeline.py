# Chaîne complète bronze, argent, or utilisée par les tests et les points de contrôle ; non incorporée aux notebooks.
import hashlib

import pandas as pd

from urgence_synth.contrat import SEED
from urgence_synth.generation import generate_batches
from urgence_synth.medaillon import process_batch, to_silver
from urgence_synth.motifs import count_leaks
from urgence_synth.variables import build_gold, split_temporal


def run_pipeline(salt, seed=SEED):
    """Exécute la chaîne complète et retourne les couches et les comptes observés."""
    lot1, lot2 = generate_batches(seed)
    silver_lot1, quarantine_lot1 = to_silver(lot1, salt)
    silver, quarantine_lot2, inserted, updated = process_batch(silver_lot1, lot2, salt)
    _, _, replay_inserted, replay_updated = process_batch(silver, lot2, salt)
    gold = build_gold(silver)
    splits = split_temporal(gold)
    quarantine = pd.concat([quarantine_lot1, quarantine_lot2], ignore_index=True)
    counts = {
        "bronze_lot1": len(lot1),
        "bronze_lot2": len(lot2),
        "bronze_total": len(lot1) + len(lot2),
        "leaks": count_leaks(lot1),
        "silver_lot1": len(silver_lot1),
        "quarantine": len(quarantine),
        "quarantine_by_reason": quarantine["quarantine_reason"].value_counts().to_dict(),
        "lot2_inserted": inserted,
        "lot2_updated": updated,
        "replay_inserted": replay_inserted,
        "replay_updated": replay_updated,
        "silver": len(silver),
        "gold": len(gold),
        "splits": {name: len(frame) for name, frame in splits.items()},
    }
    return {
        "lot1": lot1,
        "lot2": lot2,
        "silver_lot1": silver_lot1,
        "silver": silver,
        "quarantine": quarantine,
        "gold": gold,
        "splits": splits,
        "counts": counts,
    }


def file_sha256(path):
    """Empreinte SHA-256 hexadécimale d'un fichier."""
    return hashlib.sha256(path.read_bytes()).hexdigest()
