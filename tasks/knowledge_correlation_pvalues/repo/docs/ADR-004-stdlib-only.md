# ADR 004: Analysis scripts use the standard library only

Status: accepted.

The reporting host runs the system Python and has no compiler or package
mirror; installing NumPy or SciPy there needs a security review we have
been refused twice. Scripts in `analysis/` use only the standard library.
The analytics team's notebooks, which do use SciPy, are the reference the
scripts are checked against.
