import builtins
import os
import sys

import builtins
import os
import sys
import zlib

# Enable ANSI colors in the classic Windows console (no-op elsewhere)
if os.name == "nt":
    os.system("")

RESET = "\033[0m"
DIM = "\033[2m"
# bright colors that read well on dark backgrounds
_PALETTE = [36, 33, 35, 32, 34, 91, 96, 93]

# guard so re-importing / reloading doesn't wrap print twice
# if not hasattr(builtins, "_original_print"):
#     builtins._original_print = builtins.print

# _original_print = builtins._original_print

import builtins

_original_print = builtins.print


def _color_for(name: str) -> str:
    # stable color per file name (hash() changes between runs, crc32 doesn't)
    code = _PALETTE[zlib.crc32(name.encode()) % len(_PALETTE)]
    return f"\033[{code}m"


def print(*args, **kwargs):
    frame = sys._getframe(1)
    file = os.path.basename(frame.f_code.co_filename)
    color = _color_for(file)
    prefix = f"{color}[{file}{RESET}{DIM}:{frame.f_lineno}{RESET}{color}]{RESET}"
    _original_print(prefix, *args, **kwargs)


builtins.print = print