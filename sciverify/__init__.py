# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""SciVerify: Adversarial Verification Engine for AI-Assisted Research Software."""

from .ast_tautology import TautologyFinding, analyze_test_tautology
from .contracts import AuditVerdict, ScientificContract, WitnessReport
from .decimal_shadow import (
    audit_componentwise_cancellation,
    compile_decimal_shadow,
)
from .engine import AdversarialVerificationEngine, audit_scientific_pair
from .metamorphic_runner import verify_contract_with_witness
from .scientific_mutator import MutantSpec, generate_scientific_mutants
from .z3_synthesizer import (
    Z3Witness,
    prove_ieee754_float64_absorption_bitblast,
    synthesize_z3_witness,
)

__version__ = "0.3.1"

__all__ = [
    "__version__",
    "ScientificContract",
    "WitnessReport",
    "AuditVerdict",
    "TautologyFinding",
    "Z3Witness",
    "MutantSpec",
    "AdversarialVerificationEngine",
    "analyze_test_tautology",
    "synthesize_z3_witness",
    "prove_ieee754_float64_absorption_bitblast",
    "generate_scientific_mutants",
    "verify_contract_with_witness",
    "compile_decimal_shadow",
    "audit_componentwise_cancellation",
    "audit_scientific_pair",
]
