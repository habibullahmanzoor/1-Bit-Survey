"""Copy the BitNet I2_S GGUF, changing only the token embedding from F16 to Q8_0.

Every other byte of the file is kept: header, metadata, and the data of all other
tensors (including the I2_S ternary matrices, copied as opaque blobs). Only the
embedding tensor is re-encoded and the tensor offsets are recomputed.

    python make_bitnet_q8emb.py models/bitnet-b1.58-2B-4T.i2_s.gguf models/bitnet-b1.58-2B-4T.i2_s-q8emb.gguf
"""
import struct
import sys

import numpy as np

sys.path.insert(0, "BitNet/3rdparty/llama.cpp/gguf-py")
from gguf import GGMLQuantizationType, GGUFReader  # noqa: E402
from gguf.quants import quantize  # noqa: E402

src, dst = sys.argv[1], sys.argv[2]
ALIGN = 32
reader = GGUFReader(src)
raw = open(src, "rb").read()
tensors = reader.tensors
infos_start = tensors[0].field.offset  # byte offset of the first tensor-info record
data_start = reader.data_offset
order = sorted(range(len(tensors)), key=lambda i: tensors[i].data_offset)
blobs = {}
for pos, i in enumerate(order):
    start = tensors[i].data_offset
    end = tensors[order[pos + 1]].data_offset if pos + 1 < len(order) else len(raw)
    blobs[i] = raw[start:end]

emb_idx = next(i for i, t in enumerate(tensors) if t.name == "token_embd.weight")
emb = tensors[emb_idx]
assert emb.tensor_type == GGMLQuantizationType.F16, emb.tensor_type
values = np.asarray(emb.data, dtype=np.float32)
new_emb = quantize(values.reshape(-1, int(emb.shape[0])), GGMLQuantizationType.Q8_0).tobytes()
print("embedding: %d -> %d bytes" % (len(blobs[emb_idx]), len(new_emb)))
blobs[emb_idx] = new_emb


def pad(n):
    return (-n) % ALIGN


out_infos = bytearray()
offset = 0
offsets = {}
for i in order:
    offsets[i] = offset
    offset += len(blobs[i]) + pad(len(blobs[i]))
for i, t in enumerate(tensors):
    name = t.name.encode("utf-8")
    shape = [int(x) for x in t.shape]
    ttype = int(GGMLQuantizationType.Q8_0) if i == emb_idx else int(t.tensor_type)
    out_infos += struct.pack("<Q", len(name)) + name + struct.pack("<I", len(shape))
    out_infos += b"".join(struct.pack("<Q", d) for d in shape)
    out_infos += struct.pack("<IQ", ttype, offsets[i])

head = raw[:infos_start]
body = bytearray(head) + out_infos
body += b"\0" * pad(len(body))
for i in order:
    body += blobs[i] + b"\0" * pad(len(blobs[i]))
open(dst, "wb").write(body)
print("wrote", dst, len(body), "bytes")
