"""Fila .jsonl na flash. Apaga do início só depois da confirmação de envio."""

import json
import os


class JsonlStore:
    def __init__(self, path, max_bytes=None):
        self.path = path
        self.max_bytes = max_bytes

    def add(self, record):
        """Acrescenta uma linha. Passando de max_bytes, apaga a metade mais antiga."""
        fh = open(self.path, "a")
        try:
            fh.write(json.dumps(record, separators=(",", ":")))
            fh.write("\n")
        finally:
            fh.close()
        if self.max_bytes and _size(self.path) > self.max_bytes:
            self._drop_bytes(self.max_bytes // 2)

    def read_batch(self, limit):
        """Lê até limit registros do início, sem apagar."""
        out = []
        try:
            fh = open(self.path)
        except OSError:
            return out
        try:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                out.append(json.loads(line))
                if len(out) >= limit:
                    break
        finally:
            fh.close()
        return out

    def delete_confirmed(self, count):
        """Remove as count primeiras linhas. O resto fica no mesmo arquivo."""
        if count > 0:
            self._rewrite(max_lines=count)

    def _drop_bytes(self, nbytes):
        self._rewrite(max_bytes=nbytes)

    def _rewrite(self, max_lines=None, max_bytes=None):
        """Copia o arquivo pulando o começo: max_lines linhas ou max_bytes bytes."""
        tmp = self.path + ".tmp"
        try:
            src = open(self.path)
        except OSError:
            return
        dst = open(tmp, "w")
        lines = 0
        skipped = 0
        try:
            for line in src:
                lines += 1
                skipped += len(line)
                if max_lines is not None and lines <= max_lines:
                    continue
                if max_bytes is not None and skipped <= max_bytes:
                    continue
                dst.write(line)
        finally:
            src.close()
            dst.close()
        try:
            os.remove(self.path)
        except OSError:
            pass
        os.rename(tmp, self.path)


def _size(path):
    try:
        return os.stat(path)[6]
    except OSError:
        return 0
