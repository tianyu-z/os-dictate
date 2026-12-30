"""Use the upstream single-thread WASM file API with 16 kHz mono float PCM."""
from contextlib import contextmanager
import gzip
import json
from pathlib import Path
import time

import wasmtime as wt


class TinyASR:
    def __init__(self):
        self.store = wt.Store()
        module = wt.Module.from_file(self.store.engine, "model/tinyasr.wasm")
        clock = wt.Func(self.store, wt.FuncType([], [wt.ValType.f64()]), time.monotonic)
        self.exports = wt.Instance(self.store, module, [clock]).exports(self.store)
        self.mem = self.exports["memory"]
        with self.buffer(self.read("zh.tzf")) as model, self.buffer(self.read("silero_vad.onnx")) as vad:
            self.model = self.create("load", *model, *vad)

    @staticmethod
    def read(name):
        return gzip.decompress(Path("model", name + ".gz").read_bytes())

    def call(self, name, *args):
        return self.exports["tinyasr_" + name](self.store, *args)

    @contextmanager
    def buffer(self, data):
        ptr = self.call("alloc", len(data))
        try:
            self.mem.write(self.store, data, ptr)
            yield ptr, len(data)
        finally:
            self.call("dealloc", ptr, len(data))

    def string(self, ptr):
        data = bytearray()
        while ptr < self.mem.data_len(self.store):
            chunk = self.mem.read(self.store, ptr, ptr + 4096)
            if 0 in chunk:
                return (data + chunk[:chunk.index(0)]).decode()
            data.extend(chunk)
            ptr += len(chunk)
        raise ValueError("Invalid TinyASR string")

    def create(self, name, *args):
        with self.buffer(bytes(512)) as error:
            handle = self.call(name, *args, *error)
            if not handle:
                raise RuntimeError(self.string(error[0]))
            return handle

    def words(self, audio):
        with self.buffer(b"zh\0") as lang:
            stream = self.create("file_new", self.model, lang[0], 4)
        words = []
        try:
            for pos in range(0, len(audio), 80000):
                chunk = audio[pos:pos+80000]
                with self.buffer(chunk.astype("<f4", copy=False).tobytes()) as pcm:
                    self.call("file_push", stream, pcm[0], len(chunk))
                while result := self.call("file_next", stream):
                    words.extend(json.loads(self.string(result)))
            self.call("file_finish", stream)
            while result := self.call("file_next", stream):
                words.extend(json.loads(self.string(result)))
            return words
        finally:
            self.call("file_free", stream)
