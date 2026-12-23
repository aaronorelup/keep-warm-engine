import os as _os
for _k, _v in dict(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="2", NUMEXPR_NUM_THREADS="1").items(): _os.environ.setdefault(_k, _v)   # each BLAS thread reserves memory: 16 of them per process grew the swap file by gigabytes
from .core import *
