"""
Configuration parser module for the A-Maze-ing project.
Reads and validates the maze configuration file using Pydantic.
"""
import os
from typing import Tuple, Self
from pydantic import BaseModel, Field, field_validator, model_validator


class MazeConfig(BaseModel):
    """
    Pydantic model for storing and validating maze configuration options.
    """
    width: int = Field(..., gt=2, description="Maze width (number of cells)")
    height: int = Field(..., gt=2, description="Maze height (number of cells)")
    entry: Tuple[int, int] = Field(..., description="Entry coordinates (x,y)")
    exit: Tuple[int, int] = Field(..., description="Exit coordinates (x,y)")
    output_file: str = Field(..., min_length=1, description="Output filename")
    perfect: bool = Field(False, description="Is the maze perfect (no loops)?")
    seed: int | None = Field(None, description="RNG seed for reproducibility")
    model_config = {
        "extra": "ignore"
    }

    @model_validator(mode='after')
    def validate_coordinates(self) -> Self:
        for name in ["entry", "exit"]:
            x, y = getattr(self, name)
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{name} ({x},{y}) is out of bounds! "
                                 f"Maze size is {self.width}x{self.height}")
            if self.entry == self.exit:
                raise ValueError(
                    f"Entry {
                        self.entry} and Exit {
                        self.exit} cannot be the same point!")
        return self

    @field_validator("entry", "exit", mode="before")
    @classmethod
    def parse_coordinates(
            cls, value: str | Tuple[int, int]) -> Tuple[int, int]:
        """
        Parses a coordinate string into a tuple of integers.

        Args:
            value: A string in the format 'x,y' or a tuple of ints.

        Returns:
            A tuple of two integers (x, y).

        Raises:
            ValueError: If the formatting is invalid or cannot be cast to ints.
        """
        if isinstance(value, tuple):
            return value
        try:
            x_str, y_str = value.split(",")
            return (int(x_str.strip()), int(y_str.strip()))
        except ValueError:
            raise ValueError(
                f"Coordinates must be in the format 'x,y'. Got: {value}")


def parse_config(filepath: str) -> MazeConfig:
    """
    Reads a plain text config file and returns a validated MazeConfig.

    Args:
        filepath (str): Path to the configuration file (e.g., config.txt).

    Returns:
        MazeConfig: An object containing the validated maze settings.

    Raises:
        FileNotFoundError: If the provided configuration file does not exist.
        ValueError: If a syntax error is found or Pydantic validation fails.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Configuration file not found: {filepath}")

    raw_data = {}
    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, start=1):
            line = line.strip()

            # Ignore empty lines and comments
            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                raise ValueError(
                    f"Syntax error at line {line_num}: missing '='")

            key, value = line.split("=", 1)
            # Convert keys to lowercase to match Pydantic model fields
            raw_data[key.strip().lower()] = value.strip()

    # Pydantic handles type casting and validation automatically.
    # model_validate() (rather than **raw_data) keeps mypy happy: it
    # accepts an untyped mapping and lets pydantic coerce it, instead
    # of mypy trying to match dict[str, str] against the model's
    # individually-typed fields.
    return MazeConfig.model_validate(raw_data)