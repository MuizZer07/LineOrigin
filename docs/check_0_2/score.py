"""0.2: one outcome for each answer of each checker on a sample that is NOT MC38. Written before any test sample was run.

Every text that a tool can give is listed here, from the tools' source code. An unknown text stops the program; it is never guessed.
Returns (outcome, note). Outcomes: FALSE, CORRECT, NO_ANSWER, STRAIN (LineOrigin only), FAILED.
"""
import re

FALSE, CORRECT, NO_ANSWER, STRAIN, FAILED = "false call", "correct", "no answer", "turned away by the strain check", "failed"

COSTA_MC38 = {"MC38-A", "MC38-B", "MC38-C", "MC38-D"}
COSTA_SIGNAL = {"B/MCA205-shared", "unconfirmed-E"}              # shown, but the tool does not call these an MC38 tumor
GONAL_GROUPS = {"A", "B", "C", "Fourth"}
GONAL_FLAGS = {"insufficient_depth", "low_marker_signal", "high_confidence", "moderate_confidence", "high_confidence_mixed", "low_depth_mixed"}
WILDER_MC38 = {"published MC38", "KRAS G12C tumor", "KRAS G13R tumor", "APC Q186* tumor"}


def costa(verdict, other_lines):
    """other_lines: the names of the other cell lines in the panel (4T1, CT26, MCA205 and the panel's own list)."""
    if verdict == "none_detected":
        return CORRECT, ""
    if verdict == "insufficient_coverage":
        return NO_ANSWER, "too few reads"
    names = {re.sub(r"\((low_fraction|low_depth)\)", "", n) for n in verdict.removeprefix("mixture:").split("+")}
    if unknown := names - COSTA_MC38 - COSTA_SIGNAL - set(other_lines):
        raise ValueError(f"mc38id gave an unknown answer: {unknown}")
    if names & COSTA_MC38:
        return FALSE, verdict
    return CORRECT, verdict


def gonal(group, flag):
    if flag not in GONAL_FLAGS:
        raise ValueError(f"MC38-Check gave an unknown flag: {flag}")
    if group in GONAL_GROUPS or group == "Mixed/Contaminated":   # a named tumor counts, also when the tool is unsure of it
        return FALSE, f"{group}, {flag}"
    if group != "Unassigned":
        raise ValueError(f"MC38-Check gave an unknown answer: {group}")
    return (NO_ANSWER, "too few reads") if flag == "insufficient_depth" else (CORRECT, "")


def wilder(call, extra_marks=True):
    """extra_marks=False: both extra marks of the source are readable and absent, so this G12C sample is not the G12C MC38 tumor. None: cannot be told."""
    if call in WILDER_MC38:
        return (CORRECT, "G12C without the extra marks") if call == "KRAS G12C tumor" and extra_marks is False else (FALSE, call)
    if call == "lacks, Kras normal":
        return CORRECT, ""
    if call in ("not readable", "lacks, Kras not covered"):
        return NO_ANSWER, call
    raise ValueError(f"unknown answer of Wilder's rule: {call}")


def lineorigin(call, reason):
    if call in ("A", "B", "C", "mixture"):
        return FALSE, call
    if call == "none of A, B, C":
        return CORRECT, ""
    if call == "no answer":
        return (STRAIN, "") if reason == "not a C57BL/6 background" else (NO_ANSWER, reason)
    raise ValueError(f"unknown answer of LineOrigin: {call}")
