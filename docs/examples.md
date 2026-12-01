# Worked Examples

A runnable script covering all examples below is available at [`examples/quickstart_audit.py`](../examples/quickstart_audit.py).

```bash
python3 examples/quickstart_audit.py
```

## 1. Catching Catastrophic Cancellation in Shifted Variance

A one-pass variance routine passes standard small-scale unit tests (`[1.0, 2.0, 3.0, 4.0]`) while suffering complete mantissa cancellation under a $2^{28}$ additive location shift.

```python
from sciverify import AdversarialVerificationEngine, ScientificContract

buggy_impl = """
import numpy as np

def sample_variance(x):
    arr = np.asarray(x, dtype=float)
    n = len(arr)
    return float((np.sum(arr ** 2) - (np.sum(arr) ** 2) / n) / (n - 1))
"""

toy_test = """
import numpy as np

def test_sample_variance():
    assert np.isclose(sample_variance([1.0, 2.0, 3.0, 4.0]), 1.6666666667, rtol=1e-3)
"""

contract = ScientificContract(
    name="sample_variance",
    family="ieee754_cancellation",
    shift_invariant_mode="unchanged",
)
verdict = AdversarialVerificationEngine().audit(
    "var_check", buggy_impl, toy_test, "sample_variance", contract
)
assert verdict.naive_pytest_passed is True
assert verdict.sciverify_passed is False
print(verdict.witness.defect_code, verdict.witness.witness_description)
```

## 2. Exposing Missing `keepdims=True` in Row Normalization

Testing row normalization solely on `np.eye(3)` hides wrong-axis broadcasting because `np.sum(np.eye(3), axis=1)` is symmetric.

```bash
sciverify audit impl.py test_impl.py --fn normalize_rows --family broadcast_shape
```

`SciVerify` synthesizes a non-square rectangular matrix via Z3 (`N != D`), catching `DEFECT-NUMPY-AXIS-KEEPDIMS` with exit code `1`.

## 3. Separating Algorithmic Instability from Ill-Conditioned Problems

Using the 80-digit `Decimal` differential shadow (`audit_componentwise_cancellation`), the textbook quadratic root `(-b + sqrt(b*b - 4*a*c)) / (2*a)` fails at `(1.0, 1e9, 1.0)` because the problem is well-conditioned ($\kappa_i \approx 1$) while float64 loses precision, whereas the Citardauq form `(2*c) / (-b - sqrt(b*b - 4*a*c))` passes.

## 4. Running the Full Reproducible Evaluation Suites

```bash
# Unit & integration test suite (37 tests)
pytest -v

# 18 real historical scientific Python regressions (Track A)
python3 -m benchmark.real_world_historical_eval

# 6,000-case synthetic adversarial torture benchmark
sciverify benchmark --per-family 900
```
