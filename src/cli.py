"""job-intel-dashboard CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .rollup import load_catalog, snapshot


@click.group()
def cli() -> None:
    """Job-market intelligence rollups."""


@cli.command()
@click.option("--catalog", type=click.Path(path_type=Path),
               help="Override path to verified_alive_catalog.yaml")
@click.option("--out", type=click.Path(path_type=Path), required=True)
def build(catalog: Path | None, out: Path) -> None:
    """Build a fresh market snapshot from the apply/ catalog."""
    entries = load_catalog(catalog)
    if not entries:
        click.echo("(no entries — catalog missing or empty)", err=True)
        raise SystemExit(1)
    snap = snapshot(entries)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap.__dict__, indent=2), encoding="utf-8")
    click.echo(f"snapshot: {snap.total_active_postings} postings → {out}")


if __name__ == "__main__":
    cli()
