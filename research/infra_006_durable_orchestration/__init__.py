"""D1 durable orchestration kernel.

This package is deliberately provider-neutral.  It persists admission intent and
state, but never performs network dispatch or invokes a model provider.
"""

from .kernel import (
    AdmissionBlocked,
    AdmissionUnknown,
    DurableKernel,
    KernelError,
    TaskNotFound,
)

__all__ = [
    "AdmissionBlocked",
    "AdmissionUnknown",
    "DurableKernel",
    "KernelError",
    "TaskNotFound",
]

