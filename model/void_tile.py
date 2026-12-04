class VoidTile:
    """Case de vide : la voiture qui y entre réapparaît au dernier checkpoint."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.block = None  # bloc posé sur la case, ou None
