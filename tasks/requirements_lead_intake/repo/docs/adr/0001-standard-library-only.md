# ADR 0001: The intake pipeline uses the Python standard library only

Status: accepted, March 2024.

The pipeline runs on the operations host, where installing packages needs a
change ticket. It is small enough to need nothing beyond the standard
library: json, csv, re, argparse. We accept writing a little more code
ourselves in exchange for no dependency updates.
