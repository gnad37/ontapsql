"""Practice datasets registry (UIT_PRACTICE_*)."""

from . import qlkb, qlpt, qlsc

DATASETS = {
    "qlpt": qlpt,
    "qlkb": qlkb,
    "qlsc": qlsc,
}
