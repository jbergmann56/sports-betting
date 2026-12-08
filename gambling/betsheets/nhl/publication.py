"""Publish a completed same-filesystem staging file without replacement."""
import os


def publish_new(source, destination):
    """Consume staging on Windows; retain it on POSIX until caller cleanup.

    Windows rename refuses an existing destination. POSIX rename overwrites,
    so retain the existing atomic hard-link operation there. Never use replace
    or an existence-check followed by rename on POSIX.
    """
    if os.name == "nt":
        os.rename(source, destination)
    else:
        os.link(source, destination)
