#!/usr/bin/env python3
"""Set DT_INIT/DT_FINI and their array sizes to 0 in an ELF64 Android .so.

Android 6's linker calls a shared object's init_array entries as raw addresses. NDK r29 emits
R_AARCH64_RELATIVE relocations for those entries; on this device the library is dlopen'd from a
native library directory where the old linker does not apply them, so the first entry jumps to
an unmapped address (SIGSEGV in soinfo::call_function). The firmware cores do not need C++
static constructors: their descriptor is returned by fm1core_get(). Blanking the dynamic tags
keeps the library loadable on API 23 while leaving every other relocation untouched.
"""
import struct
import sys

PT_LOAD, PT_DYNAMIC = 1, 2
DT_NULL, DT_INIT, DT_FINI, DT_INIT_ARRAYSZ, DT_FINI_ARRAYSZ = 0, 12, 13, 27, 28
ZERO = {DT_INIT, DT_FINI, DT_INIT_ARRAYSZ, DT_FINI_ARRAYSZ}


def patch(path):
    with open(path, 'rb') as f:
        data = bytearray(f.read())
    if data[:6] != b'\x7fELF\x02\x01':
        raise ValueError(f'{path}: not a little-endian ELF64 file')
    e_phoff, = struct.unpack_from('<Q', data, 0x20)
    e_phentsize, e_phnum = struct.unpack_from('<HH', data, 0x36)
    phdrs = []
    for i in range(e_phnum):
        o = e_phoff + i * e_phentsize
        p_type, = struct.unpack_from('<I', data, o)
        p_offset, p_vaddr = struct.unpack_from('<QQ', data, o + 8)
        p_filesz, = struct.unpack_from('<Q', data, o + 32)
        phdrs.append((p_type, p_offset, p_vaddr, p_filesz))

    def offset_of(vaddr, size):
        for p_type, p_offset, p_vaddr, p_filesz in phdrs:
            if p_type == PT_LOAD and p_vaddr <= vaddr and vaddr + size <= p_vaddr + p_filesz:
                return p_offset + (vaddr - p_vaddr)
        raise ValueError(f'{path}: dynamic segment {vaddr:#x} is not in a LOAD segment')

    dyn = next((p for p in phdrs if p[0] == PT_DYNAMIC), None)
    if dyn is None:
        return False
    _, _, dyn_vaddr, dyn_filesz = dyn
    off = offset_of(dyn_vaddr, dyn_filesz)
    changed = False
    for i in range(dyn_filesz // 16):
        entry = off + i * 16
        tag, val = struct.unpack_from('<qQ', data, entry)
        if tag == DT_NULL:
            break
        if tag in ZERO and val:
            struct.pack_into('<Q', data, entry + 8, 0)
            changed = True
    if changed:
        with open(path, 'wb') as f:
            f.write(data)
    return changed


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(('patched ' if patch(p) else 'clean   ') + p)
