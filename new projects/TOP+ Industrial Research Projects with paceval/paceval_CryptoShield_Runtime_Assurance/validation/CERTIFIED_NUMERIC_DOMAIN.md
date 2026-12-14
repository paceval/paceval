# Certified numerical domain and independent reproducibility

This research pipeline uses the genuine paceval SDK to construct and evaluate
persistent mathematical graphs, with TINC enabled. For decisions, no native
floating-point expression can authorize a simulated grant without passing an
**independently computed exact Boolean/integer reference**. All six discrete
native intervals are checked to enclose those references. An unavailable or
uncertifiable output produces fail-closed behavior.

## Rational certificates

The seventh graph is a mathematical priority-density expression `value/weight`.
The supported integer domain for independent certification is
`-120 <= value <= 120`, `1 <= abs(weight) <= 5`, and `weight != 0`.
Inputs are exact integers representable in binary64, not arbitrary reals.

For denominator `d = abs(weight)`, normalized numerator
`n = value * sign(weight)` and binary64 candidate `b`, the comparison
`long double(b) * d <= n` is exact on the validated ABI:

- binary64 candidates have at most 53 significant bits;
- multiplication by integer `d <= 5` needs no more than 56 significant bits;
- `std::numeric_limits<long double>::digits` is checked to be at least 56;
- candidates are finite and near an exact bounded quotient, so floating
  overflow, underflow and undefined nonfinite arithmetic do not occur.

The implementation starts at the native graph's rounded nominal quotient
(which must equal the host's independently calculated rounded quotient), then
moves the lower endpoint toward negative infinity and upper endpoint toward
positive infinity until both products mathematically bound the rational
quantity. The endpoint comparisons are exact under the stated premises, and
more than four adjacent steps is rejected. An independent Python
`fractions.Fraction` oracle verifies inclusion and nearest-neighbor tightness
for every recorded certificate. The SDK's native interval is recorded for
historical provenance, never used to certify that rational bound.

This is not arbitrary-precision symbolic execution, a modification of the
paceval library, a proof about unrestricted functions, or an authorization to
use interval arithmetic as a cryptographic primitive.

## Executed tests

- 605 nonnegative integer ratio cases, 605 certified.
- 2,410 signed integer ratio cases, 2,410 certified.
- 9,228 graph state rows from two frozen policies, with all six discrete
  results independently checked before any simulated action is classified.
- Ten explicit boundary and invalid-input refusal checks.
- Sixteen laboratory-authority and policy negative tests.
- Independent cut-set enumeration for both frozen policies.

To reproduce, set the original licensed SDK path and run
`bash scripts/run_all.sh`; the source and raw test CSVs are included. The
optional Bitcoin Core regtest step is skipped when `bitcoind` is unavailable
and is not classified as a completed transaction test.
