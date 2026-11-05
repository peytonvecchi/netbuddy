import typer

app = typer.Typer(help="Network config backup and compliance checker")


@app.command()
def backup() -> None:
    """Collect device configs and store them."""
    typer.echo("backup: not implemented yet")

@app.command()
def backup() -> None:
    """Run compliance rules against stored configs."""
    typer.echo("check: not implemented yet")