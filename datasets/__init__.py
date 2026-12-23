"""Practice datasets registry (UIT_PRACTICE_*)."""

from . import qldt, qlkb, qlks, qlpt, qlsc, qltv

DATASETS = {
    "qlpt": qlpt,
    "qlkb": qlkb,
    "qlsc": qlsc,
    "qltv": qltv,
    "qldt": qldt,
    "qlks": qlks,
}
