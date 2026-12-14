"""Strict ctypes adapter for the authentic paceval C API.

The adapter treats the SDK's boolean batch return as an *error flag*, checks
all per-element error codes, rejects nonfinite inputs/results and validates
TINC bounds whenever the computation handle was created with TINC enabled.
It never silently substitutes a Python calculation for a failed SDK call.
"""
from __future__ import annotations

import ctypes as C
import hashlib
import math
import os
from pathlib import Path

import numpy as np

P = C.POINTER(C.c_double)
I = C.POINTER(C.c_int)
H = C.c_void_p


class PacevalError(RuntimeError):
    """Native SDK creation/evaluation failure with traceable diagnostics."""


class Engine:
    def __init__(self):
        path = os.environ.get('PACEVAL_LIB')
        if not path:
            raise PacevalError('PACEVAL_LIB must name an authorized original paceval shared library')
        path = Path(path).resolve(strict=True)
        self.library_path = str(path)
        self.library_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        self.lib = C.CDLL(self.library_path)
        self.handles = []
        self.handle_info = {}
        self.stats = []
        for name, ret, args in [
            ('Initialize', C.c_bool, [C.c_char_p]),
            ('Free', C.c_bool, []),
            ('CreateComputation', H, [C.c_char_p, C.c_ulong, C.c_char_p, C.c_bool, H]),
            ('DeleteComputation', C.c_bool, [H]),
            ('GetIsError', C.c_bool, [H]),
            ('GetErrorInformation', C.c_int, [H, C.c_char_p, C.POINTER(C.c_long)]),
            ('GetComputationVersionString', C.c_int, [H, C.c_char_p]),
            ('dGetMultipleComputationsResultsExt', C.c_bool,
             [C.POINTER(H), C.c_ulong, P, C.c_ulong, P, P, P, I]),
        ]:
            fn = getattr(self.lib, 'pacevalLibrary_' + name)
            fn.restype = ret
            fn.argtypes = args
            setattr(self, name, fn)
        if not self.Initialize(None):
            raise PacevalError('paceval library initialization failed')
        # Batch output order MUST be probed, not assumed from the name of the API.
        try:
            hs = self.create(['x+2*y', '3*x-y'], 'x y', False)
            out, _, _ = self.batch(hs, [[1.0, 2.0], [4.0, 7.0]], layout_probe=True)
            if np.allclose(out, [5, 18, 1, 5], atol=0, rtol=0):
                self.graphmajor = True
            elif np.allclose(out, [5, 1, 18, 5], atol=0, rtol=0):
                self.graphmajor = False
            else:
                raise PacevalError(f'Unexpected batch output layout: {out.tolist()}')
            buf = C.create_string_buffer(1024)
            self.GetComputationVersionString(hs[0], buf)
            self.version = buf.value.decode('utf-8', 'replace')
            self.drop(hs)
            self.stats.clear()
        except BaseException:
            try:
                self.close()
            except Exception:
                pass
            raise

    def _error_info(self, h):
        if not h:
            return 'null_handle'
        operator = C.create_string_buffer(256)
        position = C.c_long(-1)
        try:
            code = int(self.GetErrorInformation(h, operator, C.byref(position)))
            return f'code={code}, position={position.value}, op={operator.value!r}'
        except Exception as exc:
            return f'error_diagnostics_unavailable={exc!r}'

    def create(self, expressions, variables, tinc=False):
        names = variables.split()
        if not expressions or not names or len(set(names)) != len(names):
            raise ValueError('Nonempty expressions and unique variable names are required')
        made = []
        try:
            for index, expression in enumerate(expressions):
                if not isinstance(expression, str) or not expression.strip() or '\x00' in expression:
                    raise ValueError(f'Invalid formula at index {index}')
                h = self.CreateComputation(expression.encode('ascii'), len(names), variables.encode('ascii'), bool(tinc), None)
                if not h:
                    raise PacevalError(f'Native graph creation returned NULL for index={index}')
                if self.GetIsError(h):
                    msg = self._error_info(h)
                    self.DeleteComputation(h)
                    raise PacevalError(f'Graph creation error at index={index}, {msg}, formula_sha256={hashlib.sha256(expression.encode()).hexdigest()}')
                self.handles.append(h)
                self.handle_info[h] = (tuple(names), bool(tinc))
                made.append(h)
        except BaseException:
            if made:
                self.drop(made)
            raise
        self.stats.append(dict(action='create', graphs=len(expressions), characters=sum(map(len, expressions)), tinc=bool(tinc)))
        return made

    def batch(self, hs, values, layout_probe=False):
        hs = list(hs)
        if not hs:
            raise ValueError('At least one graph is required')
        if any(h not in self.handle_info for h in hs):
            raise ValueError('Graph handle unknown or already deleted')
        schemas = [self.handle_info[h] for h in hs]
        if len(set(schema[0] for schema in schemas)) != 1:
            raise ValueError('All batched graphs must share the same ordered variable list')
        x = np.asarray(values, dtype=np.float64)
        if x.ndim != 2 or x.shape[0] == 0 or x.shape[1] != len(schemas[0][0]):
            raise ValueError(f'Expected (n,{len(schemas[0][0])}) input array, got {x.shape}')
        if not np.isfinite(x).all():
            raise ValueError('NaN and infinite input variables are forbidden')
        x = np.ascontiguousarray(x)
        n, m = x.shape[0], len(hs)
        out = np.full(n*m, np.nan, dtype=np.float64)
        lo = out.copy()
        hi = out.copy()
        err = np.full(n*m, -999, dtype=np.int32)
        failure = bool(self.dGetMultipleComputationsResultsExt(
            (H*m)(*hs), m, x.ctypes.data_as(P), n, out.ctypes.data_as(P),
            lo.ctypes.data_as(P), hi.ctypes.data_as(P), err.ctypes.data_as(I)))
        self.stats.append(dict(action='batch', graphs=m, points=n*m))
        if failure or np.any(err != 0):
            counts = {int(code): int(np.count_nonzero(err == code)) for code in np.unique(err) if int(code) != 0}
            diagnostics = [self._error_info(h) for h in hs[:min(len(hs), 4)]]
            raise PacevalError(f'paceval batch error_flag={failure}, error_counts={counts}, first_graph_diagnostics={diagnostics}')
        if not np.isfinite(out).all():
            raise PacevalError('paceval returned NaN/infinity in normal result')
        if layout_probe:
            return out, lo, hi
        def shape(array):
            return array.reshape(m,n).T if self.graphmajor else array.reshape(n,m)
        out, lo, hi = tuple(map(shape, (out, lo, hi)))
        for i, (_, tinc) in enumerate(schemas):
            if tinc:
                if (not np.isfinite(lo[:, i]).all() or not np.isfinite(hi[:, i]).all()
                    or np.any(lo[:, i] > hi[:, i])
                    or np.any(out[:, i] < lo[:, i]) or np.any(out[:, i] > hi[:, i])):
                    raise PacevalError(f'Invalid or untrusted TINC bounds for graph index {i}')
        return out, lo, hi

    def drop(self, hs):
        for h in list(hs):
            if h not in self.handle_info:
                raise ValueError('Cannot delete unknown graph handle')
            if not self.DeleteComputation(h):
                raise PacevalError('Native graph deletion failed')
            self.handles.remove(h)
            del self.handle_info[h]

    def close(self):
        if self.handles:
            self.drop(self.handles.copy())
        if not self.Free():
            raise PacevalError('paceval library shutdown failed')
