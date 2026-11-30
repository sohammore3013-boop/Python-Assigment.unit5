"""numpy_analysis.py - numerical computations with NumPy."""
import numpy as np


def describe_marks(marks):
    """Core statistics for a 1-D array of marks."""
    a = np.asarray(marks, dtype=float)
    a = a[~np.isnan(a)]
    if a.size == 0:
        raise ValueError("No valid marks to analyse")
    return {"count": int(a.size), "mean": float(np.mean(a)), "median": float(np.median(a)),
            "max": float(np.max(a)), "min": float(np.min(a)), "std": float(np.std(a, ddof=1)) if a.size > 1 else 0.0}


def attendance_percentage(attended, total):
    """Element-wise attendance % for arrays of attended / total classes."""
    attended, total = np.asarray(attended, dtype=float), np.asarray(total, dtype=float)
    if np.any(total <= 0):
        raise ValueError("total classes must be positive")
    return np.round(100 * np.minimum(attended, total) / total, 2)


def student_averages(marks_matrix):
    """Row-wise mean of a (students x subjects) matrix."""
    return np.mean(np.asarray(marks_matrix, dtype=float), axis=1)


def subject_statistics(marks_matrix, names):
    """Column-wise statistics (axis=0) -> {subject: stats}."""
    m = np.asarray(marks_matrix, dtype=float)
    return {n: describe_marks(m[:, i]) for i, n in enumerate(names)}


def top_n(values, n=5):
    """Indices of the n highest values (descending)."""
    v = np.asarray(values, dtype=float)
    return np.argsort(-v, kind="stable")[:n]


def z_scores(values):
    v = np.asarray(values, dtype=float)
    sd = np.std(v, ddof=1)
    return np.zeros_like(v) if sd == 0 else (v - np.mean(v)) / sd


def correlation(x, y):
    """Pearson correlation coefficient of two arrays."""
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])
