"""Offline ABI 2 bootstrap parsing in a clean, short-lived interpreter."""
import ctypes as c
import os
from pathlib import Path
import sys


class Config(c.Structure):
    _fields_ = [('size', c.c_size_t), ('flags', c.c_uint32), ('path', c.c_char_p)]


def main(directory, bootstrap):
    suffix = 'dylib' if sys.platform == 'darwin' else 'so'
    # Match the producer's load order. Both files come directly from the
    # authenticated archive, not PATH, discovery or the inventory.
    duck = c.CDLL(str(directory / ('libduckdb.' + suffix)))
    lib = c.CDLL(str(directory / ('libahri_tre_ffi_c.' + suffix)))
    lib.ahri_tre_abi_version.restype = c.c_char_p
    if lib.ahri_tre_abi_version() != b'2':
        sys.exit(1)
    lib.ahri_tre_client_create.argtypes = [c.POINTER(Config), c.POINTER(c.c_void_p)]
    lib.ahri_tre_client_create.restype = c.c_int
    lib.ahri_tre_client_free.argtypes = [c.c_void_p]
    lib.ahri_tre_client_free.restype = None
    config = Config(c.sizeof(Config), 0, os.fsencode(bootstrap))
    handle = c.c_void_p()
    if lib.ahri_tre_client_create(c.byref(config), c.byref(handle)) != 0 or not handle.value:
        sys.exit(1)
    lib.ahri_tre_client_free(handle)


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2])
