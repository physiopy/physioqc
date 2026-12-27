"""Tests for peak-based quality metrics."""

from unittest.mock import patch

import numpy as np
from peakdet import Physio

from physioqc.interfaces.interfaces import run_metrics
from physioqc.metrics import multimodal


def test_run_metrics_detects_peaks_once():
    """Distance and amplitude use the same detected respiratory peaks."""
    signal = Physio(np.sin(2 * np.pi * np.arange(1000) / 100), fs=20)
    metrics = {
        multimodal.peak_distance: [np.mean],
        multimodal.peak_amplitude: [np.mean],
    }

    with patch.object(
        multimodal, "peakfind_physio", wraps=multimodal.peakfind_physio
    ) as detect:
        result = run_metrics(metrics, signal)

    assert detect.call_count == 1
    assert result["Metric"].tolist() == ["peak_distance_mean", "peak_amplitude_mean"]
    np.testing.assert_allclose(result["Value"], [5, 2])


def test_run_metrics_keeps_existing_peaks():
    """Respect supplied peaks and troughs, even on a short recording."""
    signal = Physio(
        np.tile([0, 2, 0, -1], 3),
        fs=2,
        metadata={"peaks": [1, 5, 9], "troughs": [3, 7]},
    )
    metrics = {
        multimodal.peak_amplitude: [np.mean],
        multimodal.peak_distance: [np.mean],
    }

    with patch.object(multimodal, "peakfind_physio") as detect:
        result = run_metrics(metrics, signal)

    detect.assert_not_called()
    np.testing.assert_allclose(result["Value"], [3, 2])


def test_run_metrics_raw_signal():
    """Raw array metrics do not require peak detection."""
    with patch.object(multimodal, "peakfind_physio") as detect:
        result = run_metrics({multimodal.signal_fct: [np.mean]}, np.arange(5))

    detect.assert_not_called()
    np.testing.assert_allclose(result["Value"], [2])
