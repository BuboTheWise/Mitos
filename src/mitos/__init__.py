"""Mitos: Ariadne's thread. Stdlib-first TUI contract for BuboTheWise tools."""

from mitos.action import NextAction
from mitos.app import MitosApp
from mitos.checkpoint import atomic_write_bytes, atomic_write_json, atomic_write_text
from mitos.engine import DecisionTable, NextActionEngine, TableEngine, next_payload
from mitos.failures import FailureGroup, group_failures
from mitos.gpu import GpuWidget, format_gpu_vitals, read_gpu_vitals
from mitos.jobs import JobRunner, job_status
from mitos.logs import LogParser, LogSummarizer, WangpLogParser, parse_wangp_progress
from mitos.remedies import Remedy, RemedyRegistry
from mitos.stale import hash_inputs, is_stale, should_overwrite
from mitos.steps import Step, StepModel
from mitos.theme import HIGH_CONTRAST, status_label
from mitos.updates import UpdateStatus, check_for_update

__version__ = "0.1.0"

__all__ = [
    "DecisionTable",
    "FailureGroup",
    "GpuWidget",
    "HIGH_CONTRAST",
    "JobRunner",
    "LogParser",
    "LogSummarizer",
    "MitosApp",
    "NextAction",
    "NextActionEngine",
    "Remedy",
    "RemedyRegistry",
    "Step",
    "StepModel",
    "TableEngine",
    "UpdateStatus",
    "WangpLogParser",
    "atomic_write_bytes",
    "atomic_write_json",
    "atomic_write_text",
    "check_for_update",
    "format_gpu_vitals",
    "group_failures",
    "hash_inputs",
    "is_stale",
    "job_status",
    "next_payload",
    "parse_wangp_progress",
    "read_gpu_vitals",
    "should_overwrite",
    "status_label",
]
